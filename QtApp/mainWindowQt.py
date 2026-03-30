from PyQt5.QtWidgets import (QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QDialog, 
                             QTableWidgetItem, QInputDialog, QCheckBox, QLabel, QScrollArea)
from PyQt5.QtCore import Qt
from QtApp import (ColSelect, ArrowBtn, BeforeAfter, DbObject, InputWidget, Units, UnitOtherDialog,
                   PlotWidget, ColPlot, SaveManeger, CollapsibleBox, CreateTable)
from pathlib import Path

#Code for main window. It works for the UI placement, button conections and as a bridge for other functions
class MainWindow(QMainWindow):
    def __init__(self, inputPath=""):
        super().__init__()

        self.show_new_units = True

        self.db = object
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
        self.x_axis = ColSelect("X axis")
        self.y_axis = ColSelect("Y axis")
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
        self.saveManager = SaveManeger(parent=self)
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
            factor = QTableWidgetItem(str(self.db.new_units_scale[row]))
        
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
        self.db.new_units_scale = new_units_factor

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
        self.db.new_units_scale = new_units_factor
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
        self.x_axis.btn.clicked.connect(self.x_col.select_col)
        self.y_axis.btn.clicked.connect(self.y_col.select_col)
        self.x_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.x_col.axis,self.x_col.col))
        self.y_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.y_col.axis,self.y_col.col))
        self.reset_btn.clicked.connect(self.db.reset_displacement)
        self.x_axis.apply.clicked.connect(lambda: self.db.add_scale(self.x_axis.scale.value(), "X",self.x_axis.getOperation()))
        self.y_axis.apply.clicked.connect(lambda: self.db.add_scale(self.y_axis.scale.value(), "Y",self.y_axis.getOperation()))
        self.db.draw.connect(self.plot_widget.draw_main_plot)
        self.arrows.add_delta.connect(self.db.add_displacement)
        self.plot_widget.before.connect(self.db.set_before)
        self.plot_widget.after.connect(self.db.set_after)
        self.reset_b_a_btn.clicked.connect(self.db.reset_before_after)
        self.refresh_units_table()
        self.refresh_renaming_table()