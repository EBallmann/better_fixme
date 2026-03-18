from PyQt5.QtWidgets import QApplication
from QtApp.mainWindowQt import MainWindow

import sys,os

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

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Data editor")
    input_path = get_input_path()
    input_path = "X70P_mST_TDP_BM_P25_AIR_E5_MI0017/"
    window = MainWindow(input_path)
    window.show()
    sys.exit(app.exec_())
