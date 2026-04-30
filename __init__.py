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
    mode = "GUI"
    input_path = get_input_path()
    input_path = ""
    if mode == "CLI":
        print("Running in CLI mode")
        # CLI logic here
    else:
        app = QApplication(sys.argv)
        app.setApplicationName("Data editor")
        window = MainWindow(input_path)
        window.show()
        sys.exit(app.exec_())
