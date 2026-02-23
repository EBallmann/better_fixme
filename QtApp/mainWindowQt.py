import sys

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QMessageBox

from QtApp.buttonsQt import ColSelect, ArrowBtn
from QtApp.inputData import InputWidget
from QtApp.plotQt import PlotWidget, ColPlot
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
        self.plot_widget = PlotWidget(parent=self)
        main_layout.addLayout(controls, 1)
        main_layout.addWidget(self.plot_widget, 5)

        # ---- Buttons ----
        self.input_btn =QPushButton("Open .raw file")
        self.reset_btn = QPushButton("Reset points position")
        self.x_axis = ColSelect("X axis")
        self.y_axis = ColSelect("Y axis")
        self.arrows = ArrowBtn()
        self.test = QPushButton("Test")

        # ---- Connections ----
        self.input = InputWidget()
        self.input_btn.clicked.connect(self.input.open_file)
        self.input.db_loaded.connect(self.init_col)

        # ---- controls Widget order ----
        controls.addWidget(self.input_btn)
        controls.addWidget(self.x_axis)
        controls.addWidget(self.y_axis)
        controls.addWidget(self.arrows)
        controls.addWidget(self.reset_btn)
        controls.addWidget(self.test)
        controls.addStretch()

        # ---- test btn ----
        self.test.clicked.connect(self.temp_func)

    def temp_func(self):
        print("test")

    def init_col(self):
        self.x_col = ColPlot("X",self.input.dbManager.col_list)
        self.y_col = ColPlot("Y",self.input.dbManager.col_list)
        self.x_axis.btn.clicked.connect(self.x_col.select_col)
        self.y_axis.btn.clicked.connect(self.y_col.select_col)
        self.x_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.x_col.axis,self.x_col.col,self.input.dbManager))
        self.y_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.y_col.axis,self.y_col.col,self.input.dbManager))