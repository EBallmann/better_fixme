from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QMessageBox, QInputDialog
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

        self.canvas.mpl_connect("button_press_event", self.onclick)

    def draw_plot(self, preserve_limits = True):
        if preserve_limits:
            xlim = self.ax.get_xlim()
            ylim = self.ax.get_ylim()

        self.ax.clear()
        self.ax.set_xlabel(self.col_x)
        self.ax.set_ylabel(self.col_y)
        self.fig.tight_layout()

        self.ax.plot(
            self.x[:self.pointBefore + 1],
            self.y[:self.pointBefore + 1],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            self.x[self.pointAfter:],
            self.y[self.pointAfter:],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            self.x[self.pointBefore:self.pointAfter + 1],
            self.y[self.pointBefore:self.pointAfter + 1],
            "r*", linestyle="-"
        )

        if preserve_limits:
            self.ax.set_xlim(xlim)
            self.ax.set_ylim(ylim)
        else:
            self.ax.relim()
            self.ax.autoscale_view()
            self._has_drawn = True

        self.canvas.draw_idle()

    def onclick(self, event):
        if event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        if self.toolbar.mode != "":
            return

        points = np.column_stack([self.x, self.y])
        points_px = self.ax.transData.transform(points)
        click_px = np.array([event.x, event.y])

        distances = np.hypot(
            points_px[:, 0] - click_px[0],
            points_px[:, 1] - click_px[1]
        )

        idx = np.argmin(distances)

        if self.mode == "Cut after":
            self.pointAfter = idx
        else:
            self.pointBefore = idx

        #self.draw_plot()

class ColPlot(QWidget):
    def __init__(self,axis):
        super().__init__()
        self.axis = axis

    def select_col(self, df):
        column_labels = list(df.columns)
        print(column_labels)
        self.col, _ = QInputDialog.getItem(
            self,
            f"Select {self.axis.upper()} column",
            f"Choose column for {self.axis.upper()} axis:",
            column_labels,
            0,
            False
        )
