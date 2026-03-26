import pandas as pd
import numpy as np
import ast, yaml
import matplotlib.pyplot as plt
from PyQt5.QtCore import pyqtSignal, QObject
from PyQt5.QtWidgets import QMessageBox
from pathlib import Path
from .unitsConverter import Units

class DbObject(QObject):
    draw = pyqtSignal()
    def __init__(self, name, df, col, units,parent=None):
        super().__init__(parent)
        self.name = name
        self.df = df 
        self.col_list = col
        self.main_window = parent
        self.delta_df = np.zeros(len(col))
        self.scale_df = np.ones(len(col))
        self.units_list = units
        self.new_units_list = units
        self.new_units_scale = np.ones(len(col))
        self.pointBefore = 0
        self.pointAfter = len(self.df) - 1
        self.updated_col_names = {}
        for i in self.col_list:
            self.updated_col_names[i] = ""
        
        
    def __str__(self):
        pass
    
    def __repr__(self):
        return f"{self.name}"

    def get_col_transformed(self,col):
        if col == "": return
        for n,item in enumerate(self.col_list):
            if col == item:
                break
        if self.main_window.show_new_units:
            scale = self.new_units_scale[n]
        else:
            scale = 1
        self.col_scaled = [i * self.scale_df[n] / scale for i in self.get_col(col)]
        self.col_plus_delta = [i + self.delta_df[n] / scale for i in self.col_scaled]
        return self.col_plus_delta
    
    def get_col(self,col):
        if col == "": return
        return  self.df[[col]].to_numpy().flatten() 
        
    def add_displacement(self,val,axis):
        if axis.upper() == "X":
            col = self.main_window.plot_widget.col_x
        elif axis.upper() == "Y":
            col = self.main_window.plot_widget.col_y
        for n,item in enumerate(self.col_list):
            if col == item:
                if self.main_window.show_new_units:
                    scale = self.new_units_scale[n]
                else:
                    scale = 1
                self.delta_df[n]+=val*scale
        if col == "": return
        self.draw.emit()

    def add_scale(self,val,axis,operation):
        if axis.upper() == "X":
            col = self.main_window.plot_widget.col_x
        elif axis.upper() == "Y":
            col = self.main_window.plot_widget.col_y
        for n,item in enumerate(self.col_list):
            if col == item:
                if operation == "Multiply":
                    self.scale_df[n] = val
                elif operation == "Divide":
                    self.scale_df[n] = 1/val
                else:
                    raise ValueError("Error in the handling of the scale operation")
        if col == "": return
        self.draw.emit()
    
    def reset_displacement(self):
        col_x = self.main_window.plot_widget.col_x
        col_y = self.main_window.plot_widget.col_y
        
        for n,item in enumerate(self.col_list):
            if col_x == item or col_y == item:
                self.delta_df[n] = 0
        self.draw.emit()

    def get_displacement(self,col):
        for n,item in enumerate(self.col_list):
            if col == item:
                return self.delta_df[n]
            
    def set_before(self,id):
        self.pointBefore = id

    def set_after(self,id):
        self.pointAfter = id
    
    def get_units(self):
        if self.main_window.show_new_units:
            return self.new_units_list
        else:
            return self.units_list

    def reset_before_after(self):
        self.pointAfter = len(self.df)-1
        self.pointBefore = 0
        self.draw.emit()

    def test(self):
        for item in self.col_list:
            plt.plot(item/max(item))


class SaveManeger:
    def __init__(self,parent=None):
        self.parent = parent
        self.path = Path(self.parent.input.get_input_path()).parent.joinpath("fixme_info.yaml")
    def save(self, db):
        if self.path.exists():
            popup = QMessageBox().question(
                self.parent,
                "Overwrite save",
                "There is already a save file. Do you wish to overwrite it?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
            )
            if popup != QMessageBox.StandardButton.Save:
                return

        data = {
            "data_range": {
                "first_point": db.pointBefore,
                "last_point": db.pointAfter,
            },
            "columns": [
                {
                    "name": name,
                    "unit": unit,
                    "displacement": disp,
                    "scale": scale
                }
                for name, unit, disp, scale in zip(
                    db.col_list,
                    db.units_list,
                    db.delta_df.tolist(),
                    db.scale_df.tolist()
                )
            ]
        }
        yaml_str = yaml.dump(data, sort_keys=False, allow_unicode=True, Dumper=BlankLineDumper)
        yaml_str = yaml_str.replace("first_point:", "first_point:").replace("\n\n  last_point:", "\n  last_point:")
        yaml_str = yaml_str.replace("columns:\n\n", "columns:\n")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(yaml_str)
            
    def load(self, db):
        if not self.path.exists():
            return QMessageBox().information(
                self.parent,
                "No file to load",
                "No config file found in the folder."
            )

        with open(self.path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # --- Extract YAML data ---
        data_range = data.get("data_range", {})
        columns = data.get("columns", [])

        loaded_names = [col["name"] for col in columns]
        loaded_units = [col["unit"] for col in columns]

        # --- Check compatibility ---
        if (db.col_list == loaded_names) and (db.units_list == loaded_units):

            db.delta_df = np.array([col["displacement"] for col in columns])
            db.scale_df = np.array([col["scale"] for col in columns])

            db.pointBefore = int(data_range.get("first_point", 0))
            db.pointAfter = int(data_range.get("last_point", 0))

            db.draw.emit()

        else:
            QMessageBox().information(
                self.parent,
                "Columns don't match",
                "The columns name or units in the YAML file are not the same as in the .raw file"
            )

class BlankLineDumper(yaml.SafeDumper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._in_sequence = False
        self._first_item = True

    def write_line_break(self, data=None):
        super().write_line_break(data)

        if self._in_sequence and len(self.indents) == 2:
            if self._first_item:
                self._first_item = False
            else:
                super().write_line_break()
        elif len(self.indents) == 1:
            super().write_line_break()

    def increase_indent(self, flow=False, indentless=False):
        if not flow and not indentless:
            if len(self.indents) == 1:
                self._in_sequence = True
                self._first_item = True
        return super().increase_indent(flow, indentless)