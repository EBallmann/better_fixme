import sys, os
import pandas as pd
import numpy as np
from glob import glob
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QWidget
from PyQt5.QtCore import pyqtSignal

from DataManager.dbManager import DbManager


#Code for the input of the .raw file
def get_input_path():
    if len(sys.argv) > 1:
        path = sys.argv[1]

        if os.path.isfile(path) and path.lower().endswith(".raw"):
            return path

        if os.path.isdir(path):
            return path

        print(f"Error: '{path}' is not a valid folder or .raw file")
        sys.exit(1)

    return None

class InputWidget(QWidget):
    db_loaded = pyqtSignal()

    def __init__(self):
        super().__init__()

    def open_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Select .raw file",
            "",
            "RAW files (*.raw);;All files (*)"
        )
        if not filepath:
            return

        self.load_raw_file(filepath)
        self.dbManager = DbManager(*self.get_df_data())
        self.db_loaded.emit()
        
    def load_raw_file(self,filepath):
        if os.path.isdir(filepath):
            raws = glob(os.path.join(filepath, "*raw"))
            if not raws:
                QMessageBox.critical(self,"No data", "No .raw file found in folder.")
                return
            self.raw_file = raws[0]
        else:
            self.raw_file = filepath

        with open(self.raw_file, "r") as f:
            for line in f:
                if line.startswith("#") and "temps  " in line.lower():
                    header_line = line
                    continue
                if line.startswith("#") and "sec " in line.lower() and " mm " in line.lower():
                    unit_line = line
                    break

        self.columns = header_line.lstrip("#").strip().split("  ")
        self.units = unit_line.lstrip("#").strip().split(" ")

        self.df = pd.read_csv(
            self.raw_file,
            delimiter=" ",
            comment="#",
            skiprows=8,
            names=self.columns
        )

    def get_df_data(self):
        return self.df, self.columns, self.units