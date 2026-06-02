from PyQt5.QtWidgets import (QAction, QDialog, QInputDialog, QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, 
                             QTableWidgetItem, QCheckBox, QLabel, QScrollArea)
from PyQt5.QtCore import Qt
from QtApp import ArrowBtn, BeforeAfter, PlotWidget, CollapsibleBox, CreateTable, MultiSelectDialog
from PyQt5.QtCore import pyqtSignal

#Code for main window. It works for the UI placement, button conections and as a bridge for other functions
class MainWindow(QMainWindow):
    update_dat = pyqtSignal(str, bool)
    template_options = pyqtSignal(dict)
    def __init__(self, plot_widget:PlotWidget, config=None):
        super().__init__()
        
        #temp config to be change to be loaded from a file and to be changed in the options menu
        self.config = {"load_yaml_on_raw_input": True,"use_template": True}

        #region create menu bar
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("File")

        self.open_action = QAction("Open .raw file", self)
        self.save_action = QAction("Save yaml", self)
        self.load_action = QAction("Load yaml", self)

        file_menu.addAction(self.open_action)
        file_menu.addSeparator()
        file_menu.addAction(self.save_action)
        file_menu.addAction(self.load_action)

        # Template menu
        template_menu = menubar.addMenu("Template")

        self.save_template_action = QAction("Save current as template", self)
        self.load_template_action = QAction("Load template", self)
        self.customise_template_action = QAction("Customise template", self)

        template_menu.addAction(self.save_template_action)
        template_menu.addAction(self.load_template_action)
        template_menu.addAction(self.customise_template_action)
        
        # Options menu
        options_menu = menubar.addMenu("Options")

        self.use_template_action = QAction("Load last used template on startup",self)
        self.load_yaml_on_raw_input_action = QAction("Load yaml on .raw input",self)

        self.use_template_action.setCheckable(True)
        self.use_template_action.setChecked(self.config["use_template"])
        self.load_yaml_on_raw_input_action.setCheckable(True)
        self.load_yaml_on_raw_input_action.setChecked(self.config["load_yaml_on_raw_input"])

        options_menu.addAction(self.use_template_action)
        options_menu.addAction(self.load_yaml_on_raw_input_action)
        #endregion

        #region Layouts and widgets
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
        
        # ---- Plot widget ----
        plot_container = QWidget()
        plot_layout = QVBoxLayout(plot_container)
        plot_layout.setContentsMargins(0, 0, 0, 0)

        self.plot_widget = plot_widget

        main_layout.addWidget(scroll, 1)
        main_layout.addWidget(self.plot_widget, 5)

        # ---- Buttons ----
        self.reset_btn = QPushButton("Reset points position")
        self.x_axis_bnt = QPushButton("X axis")
        self.y_axis_bnt = QPushButton("Y axis")
        self.arrows_bnt = ArrowBtn()
        self.test_btn = QPushButton("Test")
        self.b_a_btn = BeforeAfter()
        self.reset_b_a_btn = QPushButton("Reset cut")
        self.save_btn = QPushButton("Save")
        self.load_btn = QPushButton("Load")
        self.x_to_zero_btn = QPushButton("Set X to 0")
        self.y_to_zero_btn = QPushButton("Set Y to 0")

        # ---- Tables -----

        self.renaming_table = CreateTable(["Raw col", "Add to .dat", "New col name"],self)
        self.units_table = CreateTable(["Raw col","Raw units", "New units", "Factor"],self)

        # ---- Buttons groups ----

        grupInput = CollapsibleBox("Axis")
        grupInput.addWidget(self.x_axis_bnt)
        grupInput.addWidget(self.y_axis_bnt)

        grupArrows = CollapsibleBox("Ajustment", checked=False)
        _to_zero_layout = QHBoxLayout()
        _to_zero_layout.addWidget(self.x_to_zero_btn)
        _to_zero_layout.addWidget(self.y_to_zero_btn)
        grupArrows.addWidget(self.arrows_bnt)
        grupArrows.addLayout(_to_zero_layout)
        grupArrows.addWidget(self.reset_btn)

        grupCut = CollapsibleBox("Cut points", checked=False)
        grupCut.addWidget(self.b_a_btn)
        grupCut.addWidget(self.reset_b_a_btn)

        grupRenamed = CollapsibleBox("Columns to .dat", checked=False)
        grupRenamed.addWidget(QLabel("Non renamed columns will have the same name as in the .raw"))
        grupRenamed.addWidget(self.renaming_table)

        grupUnits = CollapsibleBox("Update units", checked=False)
        grupUnits.addWidget(self.units_table)
        #endregion

        #region wifgets order
        controls.addWidget(grupInput)
        controls.addWidget(grupArrows)
        controls.addWidget(grupCut)
        controls.addWidget(grupRenamed)
        controls.addWidget(grupUnits)
        controls.addWidget(self.test_btn)
        controls.addStretch()
        #endregion

        #region create shortcuts
        self.save_action.setShortcut("Ctrl+S")
        #endregion

    def renaming_table_rows(self,values,row):
        old = values[0]
        new= values[1]

        old_item = QTableWidgetItem(old)
        new_item = QTableWidgetItem(new)
        check_item = QTableWidgetItem()
        widget = QWidget()
        checkbox = QCheckBox()

        layout = QHBoxLayout()
        layout.addWidget(checkbox)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setAlignment(Qt.AlignCenter)
        widget.setLayout(layout)

        widget.setMinimumSize(30,30)
        old_item.setFlags(old_item.flags() & ~Qt.ItemIsEditable)
        new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)
        check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
        checkbox.setChecked(values[2])

        self.renaming_table.setItem(row, 0, old_item)
        self.renaming_table.setCellWidget(row, 1, widget)
        self.renaming_table.setItem(row, 2, new_item)
        checkbox.stateChanged.connect(lambda: self.update_checkbox_renaming_table(row))

    def update_checkbox_renaming_table(self,row,):
        checkbox = self.renaming_table.cellWidget(row, 1).layout().itemAt(0).widget()
        old = self.renaming_table.item(row, 0).text()
        self.update_dat.emit(old, checkbox.isChecked())

    def unit_table_rows(self, values, row):  
        raw_name = QTableWidgetItem(values[0])
        raw_unit = QTableWidgetItem(values[1])
        new_unit = QTableWidgetItem(values[2])
        factor = QTableWidgetItem(str(values[3]))
    
        raw_name.setFlags(raw_name.flags() & ~Qt.ItemIsEditable)
        raw_unit.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)
        new_unit.setFlags(raw_unit.flags() | Qt.ItemIsEditable)
        factor.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)

        self.units_table.setItem(row, 0, raw_name)
        self.units_table.setItem(row, 1, raw_unit)
        self.units_table.setItem(row, 2, new_unit)
        self.units_table.setItem(row, 3, factor)

    def set_tables(self,name:dict,to_dat:dict, units_raw:dict, units_new:dict, scales:dict):
        self.renaming_table.setRowCount(0)
        self.units_table.setRowCount(0)

        for row, items in enumerate(name.items()):
            self.renaming_table.insertRow(row)
            self.units_table.insertRow(row)

            values_renaming = (items[0],items[1],to_dat[items[0]])
            values_units = (items[0],units_raw[items[0]],units_new[items[0]],scales[items[0]])
            
            self.renaming_table_rows(values_renaming,row)
            self.unit_table_rows(values_units,row)
            
        self.renaming_table.update_table_height()
        self.units_table.update_table_height()

    def customise_template(self, options):
        dialog = MultiSelectDialog(options, self)
        if dialog.exec_() == QDialog.Accepted:
            selected_options = dialog.selected_options()
            print("Selected options:", selected_options)
            self.template_options.emit(selected_options)
