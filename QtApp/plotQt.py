from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QInputDialog
from PyQt5.QtCore import pyqtSignal
import numpy as np


#Code for the plot visualisation
class PlotWidget(QWidget):
    before = pyqtSignal(int)
    after = pyqtSignal(int)
    def __init__(self,parent=None):
        super().__init__()
        self.fig = Figure()
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvas(self.fig)
        self.toolbar = NavigationToolbar(self.canvas, self)

        self.main_window = parent
        self.db_manager = self.main_window.db

        plot_layout = QVBoxLayout()
        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)
        self.setLayout(plot_layout)

        self.canvas.mpl_connect("button_press_event", self.onclick)
        
        self.col_x = ""
        self.col_y = ""
        self.mode = "Cut after"

    def set_axis(self,axis,col):
        if axis.upper() == "X":
            self.col_x = col
        elif axis.upper() == "Y":
            self.col_y = col
        self.main_window.arrows.set_step(axis,col)
        if self.col_x != "" and self.col_y != "":
            self.draw_main_plot()

    def setMode(self,mode):
        self.mode = mode

    def get_units(self,col):
        col_list = self.main_window.db.col_list
        unit_list = self.main_window.db.get_units()
        for n, i in enumerate(col_list):
            if col == i:
                return unit_list[n]
        return ""

    def draw_main_plot(self):
        self.ax.clear()
        x_label = f"{self.col_x} ({self.get_units(self.col_x)})"
        y_label = f"{self.col_y} ({self.get_units(self.col_y)})"
        self.ax.set_xlabel(x_label)
        self.ax.set_ylabel(y_label)

        x = self.db_manager.get_col_transformed(self.col_x)
        y = self.db_manager.get_col_transformed(self.col_y)
        self.fig.tight_layout()

        pointBefore = self.db_manager.pointBefore
        pointAfter = self.db_manager.pointAfter

        self.ax.plot(
            x[:pointBefore + 1],
            y[:pointBefore + 1],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            x[pointAfter:],
            y[pointAfter:],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            x[pointBefore:pointAfter + 1],
            y[pointBefore:pointAfter + 1],
            "r*", linestyle="-"
        )
        
        self.canvas.draw_idle()
        self.fig.tight_layout()

    def onclick(self, event):
        if event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        if self.toolbar.mode != "":
            return
        if self.col_x == "" or self.col_y == "":
            return
        
        x = self.db_manager.get_col_transformed(self.col_x)
        y = self.db_manager.get_col_transformed(self.col_y)

        points = np.column_stack([x, y])
        points_px = self.ax.transData.transform(points)
        click_px = np.array([event.x, event.y])

        distances = np.hypot(
            points_px[:, 0] - click_px[0],
            points_px[:, 1] - click_px[1]
        )

        idx = np.argmin(distances)
        if self.mode == "Cut after":
            self.after.emit(idx)
        else:
            self.before.emit(idx)

        self.draw_main_plot()

class ColPlot(QWidget):
    col_selected = pyqtSignal(object)

    def __init__(self,axis,col_list,col_init):
        super().__init__()
        self.axis = axis
        self.col_list = col_list
        self.col = col_list[col_init]

    def select_col(self):
        self.col, _ = QInputDialog.getItem(
            self,
            f"Select {self.axis.upper()} column",
            f"Choose column for {self.axis.upper()} axis:",
            self.col_list,
            0,
            False
        )
        self.col_selected.emit(self)

    def get_col(self):
        self.col_selected.emit(self)