import pandas as pd

class DbManager:
    def __init__(self, df, col, units):
        self.df = df
        self.col = col
        self.units = units