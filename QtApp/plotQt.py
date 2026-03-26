from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QInputDialog
from PyQt5.QtCore import pyqtSignal
import numpy as np


class PlotWidget(QWidget):
    """Plot widget that displays data from a DataModel.

    Communicates via Qt signals only — no direct references to MainWindow or DataModel.
    The parent (MainWindow) is responsible for:
      - calling set_data_model() when a model is loaded
      - calling set_axis() when the user selects columns
      - connecting the before/after/axis_changed signals
    """
    before = pyqtSignal(int)
    after = pyqtSignal(int)
    axis_changed = pyqtSignal(str, str)  # (axis, col) — emitted so MainWindow can update step sizes

    def __init__(self, parent=None):
        super().__init__(parent)
        self.fig = Figure()
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvas(self.fig)
        self.toolbar = NavigationToolbar(self.canvas, self)

        self._data_model = None

        plot_layout = QVBoxLayout()
        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)
        self.setLayout(plot_layout)

        self.canvas.mpl_connect("button_press_event", self.onclick)

        self.col_x = ""
        self.col_y = ""
        self.mode = "Cut after"

    def set_data_model(self, data_model):
        """Set the data model this plot reads from."""
        self._data_model = data_model

    def set_axis(self, axis, col):
        if axis.upper() == "X":
            self.col_x = col
        elif axis.upper() == "Y":
            self.col_y = col
        self.axis_changed.emit(axis, col)
        if self.col_x and self.col_y:
            self.draw_main_plot()

    def set_mode(self, mode):
        self.mode = mode

    def draw_main_plot(self):
        if self._data_model is None:
            return
        if not self.col_x or not self.col_y:
            return

        self.ax.clear()

        # Build axis labels with units
        col_list = self._data_model.col_list
        unit_list = self._data_model.get_units()
        x_unit = self._get_unit_for_col(self.col_x, col_list, unit_list)
        y_unit = self._get_unit_for_col(self.col_y, col_list, unit_list)
        self.ax.set_xlabel(f"{self.col_x} ({x_unit})")
        self.ax.set_ylabel(f"{self.col_y} ({y_unit})")

        x = self._data_model.get_col_transformed(self.col_x)
        y = self._data_model.get_col_transformed(self.col_y)
        self.fig.tight_layout()

        point_before = self._data_model.point_before
        point_after = self._data_model.point_after

        self.ax.plot(
            x[:point_before + 1],
            y[:point_before + 1],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            x[point_after:],
            y[point_after:],
            "gray", marker="*", linestyle=""
        )
        self.ax.plot(
            x[point_before:point_after + 1],
            y[point_before:point_after + 1],
            "r*", linestyle="-"
        )

        self.canvas.draw_idle()

    def onclick(self, event):
        if self._data_model is None:
            return
        if event.inaxes != self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        if self.toolbar.mode != "":
            return
        if not self.col_x or not self.col_y:
            return

        x = self._data_model.get_col_transformed(self.col_x)
        y = self._data_model.get_col_transformed(self.col_y)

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

    @staticmethod
    def _get_unit_for_col(col, col_list, unit_list):
        for n, name in enumerate(col_list):
            if col == name:
                return unit_list[n]
        return ""


class ColPlot(QWidget):
    col_selected = pyqtSignal(object)

    def __init__(self, axis, col_list, col_init):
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
