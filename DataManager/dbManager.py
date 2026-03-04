import pandas as pd
import numpy as np
from PyQt5.QtCore import pyqtSignal, QObject


class DbManager(QObject):
    draw = pyqtSignal()
    def __init__(self, name, df, col, units,parent=None):
        super().__init__(parent)
        self.name = name
        self.df = df 
        self.col_list = col
        self.main_window = parent
        self.delta_df = np.zeros(len(col))
        self.scale_df = np.zeros(len(col))
        self.units_list = units
        self.pointBefore = 0
        self.pointAfter = len(self.df) - 1

    def __str__(self):
        pass
    
    def __repr__(self):
        return f"{self.name}"

    def get_col_plus_delta(self,col):
        if col == "": return
        for n,item in enumerate(self.col_list):
            if col == item:
                break
        self.col_plus_delta = [i + self.delta_df[n] for i in self.get_col(col)]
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

    def get_displacement(self,col):
        for n,item in enumerate(self.col_list):
            if col == item:
                return self.delta_df[n]
            
    def set_before(self,id):
        self.pointBefore = id

    def set_after(self,id):
        self.pointAfter = id
    
    def reset_before_after(self):
        self.pointAfter = len(self.df)
        self.pointBefore = 0
        self.draw.emit()