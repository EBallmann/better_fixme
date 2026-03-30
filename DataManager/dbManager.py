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
        self.new_units_scale = [1.0]*len(col)
        self.pointBefore = 0
        self.pointAfter = len(self.df) - 1
        self.updated_col_names = {}
        self.to_dat = {}
        for i in self.col_list:
            self.updated_col_names[i] = ""
            self.to_dat[i] = False
        
        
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
        self.parent.get_active_renamed_columns()
        new_names = []
        for name in db.col_list:
            if db.updated_col_names[name] != "":
                new_names.append(db.updated_col_names[name])
            else:
                new_names.append(name)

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
                    "old_name": old_name,
                    "new_name": new_name,
                    "old_unit": old_unit,
                    "new_unit": new_unit,
                    "to_dat": to_dat,
                    "displacement": disp,
                    "scale": scale
                }

                for old_name,new_name, old_unit, new_unit, to_dat, disp, scale in zip(
                    db.col_list,
                    new_names,
                    db.units_list,
                    db.new_units_list,
                    [db.to_dat[name] for name in db.col_list],
                    db.delta_df.tolist(),
                    [db.scale_df.tolist()[n]*db.new_units_scale[n] for n in range(len(db.scale_df))]
                    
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

        old_names = [col["old_name"] for col in columns]
        old_units = [col["old_unit"] for col in columns]
        new_names = [col["new_name"] for col in columns]
        new_units = [col["new_unit"] for col in columns]
        displacements = [col["displacement"] for col in columns]
        scale_units = [1 for _ in columns]
        scales = [col["scale"] for col in columns]
        
        for n in range(len(old_names)):
            if new_names[n] == old_names[n]:
                new_names[n] = ""

        for n, old_unit in enumerate(old_units):
            if old_unit == new_units[n]:
                scale_units[n] = 1
            else:
                for units in Units.possible_units.values():
                    for unit, mult in units.items():
                        if unit == old_unit:
                            old = mult
                        elif unit == new_units[n]:
                            new = mult
                scale_units[n] = new/old
                scales[n] = scales[n]/scale_units[n]

        # --- Check compatibility ---
        if (db.col_list == old_names) and (db.units_list == old_units):

            db.delta_df = np.array(displacements)
            db.new_units_scale = scale_units
            db.scale_df = np.array(scales)
            db.new_units_list = new_units
            db.updated_col_names = {old: new for old, new in zip(old_names, new_names)}
            db.to_dat = {col["old_name"]: col["to_dat"] for col in columns}

            db.pointBefore = int(data_range.get("first_point", 0))
            db.pointAfter = int(data_range.get("last_point", 0))

            self.parent.update_tables()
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