import pandas as pd
import numpy as np
import ast, yaml
from pathlib import Path

class DbObject:
    def __init__(self, df):
        self.df = df
        self.metadata = {
            "name": df.attrs.get("name", ""),
            "path": df.attrs.get("path", ""),
            "pointBefore": 0,
            "pointAfter": len(df) - 1,
            "columns": {col: col for col in df.columns.get_level_values(0).tolist()},
            "raw_units": {col: uni for col, uni in list(zip(df.columns.get_level_values(0).tolist(), df.columns.get_level_values(1).tolist()))},
            "new_units": {col: uni for col, uni in list(zip(df.columns.get_level_values(0).tolist(), df.columns.get_level_values(1).tolist()))},
            "to_dat": {col: False for col in df.columns.get_level_values(0).tolist()},
            "displacements": {col: 0 for col in df.columns.get_level_values(0).tolist()},
            "scales": {col: 1 for col in df.columns.get_level_values(0).tolist()}
        }
    @property
    def name(self):
        return self.metadata["name"]
    
    @name.setter
    def name(self, value):
        self.df.attrs["name"] = value
        self.metadata["name"] = value
    
    @property
    def path(self):
        return self.metadata["path"]
    
    @path.setter
    def path(self, value):
        self.df.attrs["path"] = value
        self.metadata["path"] = value

    @property
    def displacements(self):
        return self.metadata["displacements"]
    
    def add_displacement(self,col,value):
        self.displacements[col] += value

    def set_displacement(self,col,value):
        self.displacements[col] = value

    def reset_displacement(self,col1, col2):
        self.displacements[col1] = 0
        self.displacements[col2] = 0

    @property
    def scales(self):
        return self.metadata["scales"]

    def scales_col(self, col):
        return self.metadata["scales"][col]

    @property
    def to_dat(self):
        return self.metadata["to_dat"]

    @property
    def pointBefore(self):
        return self.metadata["pointBefore"]
    
    @pointBefore.setter
    def pointBefore(self, value):
        if value < 0:
            self.metadata["pointBefore"] = 0
        elif value > self.metadata["pointAfter"]:
            self.metadata["pointBefore"] = self.metadata["pointAfter"]
        else:
            self.metadata["pointBefore"] = value
    
    @property
    def pointAfter(self):
        return self.metadata["pointAfter"]  
    
    @pointAfter.setter
    def pointAfter(self, value):
        if value > len(self.df):
            self.metadata["pointAfter"] = len(self.df) - 1
        elif value < self.metadata["pointBefore"]:
            self.metadata["pointAfter"] = self.metadata["pointBefore"]
        else:
            self.metadata["pointAfter"] = value

    def reset_before_after(self):
        self.pointAfter = (len(self.df) - 1)
        self.pointBefore = 0

    @property
    def units_raw(self):
        return self.metadata["raw_units"]

    @property
    def units_new(self):
        return self.metadata["new_units"]
    
    def units(self, show_new_units=False):
        if show_new_units:
            return self.units_new
        return self.units_raw

    @property
    def col_list_raw(self):
        return self.metadata["columns"]
    
    @property
    def col_names_dict(self):
        return self.metadata["columns"]
    
    def set_col_names_new(self,old,new):
        self.col_list_raw[old] = new

    def get_col_raw(self, col):
        return self.df[col].values.tolist()
    
    def get_col_transformed(self,col, show_new_units=True):
        values = np.array(self.get_col_raw(col))
        if show_new_units:
            scale = self.scales[col]
        else:
            scale = 1
        col_transformed = (values - self.displacements[col]) / scale
        return col_transformed.tolist()
    
    

class SaveManager:
    @staticmethod
    def save_yaml(db: DbObject, message_save_cancel):
        yaml_path = Path(db.path).parent.joinpath("fixme_info.yaml")
        if yaml_path.exists():
            save_overwrite = message_save_cancel(
                "Overwrite file?",
                "A config file already exists in the folder. Do you want to overwrite it?"
            )
            if not save_overwrite:
                return
            
        data = {
            "test_info": {
                "name": db.name,
                "path": str(db.path)
            },

            "data_range": {
                "first_point": int(db.pointBefore),
                "last_point": int(db.pointAfter),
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
                    db.col_list_raw,
                    [db.col_names_dict[name] for name in db.col_list_raw],
                    [db.units_raw[name] for name in db.col_list_raw],
                    [db.units_new[name] for name in db.col_list_raw],
                    [db.to_dat[name] for name in db.col_list_raw],
                    [db.displacements[name] for name in db.col_list_raw],
                    [db.scales[name] for name in db.col_list_raw]
                )
            ]
        }

        yaml_str = yaml.dump(data, sort_keys=False, allow_unicode=True, Dumper=BlankLineDumper)
        yaml_str = yaml_str.replace("\n\n  path:", "\n  path:")
        yaml_str = yaml_str.replace("\n\n  last_point:", "\n  last_point:")
        yaml_str = yaml_str.replace("columns:\n\n", "columns:\n")
        with open(yaml_path, "w", encoding="utf-8") as f:
            f.write(yaml_str)
    
    @staticmethod
    def load_yaml(db: DbObject, message_information):
        yaml_path = Path(db.path).parent.joinpath("fixme_info.yaml")
        if not yaml_path.exists():
            return message_information(
                "No file to load",
                "No config file found in the folder."
            )
        
        with open(yaml_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        # --- Extract YAML data ---
        test_info = data.get("test_info", {})
        data_range = data.get("data_range", {})
        columns = data.get("columns", [])

        old_names = [col["old_name"] for col in columns]
        old_units = [col["old_unit"] for col in columns]
        new_names = [col["new_name"] for col in columns]
        new_units = [col["new_unit"] for col in columns]
        to_dat = [col["to_dat"] for col in columns]
        displacements = [col["displacement"] for col in columns]
        scales = [col["scale"] for col in columns]
        
        # --- Load into metadata ---
        metadata = {
            "name": test_info.get("name", 0),
            "path": test_info.get("path", 0),
            "pointBefore": data_range.get("first_point", 0),
            "pointAfter": data_range.get("last_point", 0),
            "columns": {old: new for old, new in zip(old_names, new_names)},
            "raw_units": {col: units for col, units in zip(old_names, old_units)},
            "new_units": {col: units for col, units in zip(old_names, new_units)},
            "to_dat": {col: n for col, n in zip(old_names, to_dat)},
            "displacements": {col: disp for col, disp in zip(old_names, displacements)},
            "scales": {col: scale for col, scale in zip(old_names, scales)},
        }
        
        return metadata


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
    

