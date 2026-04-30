import os, ast, yaml, pathlib, sys
import numpy as np
import pandas as pd

pd.set_option('display.float_format', '{:.6f}'.format)

def load_yaml_file(path):
    yaml_path = pathlib.Path(path).joinpath("fixme_info.yaml")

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
        "phi0": test_info.get("phi0", 0),
        "L0": test_info.get("L0", 0),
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
    df.columns = columns
    
    return df

def main():
    print(sys.path[0])
    path = pathlib.Path(sys.path[0])
    metadata = load_yaml_file(path)
    df = load_raw_file(path)

    scale = pd.Series(metadata["scales"], index=df.columns)
    delta = pd.Series(metadata["displacements"], index=df.columns)
    start, end = metadata["pointBefore"], metadata["pointAfter"]

    df = df.astype(float)
    df = df.iloc[start:end].divide(scale).subtract(delta)

    cols_to_keep = [col for col in df.columns if metadata["to_dat"].get(col, False)]
    df_filtered = df[cols_to_keep]
    df_filtered = df_filtered.rename(columns=metadata["columns"])
    #df_filtered["dPhi_phi0"] = df_filtered["dPhi_phi0"] / metadata["phi0"]

    output_path = path / f"{metadata['name']}.dat"
    with open(output_path, "w") as f:
        f.write("#" + " ".join(df_filtered.columns) + "\n")
        df_filtered.to_csv(f, sep=" ", index=False, header=False, float_format='%.10f')

    
    return df_filtered


df = main()


