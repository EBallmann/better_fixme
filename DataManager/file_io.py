import os
import pathlib
import numpy as np
import pandas as pd
import yaml
from glob import glob


# ---- .raw file expected header structure ----
#
# Chemin de fichier: xxxxx
# Essai: xxxxx
# Executions d'essai: xxxxxx
# Date
#
#
# column names
# units


class RawFileLoader:
    """Loads and parses .raw data files. Pure Python, no Qt dependencies."""

    def __init__(self, input_path):
        """Initialize with a path to a folder or a .raw file.

        Raises FileNotFoundError if the path doesn't exist.
        """
        path = pathlib.Path(input_path)
        if not path.exists():
            raise FileNotFoundError(f"Path not found: {input_path}")

        if path.is_dir():
            raws = glob(os.path.join(str(path), "*raw"))
            if not raws:
                raise FileNotFoundError(f"No .raw file found in folder: {input_path}")
            self.raw_file = pathlib.Path(raws[0])
        elif path.is_file() and path.suffix.lower() == ".raw":
            self.raw_file = path
        else:
            raise ValueError(f"Path is not a folder or .raw file: {input_path}")

    def load(self):
        """Parse the .raw file and return (name, df, columns, units).

        Returns:
            name: test name from the file header
            df: pandas DataFrame with MultiIndex columns (name, unit)
            columns: list of column name strings
            units: list of unit strings
        """
        name_line = None
        header_line = None
        unit_line = None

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

        if header_line is None:
            raise ValueError(f"Could not find column header line in {self.raw_file}")
        if unit_line is None:
            raise ValueError(f"Could not find unit header line in {self.raw_file}")

        name = ""
        if name_line is not None:
            name = name_line.lstrip("#").strip().split(" ")[1]

        columns = header_line.lstrip("#").strip().split("  ")
        units = unit_line.lstrip("#").strip().split(" ")

        multi_cols = pd.MultiIndex.from_tuples(list(zip(columns, units)))

        df = pd.read_csv(
            self.raw_file,
            delimiter=" ",
            comment="#",
            skiprows=8
        )
        df.columns = multi_cols

        name_mismatch = name and name != self.raw_file.stem
        return name, df, columns, units, name_mismatch

    def get_data_folder(self):
        """Return the parent folder of the .raw file."""
        return self.raw_file.parent


class BlankLineDumper(yaml.SafeDumper):
    """Custom YAML dumper that adds blank lines between sequence items."""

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


class ConfigSaver:
    """Save/load fixme_info.yaml config files. Pure Python, no Qt dependencies."""

    def __init__(self, yaml_path):
        """Initialize with the path where fixme_info.yaml will be stored."""
        self.path = pathlib.Path(yaml_path)

    @classmethod
    def from_raw_file(cls, raw_file_path):
        """Create a ConfigSaver using the same folder as a .raw file."""
        folder = pathlib.Path(raw_file_path).parent
        return cls(folder / "fixme_info.yaml")

    def exists(self):
        """Check if a config file already exists."""
        return self.path.exists()

    def save(self, data_model):
        """Save the data model state to a YAML file.

        Returns True on success.
        """
        data = {
            "data_range": {
                "first_point": data_model.point_before,
                "last_point": data_model.point_after,
            },
            "columns": [
                {
                    "name": name,
                    "unit": unit,
                    "displacement": disp,
                    "scale": scale
                }
                for name, unit, disp, scale in zip(
                    data_model.col_list,
                    data_model.units_list,
                    data_model.delta_df.tolist(),
                    data_model.scale_df.tolist()
                )
            ]
        }
        yaml_str = yaml.dump(data, sort_keys=False, allow_unicode=True, Dumper=BlankLineDumper)
        yaml_str = yaml_str.replace("first_point:", "first_point:").replace("\n\n  last_point:", "\n  last_point:")
        yaml_str = yaml_str.replace("columns:\n\n", "columns:\n")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(yaml_str)
        return True

    def load(self, data_model):
        """Load config from YAML and apply it to the data model.

        Returns:
            (True, None) on success
            (False, reason_string) on failure
        """
        if not self.path.exists():
            return False, "No config file found"

        with open(self.path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        data_range = data.get("data_range", {})
        columns = data.get("columns", [])

        loaded_names = [col["name"] for col in columns]
        loaded_units = [col["unit"] for col in columns]

        if data_model.col_list != loaded_names or data_model.units_list != loaded_units:
            return False, "Column names or units in the YAML file do not match the .raw file"

        data_model.delta_df = np.array([col["displacement"] for col in columns])
        data_model.scale_df = np.array([col["scale"] for col in columns])
        data_model.point_before = int(data_range.get("first_point", 0))
        data_model.point_after = int(data_range.get("last_point", 0))
        data_model._notify_change()
        return True, None
