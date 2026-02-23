import glob as glob
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

CUT_POINTS = 0
PLOT = True #True for plotting visualisation, false if not

if "__file__" in globals(): #for working with vscode
    base_dir = Path(__file__).resolve().parent 
else: # for working from bash
    base_dir = Path.cwd()
raw = np.genfromtxt(f"{base_dir}/{glob.glob('*.raw',root_dir=base_dir)[0]}")

try: # if used with cut_raw.py it gets the value from the choice there if not, change CUT_POINTS
    values = {}
    print(f"{base_dir}/cut_info.txt")
    with open(f"{base_dir}/cut_info.txt", "r") as f:
        for line in f:
            k, v = line.strip().split("=")
            values[k] = float(v) if "." in v else int(v)
        pointBefore = values["pointBefore"]
        pointAfter = values["pointAfter"]
except:
    print(f"Could not find cut_info.txt for {base_dir.stem}")
    pointBefore = 0
    pointAfter = len(raw) - CUT_POINTS

#.dat collumns names and values
time = raw[pointBefore:pointAfter,0]
displacement = raw[pointBefore:pointAfter,2]
extenso = raw[pointBefore:pointAfter,3]
load = raw[pointBefore:pointAfter,6]
dphi_phi0 = raw[pointBefore:pointAfter,11]/100000*-1

if PLOT:
    plt.plot(displacement, load)
    plt.show()

dat = np.c_[time, displacement, extenso, load, dphi_phi0][pointBefore:pointAfter]
header = 'Time(s) Displacement(mm) Extenso(mm) Load(N) dphi_phi0'
fmt = '%.5f %.5f %.5f %.5f %.5f'

np.savetxt(base_dir.stem+'.dat', dat, delimiter=' ', header=header, fmt=fmt)
