import os, ast
import numpy as np
import pandas as pd


def parse_value(key, value):
    if key in ["Columns names", "Columns units"]:
        return ast.literal_eval(value)

    elif key in ["Columns displacement", "Columns scale"]:
        return np.fromstring(value.strip("[]"), sep=",").tolist()

    return value

    
def import_info(path):
    config = {}
    with open(os.path.join(path,"fixme_info.txt"),"r") as f:
        for line in f.readlines():
            li = line.strip().split("=")
            col = li[0]
            value = "=".join(li[1:])
            config[col] = parse_value(col, value)
    delta_list = config['Columns displacement']
    scale_list = config['Columns scale']
    point_start= int(config['First point of data'])
    point_end = int(config['Last point of data'])

    return delta_list, scale_list, point_start, point_end

def load_raw_file(path):
    if os.path.split(path)[1] == ['']:
        path == path[:-1]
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
    delta_list, scale_list, start, end = import_info(path)
    df = load_raw_file(path)
    df = df.astype(float)
    scale = pd.Series(scale_list, index=df.columns)
    delta = pd.Series(delta_list, index=df.columns)

    df.iloc[start:end] = df.iloc[start:end].mul(scale).add(delta)

    return df

path = "/home/eballmanndecampos/PhD/07 - code/better_fixme/X70P_mST_TDP_BM_P25_AIR_E5_MI0017"

x = main(path)
print(x.head())