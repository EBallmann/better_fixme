import sys

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox

from QtApp.buttonsQt import ColSelect, ArrowBtn
from QtApp.inputData import InputWidget
from QtApp.plotQt import PlotWidget
from DataManager.dbManager import DbManager

#Code for main window. It works for the UI placement, button conections and as a bridge for other functions
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # ---- Layout ----
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        controls = QVBoxLayout()
        self.plot_widget = PlotWidget()
        main_layout.addLayout(controls, 1)
        main_layout.addWidget(self.plot_widget, 5)

        # ---- Buttons ----
        self.input_btn =QPushButton("Open .raw file")
        self.reset_btn = QPushButton("Reset points position")
        self.x_axis_layout = ColSelect("X axis")
        self.y_axis_layout = ColSelect("Y axis")
        self.arrows = ArrowBtn()
        self.test = QPushButton("Test")

        # ---- Connections ----
        self.input = InputWidget()
        self.input_btn.clicked.connect(self.input.open_file)

        #self.x_axis_layout.clicked.connect(self.select_col)
        #self.y_axis_layout.clicked.connect(self.export_df_to_plot)

        # ---- controls Widget order ----
        controls.addWidget(self.input_btn)
        controls.addWidget(self.x_axis_layout)
        controls.addWidget(self.y_axis_layout)
        controls.addWidget(self.arrows)
        controls.addWidget(self.reset_btn)
        controls.addWidget(self.test)
        controls.addStretch()

        # ---- test btn ----
        self.test.clicked.connect(self.export_df)

    def temp_func(self):
        pass

    def export_df(self):
        self.db = DbManager(*self.input.get_df_data())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()

    window.show()
    sys.exit(app.exec_())
