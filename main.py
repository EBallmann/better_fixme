import sys
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from glob import glob
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QPushButton, QLabel, QFileDialog, QMessageBox,
    QVBoxLayout, QHBoxLayout, QDoubleSpinBox, QInputDialog, QRadioButton,
    QMenu, QWidgetAction, QRadioButton
)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure

from PyQt5.QtWidgets import (
    QWidget, QPushButton, QVBoxLayout, QHBoxLayout
)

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


class CutApp(QMainWindow):
    def __init__(self, input_path=None):
        super().__init__()

        # ---- Layout ----
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        # ---- Controls ----
        controls = QVBoxLayout()

        self.reset_btn = QPushButton("Reset points position")
        self.reset_btn.clicked.connect(self.reset_pos)

        self.open_file_btn = QPushButton("Open .raw file")
        self.open_file_btn.clicked.connect(self.open_file)

        self.reset_cut_btn = QPushButton("Reset cut")
        self.reset_cut_btn.clicked.connect(self.reset_cut)

        self.cut_bun = QPushButton("Cut gray")
        self.cut_bun.clicked.connect(self.cut_grays)
        """
        self.change_x_btn = QPushButton("Change X axis")
        self.change_x_btn.clicked.connect(lambda: self.select_col("x"))
        """     
        x_axis_layout = QHBoxLayout()

        self.change_x_btn = QPushButton("Change X axis")
        self.change_x_btn.clicked.connect(lambda: self.select_col("x"))

        self.x_menu_btn = QPushButton("⚙")
        self.x_menu_btn.setFixedWidth(30)

        x_axis_layout.addWidget(self.change_x_btn)
        x_axis_layout.addWidget(self.x_menu_btn)

        controls.addLayout(x_axis_layout)
        self.change_y_btn = QPushButton("Change Y axis")
        self.change_y_btn.clicked.connect(lambda: self.select_col("y"))

        self.save_cut_btn = QPushButton("Save cut")
        self.save_cut_btn.clicked.connect(self.save_cut)

        self.load_cut_btn = QPushButton("Load cut")
        self.load_cut_btn.clicked.connect(self.load_cut)

        # ---- Plot ----
        self.fig = Figure()
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvas(self.fig)
        self.toolbar = NavigationToolbar(self.canvas, self)

        plot_layout = QVBoxLayout()
        plot_layout.addWidget(self.toolbar)
        plot_layout.addWidget(self.canvas)

        main_layout.addLayout(controls, 1)
        main_layout.addLayout(plot_layout, 5)

        self.canvas.mpl_connect("button_press_event", self.onclick)

        # ---- X scale multiplier ----
        self.x_menu = QMenu(self)

        scale_widget = QWidget()
        scale_layout = QVBoxLayout(scale_widget)

        # Scale value
        scale_layout.addWidget(QLabel("Scale value"))

        self.x_scale = QDoubleSpinBox()
        self.x_scale.setDecimals(6)
        self.x_scale.setRange(-1e6, 1e6)
        self.x_scale.setValue(1.0)
        self.x_scale.valueChanged.connect(self.apply_x_scale)

        scale_layout.addWidget(self.x_scale)

        # Multiply / Divide
        self.rb_multiply = QRadioButton("Multiply")
        self.rb_divide = QRadioButton("Divide")
        self.rb_multiply.setChecked(True)

        self.rb_multiply.toggled.connect(self.apply_x_scale)
        self.rb_divide.toggled.connect(self.apply_x_scale)

        scale_layout.addWidget(self.rb_multiply)
        scale_layout.addWidget(self.rb_divide)

        scale_layout.addStretch()

        action = QWidgetAction(self.x_menu)
        action.setDefaultWidget(scale_widget)
        self.x_menu.addAction(action)

        self.x_menu_btn.setMenu(self.x_menu)

        # Step selectors
        step_layout = QHBoxLayout()

        step_layout.addWidget(QLabel("ΔX"))
        self.step_x = QDoubleSpinBox()
        self.step_x.setDecimals(4)
        self.step_x.setRange(0, 1e6)

        step_layout.addWidget(self.step_x)

        step_layout.addSpacing(10)

        step_layout.addWidget(QLabel("ΔY"))
        self.step_y = QDoubleSpinBox()
        self.step_y.setDecimals(4)
        self.step_y.setRange(0, 1e6)

        step_layout.addWidget(self.step_y)

        # Arrow buttons
        arrows = QVBoxLayout()
        up = QPushButton("↑")
        down = QPushButton("↓")
        left = QPushButton("←")
        right = QPushButton("→")

        up.clicked.connect(lambda: self.move_red_axis(0, +1))
        down.clicked.connect(lambda: self.move_red_axis(0, -1))
        left.clicked.connect(lambda: self.move_red_axis(-1, 0))
        right.clicked.connect(lambda: self.move_red_axis(+1, 0))

        row = QHBoxLayout()
        row.addWidget(left)
        row.addWidget(down)
        row.addWidget(right)

        arrows.addWidget(up)
        arrows.addLayout(row)

        self.rb_after = QPushButton("Cut after")
        self.rb_before = QPushButton("Cut before")

        self.rb_before.setCheckable(True)
        self.rb_after.setCheckable(True)
        self.rb_after.setChecked(True)

        cut_buttons_layout = QHBoxLayout()
        cut_buttons_layout.addWidget(self.rb_before)
        cut_buttons_layout.addWidget(self.rb_after)

        self.rb_before.clicked.connect(self.set_mode_b)
        self.rb_after.clicked.connect(self.set_mode_a)
        
        controls.addWidget(self.open_file_btn)
        controls.addWidget(self.change_y_btn)
        controls.addLayout(scale_layout)
        controls.addLayout(cut_buttons_layout)
        controls.addWidget(self.reset_cut_btn)
        controls.addWidget(self.cut_bun)
        controls.addLayout(step_layout)
        controls.addLayout(arrows)
        controls.addWidget(self.reset_btn)
        controls.addWidget(self.save_cut_btn)
        controls.addWidget(self.load_cut_btn)
        controls.addStretch()

        #Start configs
        self.mode = "Cut after"
        self.col_x, self.col_y = ("-","-")
        self.current_scale = 1.0

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select .raw file",
            "",
            "RAW files (*.raw);;All files (*)"
        )
        if not path:
            return
        
        self.load_raw_file(path)

    def load_raw_file(self, path):
        if os.path.isdir(path):
            raws = glob(os.path.join(path, "*raw"))
            if not raws:
                QMessageBox.critical(self, "No data", "No .raw file found in folder.")
                return
            raw_file = raws[0]
        else:
            raw_file = path

        self.raw_file = raw_file
        self.data_folder = os.path.dirname(raw_file)
        self.cut_info_file = os.path.join(self.data_folder, "cut_info.txt")

        with open(raw_file, "r") as f:
            for line in f:
                if line.startswith("#") and "temps  " in line.lower():
                    header_line = line
                    break

        columns = header_line.lstrip("#").strip().split("  ")

        self.df = pd.read_csv(
            raw_file,
            delimiter=" ",
            comment="#",
            skiprows=8,
            names=columns
        )

        self.pointBefore = 0
        self.pointAfter = len(self.df) - 1

        self.x = self.df.iloc[:, 1].to_numpy()
        self.y = self.df.iloc[:, 1].to_numpy()

        self.select_col("x",False)
        self.select_col("y")

        self.draw_plot(preserve_limits=False)


    def select_col(self,axis,draw=True):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        
        column_labels = list(self.df.columns)
        col, _ = QInputDialog.getItem(
            self,
            f"Select {axis.upper()} column",
            f"Choose column for {axis.upper()} axis:",
            column_labels,
            0,
            False
        )

        if draw:
            self.draw_plot(preserve_limits=False)

        if axis == "x":
            self.x = self.df[[col]].to_numpy()
            self.x_full = self.x.copy()
            self.col_x = col
            self.dx_total = 0.0
            self.x0, self.x1 = min(self.x)[0], max(self.x)[0]
            self.step_x.setValue(round(0.02 * (self.x1-self.x0),2))
        elif axis == "y":
            self.y = self.df[[col]].to_numpy()
            self.y_full = self.y.copy()
            self.col_y = col
            self.dy_total = 0.0
            self.y0, self.y1 = min(self.y)[0], max(self.y)[0]
            self.step_y.setValue(round(0.02 * (self.y1-self.y0),2))
        else:
            QMessageBox.critical(self, "No input", "Error selecting column")


        if draw:
            self.draw_plot(preserve_limits=False)

    def save_cut(self):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        with open(self.cut_info_file, "w") as f:
            f.write(f"pointBefore={self.pointBefore}\n")
            f.write(f"pointAfter={self.pointAfter}\n")
            f.write(f"dx={self.dx_total}\n")
            f.write(f"dy={self.dy_total}\n")

        QMessageBox.information(self, "Saved", f"Saved to:\n{self.cut_info_file}")

    def load_cut(self):
        if not os.path.isfile(self.cut_info_file):
            QMessageBox.warning(self, "No file", "No cut_info.txt found.")
            return

        values = {}
        with open(self.cut_info_file, "r") as f:
            for line in f:
                k, v = line.strip().split("=")
                values[k] = float(v) if "." in v else int(v)

        # Restore full data
        self.x = self.x_full.copy()
        self.y = self.y_full.copy()

        self.pointBefore = values["pointBefore"]
        self.pointAfter = values["pointAfter"]

        # Apply displacement
        dx = values.get("dx", 0.0)
        dy = values.get("dy", 0.0)

        self.x += dx
        self.y += dy

        self.dx_total = dx
        self.dy_total = dy

        self.draw_plot()

    def reset_cut(self):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        # Restore full dataset
        self.x = self.x_full.copy()
        self.y = self.y_full.copy()

        # Reset cut and edit state
        self.pointBefore = 0
        self.pointAfter = len(self.x) - 1

        self.draw_plot(preserve_limits = False)

    def set_mode_b(self):
        if self.rb_before.clicked:
            self.rb_after.setChecked(False)
            self.mode = "Cut before"
            self.rb_before.setChecked(True)

    def set_mode_a(self):
        if self.rb_after.clicked:
            self.rb_before.setChecked(False)
            self.mode = "Cut after"
            self.rb_after.setChecked(True)

    def apply_x_scale(self):
        if hasattr(self, "df") is False:
            return

        value = self.x_scale.value()

        if self.rb_divide.isChecked() and value == 0:
            QMessageBox.warning(self, "Invalid value", "Cannot divide by zero.")
            return

        # Always scale from original X column
        if self.rb_multiply.isChecked():
            scaled = self.x_full * value
        else:
            scaled = self.x_full / value

        self.x = scaled.copy()

        self.draw_plot(preserve_limits = False)
                
    def cut_grays(self):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        # Slice for red points
        sl = slice(self.pointBefore, self.pointAfter + 1)

        # Trim dataset to red points
        self.x = self.x[sl].copy()
        self.y = self.y[sl].copy()

        # Reset indices
        self.pointBefore = 0
        self.pointAfter = len(self.x) - 1

        # Store original red points
        self.x_red = self.x.copy()
        self.y_red = self.y.copy()

        self.draw_plot(preserve_limits = False)

    def move_red_axis(self, dx_sign, dy_sign):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        if self.pointAfter <= self.pointBefore:
            return

        dx = self.step_x.value() * dx_sign
        dy = self.step_y.value() * dy_sign

        self.x += dx
        self.y += dy

        self.dx_total += dx
        self.dy_total += dy

        self.draw_plot()

    def reset_pos(self):
        if hasattr(self,"df") is False:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return
        self.x -= self.dx_total
        self.y -= self.dy_total
        
        self.dx_total = 0
        self.dy_total = 0 
        
        self.draw_plot(preserve_limits = False)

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

        self.draw_plot()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    input_path = get_input_path()
    window = CutApp(input_path)

    window.show()
    sys.exit(app.exec_())