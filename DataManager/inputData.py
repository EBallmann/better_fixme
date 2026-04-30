import os, pathlib
import pandas as pd
from glob import glob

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
class InputData:
    @staticmethod
    def input_raw_file(input_path=None):
        input_path = pathlib.Path(input_path) if input_path is not None else None
        raw_file_path = None
        
        if input_path is not None:
            if os.path.isfile(input_path) and input_path.suffix == ".raw":
                raw_file_path = input_path
            elif os.path.isdir(input_path):
                raws = glob(os.path.join(input_path, "*raw"))
                for raw in raws:
                    if pathlib.Path(raw).stem == input_path.stem:
                        raw_file_path = raw
                        break
                        
        if raw_file_path is None or not os.path.isfile(raw_file_path):
            return
        
        return pathlib.Path(raw_file_path)
    
    @staticmethod
    def load_raw_file(raw_file_path,message_warning):
        with open(raw_file_path, "r") as f:
            for line in f:
                if line.startswith("# Essai:"):
                    name_line = line
                if line.startswith("#") and "temps  " in line.lower():
                    header_line = line
                    continue
                if line.startswith("#") and "sec " in line.lower() and " mm " in line.lower():
                    unit_line = line
                    break
        
        name = name_line.lstrip("#").strip().split(" ")[1]
        columns = header_line.lstrip("#").strip().split("  ")
        units = unit_line.lstrip("#").strip().split(" ")

        if name != raw_file_path.stem:
            message_warning("Mismatch name", f"The name of the .raw file and the name of the test inside the file are different.\n'{raw_file_path.stem}'\n'{name}'")

        multi_cols = pd.MultiIndex.from_tuples(list(zip(columns, units)))
        
        df = pd.read_csv(
            raw_file_path,
            delimiter=" ",
            comment="#",
            skiprows=8
        )

        df.attrs["name"] = name
        df.attrs["path"] = raw_file_path
        df.columns = multi_cols

        return df
    
