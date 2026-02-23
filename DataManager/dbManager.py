import pandas as pd
import numpy as np

class DbManager:
    def __init__(self, df, col, units):
        self.df = df 
        self.col_list = col
        self.units_list = units
        self.pointBefore = 0
        self.pointAfter = len(self.x) - 1

    def get_col(self,col):
        self.col = self.df[[col]].to_numpy().flatten()
        return self.col