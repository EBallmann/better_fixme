from PyQt5.QtWidgets import (QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QCheckBox, QLabel)
from PyQt5.QtCore import Qt
from QtApp import ColSelect, ArrowBtn, BeforeAfter, DbObject, InputWidget, PlotWidget, ColPlot, SaveManeger, CollapsibleBox
from pathlib import Path

#Code for main window. It works for the UI placement, button conections and as a bridge for other functions
class MainWindow(QMainWindow):
    def __init__(self, inputPath=""):
        super().__init__()

        self.db = object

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
        controls_widget.setMinimumWidth(500) 

        main_layout.addWidget(controls_widget, 1)
        self.plot_widget = PlotWidget(parent=self)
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
        self.renaming_table = QTableWidget()

        self.renaming_table.setColumnCount(3)
        self.renaming_table.setHorizontalHeaderLabels(["Raw col", "New col name", "Add to .dat"])
        self.renaming_table.horizontalHeader().setStretchLastSection(False)
        self.renaming_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.renaming_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.renaming_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.renaming_table.verticalHeader().setVisible(False)
        self.renaming_table.setSelectionBehavior(self.renaming_table.SelectRows)
        

        # ---- Buttons groups ----

        grupInput = CollapsibleBox("Input")
        grupInput.addWidget(self.input_btn)
        grupInput.addWidget(self.x_axis)
        grupInput.addWidget(self.y_axis)

        grupArrows = CollapsibleBox("Ajustment")
        grupArrows.addWidget(self.arrows)
        grupArrows.addWidget(self.reset_btn)

        grupCut = CollapsibleBox("Cut points")
        grupCut.addWidget(self.b_a_btn)
        grupCut.addWidget(self.reset_b_a_btn)

        grupRenamed = CollapsibleBox("Renamed Columns", checked=True)
        grupRenamed.addWidget(QLabel("Non renamed columns will have the same name as in the .raw"))
        grupRenamed.addWidget(self.renaming_table)

        grupSaveLoad = CollapsibleBox("Save/Load changes")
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
        self.renaming_table.itemChanged.connect(self.handle_table_edit)
        
        # ---- controls Widget order ----
        
        controls.addWidget(grupInput)
        controls.addWidget(grupArrows)
        controls.addWidget(grupCut)
        controls.addWidget(grupRenamed)
        controls.addWidget(grupSaveLoad)
        controls.addWidget(self.test)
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
            layout.setAlignment(Qt.AlignCenter)
            widget.setLayout(layout)
        
            old_item.setFlags(old_item.flags() & ~Qt.ItemIsEditable)
            new_item.setFlags(new_item.flags() | Qt.ItemIsEditable)
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Unchecked)

            self.renaming_table.setItem(row, 0, old_item)
            self.renaming_table.setItem(row, 1, new_item)
            self.renaming_table.setCellWidget(row, 2, widget)

        self.update_table_height()

    def handle_table_edit(self, item):
        if item.column() != 1:
            return  # only allow edits in "New"

        row = item.row()
        old = self.renaming_table.item(row, 0).text()
        new = item.text().strip()

        if not new and new != "":
            return

        self.db.updated_col_names[old] = new

        print(f"Updated: {old} → {new}")

    def update_table_height(self):
        rows = self.renaming_table.rowCount()

        if rows == 0:
            self.renaming_table.setFixedHeight(0)
            return

        row_height = self.renaming_table.verticalHeader().defaultSectionSize()
        header_height = self.renaming_table.horizontalHeader().height()

        max_rows = 6
        visible_rows = min(rows, max_rows)

        height = header_height + row_height * visible_rows + 2
        self.renaming_table.setFixedHeight(height)

    def get_active_renamed_columns(self):
        active = []
        for row in range(self.renaming_table.rowCount()):
            checkbox = self.renaming_table.cellWidget(row, 2).layout().itemAt(0).widget()
            if checkbox.isChecked():
                old = self.renaming_table.item(row, 0).text()
                new = self.renaming_table.item(row, 1).text()
                active.append((old, new))
        return active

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
        self.x_axis.btn.clicked.connect(self.x_col.select_col)
        self.y_axis.btn.clicked.connect(self.y_col.select_col)
        self.x_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.x_col.axis,self.x_col.col))
        self.y_col.col_selected.connect(lambda: self.plot_widget.set_axis(self.y_col.axis,self.y_col.col))
        self.reset_btn.clicked.connect(self.db.reset_displacement)
        self.x_axis.apply.clicked.connect(lambda: self.db.add_scale(self.x_axis.scale.value(), "X",self.x_axis.getOperation()))
        self.y_axis.apply.clicked.connect(lambda: self.db.add_scale(self.y_axis.scale.value(), "Y",self.y_axis.getOperation()))
        self.db.draw.connect(self.plot_widget.draw_main_plot)
        self.refresh_renaming_table()
        self.arrows.add_delta.connect(self.db.add_displacement)
        self.plot_widget.before.connect(self.db.set_before)
        self.plot_widget.after.connect(self.db.set_after)
        self.reset_b_a_btn.clicked.connect(self.db.reset_before_after)
        self.config_connect()