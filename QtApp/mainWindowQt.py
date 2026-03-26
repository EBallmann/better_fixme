from PyQt5.QtWidgets import (QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QDialog,
                             QTableWidgetItem, QInputDialog, QCheckBox, QLabel, QScrollArea,
                             QMessageBox, QFileDialog)
from PyQt5.QtCore import Qt
from QtApp.buttonsQt import ColSelect, ArrowBtn, BeforeAfter, CollapsibleBox, CreateTable, UnitOtherDialog
from QtApp.plotQt import PlotWidget, ColPlot
from DataManager import DataModel, RawFileLoader, ConfigSaver, Units
from pathlib import Path


class MainWindow(QMainWindow):
    """Main window — pure orchestrator.

    Bridges the logic layer (DataModel, Units, ConfigSaver) to the Qt widgets.
    No widget reaches back into MainWindow to get state; everything flows
    through signals and explicit method calls.
    """

    def __init__(self, input_path=""):
        super().__init__()

        self._data_model = None
        self._config_saver = None
        self._units = Units()
        self._data_connections = []  # track signal connections for cleanup on re-load

        # ---- Layout ----
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        controls = QVBoxLayout()
        controls.setSpacing(2)
        controls.setContentsMargins(2, 2, 2, 2)
        controls_widget = QWidget()
        controls_widget.setLayout(controls)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(controls_widget)
        scroll.setMinimumWidth(550)

        self.plot_widget = PlotWidget(parent=self)

        main_layout.addWidget(scroll, 1)
        main_layout.addWidget(self.plot_widget, 5)

        # ---- Buttons ----
        self.input_btn = QPushButton("Open .raw file")
        self.reset_btn = QPushButton("Reset points position")
        self.x_axis = ColSelect("X axis")
        self.y_axis = ColSelect("Y axis")
        self.arrows = ArrowBtn(parent=self)
        self.b_a_btn = BeforeAfter()
        self.reset_b_a_btn = QPushButton("Reset cut")
        self.save_btn = QPushButton("Save")
        self.load_btn = QPushButton("Load")

        self.renaming_table = CreateTable(["Raw col", "Add to .dat", "New col name"], self)
        self.units_table = CreateTable(["Raw col", "Raw units", "New units", "Factor"], self)

        # ---- Collapsible groups ----
        grup_input = CollapsibleBox("Input")
        grup_input.addWidget(self.input_btn)
        grup_input.addWidget(self.x_axis)
        grup_input.addWidget(self.y_axis)

        grup_arrows = CollapsibleBox("Adjustment", checked=False)
        grup_arrows.addWidget(self.arrows)
        grup_arrows.addWidget(self.reset_btn)

        grup_cut = CollapsibleBox("Cut points", checked=False)
        grup_cut.addWidget(self.b_a_btn)
        grup_cut.addWidget(self.reset_b_a_btn)

        grup_renamed = CollapsibleBox("Columns to .dat", checked=False)
        grup_renamed.addWidget(QLabel("Non renamed columns will have the same name as in the .raw"))
        grup_renamed.addWidget(self.renaming_table)

        grup_units = CollapsibleBox("Update units", checked=True)
        grup_units.addWidget(self.units_table)

        grup_save_load = CollapsibleBox("Save/Load changes")
        save_load_layout = QHBoxLayout()
        save_load_layout.addWidget(self.save_btn)
        save_load_layout.addWidget(self.load_btn)
        grup_save_load.addLayout(save_load_layout)

        # ---- Controls layout ----
        controls.addWidget(grup_input)
        controls.addWidget(grup_arrows)
        controls.addWidget(grup_cut)
        controls.addWidget(grup_renamed)
        controls.addWidget(grup_units)
        controls.addWidget(grup_save_load)
        controls.addStretch()

        # ---- Static connections (always active) ----
        self.input_btn.clicked.connect(self._on_open_file)
        self.save_btn.clicked.connect(self._on_save)
        self.load_btn.clicked.connect(self._on_load)
        self.b_a_btn.before_after.connect(self.plot_widget.set_mode)
        self.renaming_table.itemChanged.connect(self._handle_renamed_table_edit)
        self.units_table.cellDoubleClicked.connect(self._on_unit_double_click)

        # PlotWidget axis_changed → update arrow step sizes
        self.plot_widget.axis_changed.connect(self._update_step_for_axis)

        # ---- Load initial data if path was provided ----
        if input_path and Path(input_path).exists():
            self._load_from_path(input_path)

    # ---- File loading ----

    def _on_open_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Select .raw file", "", "RAW files (*.raw);;All files (*)"
        )
        if not filepath:
            return
        self._load_from_path(filepath)

    def _load_from_path(self, path):
        """Load a .raw file or folder using the logic layer, then wire up the UI."""
        try:
            loader = RawFileLoader(path)
            name, df, columns, units, name_mismatch = loader.load()
        except (FileNotFoundError, ValueError) as e:
            QMessageBox.critical(self, "Error", str(e))
            return

        if name_mismatch:
            QMessageBox.warning(
                self, "Mismatch name",
                f"The name of the .raw file and the name of the test inside the file "
                f"are different.\n'{loader.raw_file.stem}'\n'{name}'"
            )

        # Create pure data model
        self._data_model = DataModel(name, df, columns, units)
        self._config_saver = ConfigSaver.from_raw_file(loader.raw_file)

        self._connect_to_data_model()

    def _disconnect_data_model_signals(self):
        """Disconnect all signal connections made in _connect_to_data_model."""
        for signal, slot in self._data_connections:
            try:
                signal.disconnect(slot)
            except TypeError:
                pass
        self._data_connections.clear()

    def _track(self, signal, slot):
        """Connect a signal to a slot and track it for later disconnection."""
        signal.connect(slot)
        self._data_connections.append((signal, slot))

    def _connect_to_data_model(self):
        """Wire the data model to all widgets.

        Disconnects any previous connections first so that opening a new file
        does not cause duplicate signal handler invocations.
        """
        self._disconnect_data_model_signals()

        dm = self._data_model

        # Give the plot widget direct read access to the data model
        self.plot_widget.set_data_model(dm)

        # When data model changes, redraw the plot
        dm.on_change(self.plot_widget.draw_main_plot)

        # Column selectors
        self._x_col = ColPlot("X", dm.col_list, 0)
        self._y_col = ColPlot("Y", dm.col_list, 1)

        # Set initial axes
        self.plot_widget.set_axis(self._x_col.axis, self._x_col.col)
        self.plot_widget.set_axis(self._y_col.axis, self._y_col.col)

        # Axis selection buttons → column picker → plot
        self._track(self.x_axis.btn.clicked, self._x_col.select_col)
        self._track(self.y_axis.btn.clicked, self._y_col.select_col)
        x_axis_handler = lambda: self.plot_widget.set_axis(self._x_col.axis, self._x_col.col)
        y_axis_handler = lambda: self.plot_widget.set_axis(self._y_col.axis, self._y_col.col)
        self._track(self._x_col.col_selected, x_axis_handler)
        self._track(self._y_col.col_selected, y_axis_handler)

        # Reset displacement: MainWindow resolves the current columns
        reset_handler = lambda: dm.reset_displacement(self.plot_widget.col_x, self.plot_widget.col_y)
        self._track(self.reset_btn.clicked, reset_handler)

        # Scale: MainWindow resolves the current column from the axis
        x_scale_handler = lambda: dm.set_scale(
            self.x_axis.scale.value(), self.plot_widget.col_x, self.x_axis.getOperation()
        )
        y_scale_handler = lambda: dm.set_scale(
            self.y_axis.scale.value(), self.plot_widget.col_y, self.y_axis.getOperation()
        )
        self._track(self.x_axis.apply.clicked, x_scale_handler)
        self._track(self.y_axis.apply.clicked, y_scale_handler)

        # Arrow displacement: MainWindow resolves axis → column
        self._track(self.arrows.add_delta, self._on_arrow_delta)

        # Plot click → set cut points on data model
        self._track(self.plot_widget.before, dm.set_before)
        self._track(self.plot_widget.after, dm.set_after)
        self._track(self.reset_b_a_btn.clicked, dm.reset_cut_points)

        # Populate tables
        self._refresh_units_table()
        self._refresh_renaming_table()

    # ---- Signal handlers (MainWindow resolves context) ----

    def _on_arrow_delta(self, val, axis):
        """Arrow button pressed. Resolve axis to column name, then call data model."""
        if self._data_model is None:
            return
        col = self.plot_widget.col_x if axis.upper() == "X" else self.plot_widget.col_y
        self._data_model.add_displacement(val, col)

    def _update_step_for_axis(self, axis, col):
        """When the axis changes, compute a reasonable step size and set it on the arrows."""
        if self._data_model is None:
            return
        data = self._data_model.get_col_transformed(col)
        if data is None or len(data) == 0:
            return
        delta = round(0.05 * (max(data) - min(data)) * 100) / 100
        self.arrows.set_step_value(axis, delta)

    # ---- Save / Load ----

    def _on_save(self):
        if self._data_model is None or self._config_saver is None:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return

        if self._config_saver.exists():
            popup = QMessageBox.question(
                self, "Overwrite save",
                "There is already a save file. Do you wish to overwrite it?",
                QMessageBox.StandardButton.Save | QMessageBox.StandardButton.Cancel
            )
            if popup != QMessageBox.StandardButton.Save:
                return

        self._config_saver.save(self._data_model)

    def _on_load(self):
        if self._data_model is None or self._config_saver is None:
            QMessageBox.warning(self, "No data", "Load a file first.")
            return

        success, reason = self._config_saver.load(self._data_model)
        if not success:
            QMessageBox.information(self, "Load failed", reason)

    # ---- Renaming table ----

    def _refresh_renaming_table(self):
        self.renaming_table.setRowCount(0)
        dm = self._data_model

        for row, old in enumerate(dm.col_list):
            self.renaming_table.insertRow(row)
            new = dm.updated_col_names.get(old, "")

            old_item = QTableWidgetItem(old)
            new_item = QTableWidgetItem(new)
            widget = QWidget()
            checkbox = QCheckBox()

            layout = QHBoxLayout()
            layout.addWidget(checkbox)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setAlignment(Qt.AlignCenter)
            widget.setLayout(layout)
            widget.setMinimumSize(30, 30)

            old_item.setFlags(old_item.flags() & ~Qt.ItemIsEditable)
            new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)

            self.renaming_table.setItem(row, 0, old_item)
            self.renaming_table.setCellWidget(row, 1, widget)
            self.renaming_table.setItem(row, 2, new_item)

        self.renaming_table.update_table_height()

    def _handle_renamed_table_edit(self, item):
        if self._data_model is None:
            return
        if item.column() != 2:
            return

        row = item.row()
        old = self.renaming_table.item(row, 0).text()
        new = item.text().strip()
        self._data_model.set_col_rename(old, new)

    def get_active_renamed_columns(self):
        active = []
        for row in range(self.renaming_table.rowCount()):
            cell_widget = self.renaming_table.cellWidget(row, 1)
            if cell_widget is None:
                continue
            checkbox = cell_widget.layout().itemAt(0).widget()
            if checkbox.isChecked():
                old = self.renaming_table.item(row, 0).text()
                new = self.renaming_table.item(row, 2).text()
                active.append((old, new))
        return active

    # ---- Units table ----

    def _refresh_units_table(self):
        self.units_table.setRowCount(0)
        dm = self._data_model

        for row, name in enumerate(dm.col_list):
            self.units_table.insertRow(row)

            raw_unit_value = dm.units_list[row]
            factor_value, new_unit_value = self._units.transform_unit_to_base(name, raw_unit_value)

            raw_name = QTableWidgetItem(name)
            raw_unit = QTableWidgetItem(raw_unit_value)
            new_unit = QTableWidgetItem(new_unit_value)
            factor = QTableWidgetItem(str(factor_value))

            raw_name.setFlags(raw_name.flags() & ~Qt.ItemIsEditable)
            raw_unit.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)
            new_unit.setFlags(new_unit.flags() | Qt.ItemIsEditable)
            factor.setFlags(factor.flags() & ~Qt.ItemIsEditable)

            self.units_table.setItem(row, 0, raw_name)
            self.units_table.setItem(row, 1, raw_unit)
            self.units_table.setItem(row, 2, new_unit)
            self.units_table.setItem(row, 3, factor)

        self._sync_units_from_table()
        self.units_table.update_table_height()
        self.plot_widget.draw_main_plot()

    def _sync_units_from_table(self):
        """Read current units/factors from the table and push them to the data model."""
        if self._data_model is None:
            return
        new_units = []
        new_units_factor = []
        for row in range(self.units_table.rowCount()):
            new_units.append(self.units_table.item(row, 2).text())
            new_units_factor.append(float(self.units_table.item(row, 3).text()))
        self._data_model.set_new_units(new_units, new_units_factor)

    def _on_unit_double_click(self, row, column):
        if column != 2:
            return

        categories = list(self._units.possible_units.keys())
        categories.append("Other")

        try:
            current_category = categories.index(
                self._units.get_unit_type(self.units_table.item(row, 0).text())
            )
        except (ValueError, TypeError):
            current_category = len(categories) - 1

        category, ok = QInputDialog.getItem(
            self, "Select Unit Type", "Choose a unit category:",
            categories, editable=False, current=current_category
        )

        if not ok or not category:
            return

        if category == "Other":
            dialog = UnitOtherDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                unit, factor_value = dialog.get_values()
                if not unit:
                    return
            else:
                return
        else:
            units_dict = self._units.possible_units[category]
            unit_names = list(units_dict.keys())
            unit_names.append("Other")

            try:
                current_unit = unit_names.index(self.units_table.item(row, 2).text())
            except (ValueError, TypeError):
                current_unit = 0

            unit, ok = QInputDialog.getItem(
                self, "Select Unit", f"Choose a unit in '{category}':",
                unit_names, editable=False, current=current_unit
            )

            if not ok or not unit:
                return

            if unit == "Other":
                dialog = UnitOtherDialog(self)
                if dialog.exec_() == QDialog.Accepted:
                    unit, factor_value = dialog.get_values()
                    if not unit:
                        return
                else:
                    return
            else:
                factor_value = units_dict[unit]

        unit_item = QTableWidgetItem(unit)
        factor_item = QTableWidgetItem(str(factor_value))
        unit_item.setFlags(unit_item.flags() | Qt.ItemIsEditable)
        factor_item.setFlags(factor_item.flags() & ~Qt.ItemIsEditable)

        self.units_table.setItem(row, 2, unit_item)
        self.units_table.setItem(row, 3, factor_item)

        self._sync_units_from_table()
        self.plot_widget.draw_main_plot()
        self._update_step_for_axis("X", self.plot_widget.col_x)
        self._update_step_for_axis("Y", self.plot_widget.col_y)
