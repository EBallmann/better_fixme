#!/usr/bin/env python3
"""GUI entry point for better_fixme.

Usage:
    python run_gui.py [path_to_folder_or_raw_file]
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from QtApp.mainWindowQt import MainWindow


def get_input_path():
    if len(sys.argv) > 1:
        path = sys.argv[1]

        if os.path.isfile(path) and path.lower().endswith(".raw"):
            return path

        if os.path.isdir(path):
            return path

        print(f"Error: '{path}' is not a valid folder or .raw file")
        sys.exit(1)

    return ""


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("Data editor")
    input_path = get_input_path()
    window = MainWindow(input_path)
    window.show()
    sys.exit(app.exec_())