"""
class MainWindow2(QMainWindow):
    def __init__(self, inputPath=""):
        super().__init__()

        self.show_new_units = True

        self.units = Units()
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
        
        plot_container = QWidget()
        plot_layout = QVBoxLayout(plot_container)
        plot_layout.setContentsMargins(0, 0, 0, 0)

        self.plot_widget = PlotWidget(parent=self)

        main_layout.addWidget(scroll, 1)
        main_layout.addWidget(self.plot_widget, 5)

        # ---- Buttons ----
        self.input_btn =QPushButton("Open .raw file")
        self.reset_btn = QPushButton("Reset points position")
        self.x_axis = QPushButton("X axis")
        self.y_axis = QPushButton("Y axis")
        self.arrows = ArrowBtn(parent=self)
        self.test = QPushButton("Test")
        self.b_a_btn = BeforeAfter()
        self.reset_b_a_btn = QPushButton("Reset cut")
        self.save_btn = QPushButton("Save")
        self.load_btn = QPushButton("Load")

        self.renaming_table = CreateTable(["Raw col", "Add to .dat", "New col name"],self)
        self.units_table = CreateTable(["Raw col","Raw units", "New units", "Factor"],self)

        # ---- Buttons groups ----

        grupInput = CollapsibleBox("Input")
        grupInput.addWidget(self.input_btn)
        grupInput.addWidget(self.x_axis)
        grupInput.addWidget(self.y_axis)

        grupArrows = CollapsibleBox("Ajustment", checked=False)
        grupArrows.addWidget(self.arrows)
        grupArrows.addWidget(self.reset_btn)

        grupCut = CollapsibleBox("Cut points", checked=False)
        grupCut.addWidget(self.b_a_btn)
        grupCut.addWidget(self.reset_b_a_btn)

        grupRenamed = CollapsibleBox("Columns to .dat", checked=False)
        grupRenamed.addWidget(QLabel("Non renamed columns will have the same name as in the .raw"))
        grupRenamed.addWidget(self.renaming_table)

        grupUnits = CollapsibleBox("Update units", checked=False)
        grupUnits.addWidget(self.units_table)

        grupSaveLoad = CollapsibleBox("Save/Load changes",checked=False)
        _grupSaveLoad = QHBoxLayout() 
        _grupSaveLoad.addWidget(self.save_btn) 
        _grupSaveLoad.addWidget(self.load_btn) 
        grupSaveLoad.addLayout(_grupSaveLoad)

        # ---- test btn ----
        self.test.clicked.connect(self.temp_func)

        # ---- Connections ----
        self.input = InputWidget(inputPath,parent=self)
        self.input_btn.clicked.connect(self.input.load_raw_file)
        self.input.set_data.connect(self.create_db)
        self.saveManager = SaveManager(parent=self)
        self.save_btn.clicked.connect(lambda: self.saveManager.save(self.db))
        self.load_btn.clicked.connect(lambda: self.saveManager.load(self.db))
        if inputPath != "" and Path(inputPath).exists(): 
            self.create_db(*self.input.get_df_data())
        self.b_a_btn.before_after.connect(self.plot_widget.setMode)
        self.renaming_table.itemChanged.connect(self.handle_renamed_table_edit)
        self.units_table.cellDoubleClicked.connect(self.on_unit_double_click)
        
        # ---- controls Widget order ----
        
        controls.addWidget(grupInput)
        controls.addWidget(grupArrows)
        controls.addWidget(grupCut)
        controls.addWidget(grupRenamed)
        controls.addWidget(grupUnits)
        controls.addWidget(grupSaveLoad)
        #controls.addWidget(self.test)
        controls.addStretch()

    def temp_func(self):
        print(self.get_active_renamed_columns())

    def get_db_instances_list(self):
        managers = self.findChildren(DbObject)
        print("DbObject instances:", managers)
        print("Count:", len(managers))

    def refresh_renaming_table(self):
        self.renaming_table.setRowCount(0)

        for row, old in enumerate(self.db.col_list):
            self.renaming_table.insertRow(row)
            try:
                new = self.db.updated_col_names[old]
            except:
                new = ""

            old_item = QTableWidgetItem(old)
            new_item = QTableWidgetItem(new)
            check_item = QTableWidgetItem()
            widget = QWidget()
            checkbox = QCheckBox()

            layout = QHBoxLayout()
            layout.addWidget(checkbox)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setAlignment(Qt.AlignCenter)
            widget.setLayout(layout)

            widget.setMinimumSize(30,30)
        
            old_item.setFlags(old_item.flags() & ~Qt.ItemIsEditable)
            new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Unchecked)

            self.renaming_table.setItem(row, 0, old_item)
            self.renaming_table.setCellWidget(row, 1, widget)
            self.renaming_table.setItem(row, 2, new_item)
            
        self.renaming_table.update_table_height()

    def handle_renamed_table_edit(self, item):
        if item.column() != 1:
            return 

        row = item.row()
        old = self.renaming_table.item(row, 0).text()
        new = item.text().strip()

        if not new and new != "":
            return

        self.db.updated_col_names[old] = new

    def get_active_renamed_columns(self):
        active = {}
        for row in range(self.renaming_table.rowCount()):
            checkbox = self.renaming_table.cellWidget(row, 1).layout().itemAt(0).widget()
            if checkbox.isChecked():
                old = self.renaming_table.item(row, 0).text()
                new = self.renaming_table.item(row, 2).text()
                active[old] = new
        for name in self.db.col_list:
            if name not in active.keys():
                self.db.updated_col_names[name] = ""
                self.db.to_dat[name] = False
            else:
                self.db.updated_col_names[name] = active[name]
                self.db.to_dat[name] = True
        return active

    def update_tables(self):
        for row, name in enumerate(self.db.col_list): 
            raw_name = QTableWidgetItem(name)
            raw_unit = QTableWidgetItem(self.db.units_list[row])
            new_unit = QTableWidgetItem(self.db.new_units_list[row])
            factor = QTableWidgetItem(str(self.db.scale_df[row]))
        
            raw_name.setFlags(raw_name.flags() & ~Qt.ItemIsEditable)
            raw_unit.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)
            new_unit.setFlags(raw_unit.flags() | Qt.ItemIsEditable)
            factor.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)

            self.units_table.setItem(row, 0, raw_name)
            self.units_table.setItem(row, 1, raw_unit)
            self.units_table.setItem(row, 2, new_unit)
            self.units_table.setItem(row, 3, factor)

            old_name = QTableWidgetItem(name)
            new_item = QTableWidgetItem(self.db.updated_col_names[name])
            check_item = QTableWidgetItem()
            widget = QWidget()
            checkbox = QCheckBox()

            layout = QHBoxLayout()
            layout.addWidget(checkbox)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setAlignment(Qt.AlignCenter)
            widget.setLayout(layout)

            widget.setMinimumSize(30,30)
            checkbox.setChecked(self.db.to_dat[name])
            new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            checkbox.setChecked(self.db.to_dat[name])

            self.renaming_table.setItem(row, 0, old_name)
            self.renaming_table.setCellWidget(row, 1, widget)
            self.renaming_table.setItem(row, 2, new_item)



    def refresh_units_table(self):
        self.units_table.setRowCount(0)

        for row, name in enumerate(self.db.col_list):
            self.units_table.insertRow(row)

            raw_unit_value = self.db.units_list[row]
            factor_value, new_unit_value  = self.units.transform_unit_to_base(name,raw_unit_value)

            raw_name = QTableWidgetItem(name)
            raw_unit = QTableWidgetItem(raw_unit_value)
            new_unit = QTableWidgetItem(new_unit_value)
            factor = QTableWidgetItem(str(factor_value))
        
            raw_name.setFlags(raw_name.flags() & ~Qt.ItemIsEditable)
            raw_unit.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)
            new_unit.setFlags(raw_unit.flags() | Qt.ItemIsEditable)
            factor.setFlags(raw_unit.flags() & ~Qt.ItemIsEditable)

            self.units_table.setItem(row, 0, raw_name)
            self.units_table.setItem(row, 1, raw_unit)
            self.units_table.setItem(row, 2, new_unit)
            self.units_table.setItem(row, 3, factor)

        new_units = []
        new_units_factor = []

        for row in range(self.units_table.rowCount()):
            new_units.append(self.units_table.item(row, 2).text())
            new_units_factor.append(float(self.units_table.item(row, 3).text()))
        
        self.db.new_units_list = new_units
        self.db.scale_df = new_units_factor

        self.units_table.update_table_height()
        self.plot_widget.draw_main_plot()

    def on_unit_double_click(self, row, column):
        if column != 2:
            return

        categories = list(self.units.possible_units.keys())
        categories.append("Other")

        try:
            current_category = categories.index(self.units.get_unit_type(self.units_table.item(row, 0).text()))
        except:
            current_category = len(categories)-1

        category, ok = QInputDialog.getItem(
            self,
            "Select Unit Type",
            "Choose a unit category:",
            categories,
            editable=False,
            current=current_category
        )
        
        if not ok or not category:
            return
        elif category == "Other":
            dialog = UnitOtherDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                unit, factor_value = dialog.get_values()

                if not unit:
                    return
            else:
                return
        else:
            units_dict = self.units.possible_units[category]
            units = list(units_dict.keys())
            units.append("Other")
            
            try:
                current_unit = units.index(self.units_table.item(row, 2).text())
            except:
                current_unit = 0

            unit, ok = QInputDialog.getItem(
                self,
                "Select Unit",
                f"Choose a unit in '{category}':",
                units,
                editable=False,
                current=current_unit
            )

            if not ok or not unit:
                return
            elif unit == "Other":
                dialog = UnitOtherDialog(self)
                if dialog.exec_() == QDialog.Accepted:
                    unit, factor_value = dialog.get_values()

                    if not unit:
                        return
                else:
                    return
            
            factor_value = units_dict[unit]
            
    
        unit_item = QTableWidgetItem(unit)
        factor_item = QTableWidgetItem(str(factor_value))

        unit_item.setFlags(unit_item.flags() | Qt.ItemIsEditable)
        factor_item.setFlags(factor_item.flags() & ~Qt.ItemIsEditable)

        self.units_table.setItem(row, 2, unit_item)
        self.units_table.setItem(row, 3, factor_item)

        new_units = []
        new_units_factor = []

        for row in range(self.units_table.rowCount()):
            new_units.append(self.units_table.item(row, 2).text())
            new_units_factor.append(float(self.units_table.item(row, 3).text()))
        
        self.db.new_units_list = new_units
        self.db.scale_df = new_units_factor
        self.plot_widget.draw_main_plot()
        self.arrows.set_step("X",self.plot_widget.col_x)
        self.arrows.set_step("Y",self.plot_widget.col_y)

    def create_db(self,*args):
        self.db = DbObject(*args,parent=self)
        self.connect_to_db()

    def update_db(self):
        self.arrows.db_manager = self.db
        self.plot_widget.db_manager = self.db

    def config_connect(self):
        self.plot_widget.set_axis(self.x_col.axis,self.x_col.col)
        self.plot_widget.set_axis(self.y_col.axis,self.y_col.col)
    
    def connect_to_db(self):
        self.update_db()
        self.x_col = ColPlot("X",self.db.col_list,0)
        self.y_col = ColPlot("Y",self.db.col_list,1)
        self.config_connect()
        self.x_axis.clicked.connect(self.x_col.select_col)
        self.y_axis.clicked.connect(self.y_col.select_col)
        self.x_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.x_col.axis,self.x_col.col))
        self.y_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.y_col.axis,self.y_col.col))
        self.reset_btn.clicked.connect(self.db.reset_displacement)
        self.db.draw.connect(self.plot_widget.draw_main_plot)
        self.arrows.add_delta.connect(self.db.add_displacement)
        self.plot_widget.before.connect(self.db.set_before)
        self.plot_widget.after.connect(self.db.set_after)
        self.reset_b_a_btn.clicked.connect(self.db.reset_before_after)
        self.refresh_units_table()
        self.refresh_renaming_table()
"""