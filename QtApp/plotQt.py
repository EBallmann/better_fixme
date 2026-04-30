from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QInputDialog
from PyQt5.QtCore import pyqtSignal
import numpy as np


#Code for the plot visualisation
class PlotWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.fig = Figure()
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvas(self.fig)
        self.toolbar = NavigationToolbar(self.canvas, self)

        plot_layout = QVBoxLayout()
        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)
        self.setLayout(plot_layout)
        
        self.col_x = None
        self.col_y = None
        self.col_x_units = None
        self.col_y_units = None
        self.mode = "Cut after"

    def set_axis(self,axis,col,col_units):
        if axis.upper() == "X":
            self.col_x = col
            self.col_x_units = col_units

        elif axis.upper() == "Y":
            self.col_y = col
            self.col_y_units = col_units

        
    def setMode(self,mode):
        self.mode = mode


    def draw_main_plot(self, x, y, pointBefore, pointAfter):
        self.ax.clear()
        x_label = f"{self.col_x} ({self.col_x_units})"
        y_label = f"{self.col_y} ({self.col_y_units})"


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

        self.ax.set_xlabel(x_label)
        self.ax.set_ylabel(y_label)

        # self.fig.tight_layout()
        self.canvas.draw_idle()

    def onclick(self, event, x, y, pointBefore, pointAfter):
        if event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        if self.toolbar.mode != "":
            return
        if self.col_x == "" or self.col_y == "":
            return

        points = np.column_stack([x, y])
        points_px = self.ax.transData.transform(points)
        click_px = np.array([event.x, event.y])

        distances = np.hypot(
            points_px[:, 0] - click_px[0],
            points_px[:, 1] - click_px[1]
        )

        idx = np.argmin(distances)

        if self.mode == "Cut after":
            return ("After",idx)
        else:
            return ("Before",idx)



#This should be moved to somewhere else
class ColPlot(QWidget):
    def __init__(self):
        super().__init__()

    def select_col(self, axis, col_list):
        self.col, ok = QInputDialog.getItem(
            self,
            f"Select column",
            f"Choose column for {axis.upper()} axis:",
            col_list,
            0,
            False
        )
        if self.col and ok:
            return self.col
        return None
    
