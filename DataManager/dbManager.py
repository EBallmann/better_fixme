import pandas as pd
import numpy as np
import ast
import matplotlib.pyplot as plt
from PyQt5.QtCore import pyqtSignal, QObject
from PyQt5.QtWidgets import QMessageBox
from QtApp import RenameColumnDialog
from pathlib import Path


class DbObject(QObject):
    draw = pyqtSignal()
    new_col_name = pyqtSignal()
    def __init__(self, name, df, col, units,parent=None):
        super().__init__(parent)
        self.name = name
        self.df = df 
        self.col_list = col
        self.main_window = parent
        self.delta_df = np.zeros(len(col))
        self.scale_df = np.ones(len(col))
        self.units_list = units
        self.pointBefore = 0
        self.pointAfter = len(self.df) - 1
        self.updated_col_names = {}

    def __str__(self):
        pass
    
    def __repr__(self):
        return f"{self.name}"

    def get_col_transformed(self,col):
        if col == "": return
        for n,item in enumerate(self.col_list):
            if col == item:
                break
        self.col_scaled = [i * self.scale_df[n] for i in self.get_col(col)]
        self.col_plus_delta = [i + self.delta_df[n] for i in self.col_scaled]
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
                self.delta_df[n]+=val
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
                    raise "Error in the handling of the scale operation"
        if col == "": return
        self.draw.emit()
    
    def reset_displacement(self):
        col_x = self.main_window.plot_widget.col_x
        col_y = self.main_window.plot_widget.col_y
        
        for n,item in enumerate(self.col_list):
            if col_x == item or col_y == item:
                self.delta_df[n] = 0
        self.draw.emit()

    def update_col_name(self):
        dialog = RenameColumnDialog(self.col_list)

        if dialog.exec_():
            old_name, new_name = dialog.get_values()
            if new_name.strip() == "":
                return

            self.updated_col_names[old_name] = new_name
        self.new_col_name.emit()

    def get_displacement(self,col):
        for n,item in enumerate(self.col_list):
            if col == item:
                return self.delta_df[n]
            
    def set_before(self,id):
        self.pointBefore = id

    def set_after(self,id):
        self.pointAfter = id
    
    def reset_before_after(self):
        self.pointAfter = len(self.df)-1
        self.pointBefore = 0
        self.draw.emit()

    def test(self):
        for item in self.col_list:
            plt.plot(item/max(item))


class SaveManeger():
    def __init__(self,parent=None):
        self.parent = parent
        self.path = Path(self.parent.input.get_input_path()).parent.joinpath("fixme_info.txt")

    @staticmethod
    def parse_value(key, value):
        if key in ["Columns names", "Columns units"]:
            return ast.literal_eval(value)

        elif key in ["Columns displacement", "Columns scale"]:
            return np.fromstring(value.strip("[]"), sep=",").tolist()

        return value

    def load(self, db):
        data = {}
        if self.path.exists():
            with open(self.path, "r") as f:
                for line in f.readlines():
                    li = line.strip().split("=")
                    col = li[0]
                    value = "=".join(li[1:])
                    data[col] = self.parse_value(col, value)
            #temporary test, can be done better latter for more changes. Now is just for the scale and cut points
            if (db.col_list == data['Columns names']) and (db.units_list == data['Columns units']):
                db.delta_df = data['Columns displacement']
                db.scale_df = data['Columns scale']
                db.pointBefore = int(data['First point of data'])
                db.pointAfter = int(data['Last point of data'])
                db.draw.emit()
            else:
                QMessageBox().information(self.parent,"Columns don't match", "The columns name or units in the fixme_info.txt are not the same as in the .raw file")
        else:
            return QMessageBox().information(self.parent,"No file to load", "No fixme_info.txt file found in the folder.")
        
    def save(self, db):
        if self.path.exists():
            popup = QMessageBox().question(self.parent, "Overwrite save", "There is already save file. Do you wish to overwrite it?",QMessageBox.Save | QMessageBox.StandardButton.Cancel)
            if popup != QMessageBox.StandardButton.Save:
                return
            
        with open(self.path, "w") as f:
            f.write(f"First point of data={db.pointBefore}\n")
            f.write(f"Last point of data={db.pointAfter}\n")
            f.write(f"Columns names={db.col_list }\n")
            f.write(f"Columns units={db.units_list }\n")
            f.write(f"Columns displacement={db.delta_df.tolist()}\n")
            f.write(f"Columns scale={db.scale_df.tolist()}\n")