import os, ast, yaml, pathlib, pprint
import numpy as np
import pandas as pd
    
def load_yaml_file(path):
    if path.exists():
        yaml_file = path.joinpath("fixme_info.yaml")
    else:
        raise Exception("No fixme_info.yaml file found")
    with open(yaml_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    # --- Extract YAML data ---
    data_range = data.get("data_range", {})
    columns = data.get("columns", [])

    delta_list = [col["displacement"] for col in columns]
    scale_list = [col["scale"] for col in columns]

    point_start = int(data_range.get("first_point", 0))
    point_end = int(data_range.get("last_point", 0))

    old_names = [col["old_name"] for col in columns]
    old_units = [col["old_unit"] for col in columns]
    new_names = [col["new_name"] for col in columns]
    new_units = [col["new_unit"] for col in columns]

    return delta_list, scale_list, point_start, point_end, old_names, old_units, new_names, new_units

def load_raw_file(path):
    if os.path.split(path)[1] == ['']:
        path = path[:-1]
    raw_file = os.path.join(path,os.path.split(path)[1]+".raw")
    with open(raw_file, "r") as f:
        for line in f:
            if line.startswith("#") and "temps  " in line.lower():
                header_line = line
                continue
            if line.startswith("#") and "sec " in line.lower() and " mm " in line.lower():
                unit_line = line
                break
    
    columns = header_line.lstrip("#").strip().split("  ")
    units = unit_line.lstrip("#").strip().split(" ")

    multi_cols = pd.MultiIndex.from_tuples(list(zip(columns, units)))
        
    df = pd.read_csv(
        raw_file,
        delimiter=" ",
        comment="#",
        skiprows=8
    )

    df.columns = multi_cols
    
    return df

def main(path):
    path = pathlib.Path(path)
    delta_list, scale_list, start, end, old_names, old_units, new_names, new_units = load_yaml_file(path)
    df = load_raw_file(path)
    df = df.astype(float)
    scale = pd.Series(scale_list, index=df.columns)
    delta = pd.Series(delta_list, index=df.columns)

    df.iloc[start:end] = df.iloc[start:end].divide(scale).add(delta)
    print(old_units)
    print(new_units)
    print(scale_list)
    print(delta_list)
    return df

path = "/home/eballmanndecampos/PhD/07 - code/better_fixme/X70P_mST_TDP_BM_P25_AIR_E5_MI0017"

x = main(path)
print(x.head())