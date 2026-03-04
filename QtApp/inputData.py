import os, pathlib
import pandas as pd
from glob import glob
from PyQt5.QtWidgets import QFileDialog, QMessageBox, QWidget
from PyQt5.QtCore import pyqtSignal


# THE INPUT SHOULD HAVE THIS STRUCTURE, IF NOT CHANGE load_raw_file()

# Chemin de fichier: xxxxx
# Essai: xxxxx
# Executions d'essai: xxxxxx
# Date
# 
# 
# column names
# units


#Code for the input of the .raw file
class InputWidget(QWidget):
    set_data = pyqtSignal(str,pd.core.frame.DataFrame,list,list)
    def __init__(self,inputPath,parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.input_path = inputPath
        self.raw_file = ""
        self.load_raw_file(self.input_path)
        

    def open_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Select .raw file",
            "",
            "RAW files (*.raw);;All files (*)"
        )
        if not filepath:
            return QMessageBox.critical(self,"No data", "No .raw file found in folder.")
        return filepath
        
        
    def load_raw_file(self,filepath=""):
        if self.input_path != "" and os.path.isdir(filepath) and self.raw_file == "":
            raws = glob(os.path.join(filepath, "*raw"))
            if not raws:
                self.open_file()
            raw_file = raws[0]
        else:
            raw_file = self.open_file()
        if type(raw_file) != str: return
        self.raw_file = pathlib.Path(raw_file)

        with open(self.raw_file, "r") as f:
            for line in f:
                if line.startswith("# Essai:"):
                    name_line = line
                if line.startswith("#") and "temps  " in line.lower():
                    header_line = line
                    continue
                if line.startswith("#") and "sec " in line.lower() and " mm " in line.lower():
                    unit_line = line
                    break
        
        self.name = name_line.lstrip("#").strip().split(" ")[1]
        self.columns = header_line.lstrip("#").strip().split("  ")
        self.units = unit_line.lstrip("#").strip().split(" ")

        self.df = pd.read_csv(
            self.raw_file,
            delimiter=" ",
            comment="#",
            skiprows=8,
            names=self.columns
        )

        print("test")
        self.set_data.emit(*self.get_df_data())

    def get_df_data(self):
        return self.name, self.df, self.columns, self.units