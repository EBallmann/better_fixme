from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QPushButton, QVBoxLayout, QHBoxLayout, QGroupBox
from QtApp import ColSelect, ArrowBtn, BeforeAfter, DbManager, InputWidget, PlotWidget, ColPlot

#Code for main window. It works for the UI placement, button conections and as a bridge for other functions
class MainWindow(QMainWindow):
    def __init__(self, inputPath=""):
        super().__init__()

        self.db = object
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
        self.arrows = ArrowBtn(parent=self)
        self.test = QPushButton("Test")
        self.btn_b_a = BeforeAfter()
        self.btn_reset_b_a = QPushButton("Reset cut")

        # ---- Buttons groups ----

        grupInput = QGroupBox("Input")
        _grupInput = QVBoxLayout()
        _grupInput.addWidget(self.input_btn)
        _grupInput.addWidget(self.x_axis)
        _grupInput.addWidget(self.y_axis)
        grupInput.setLayout(_grupInput)

        grupArrows = QGroupBox("Ajustment")
        _grupArrows = QVBoxLayout()
        _grupArrows.addWidget(self.arrows)
        _grupArrows.addWidget(self.reset_btn)
        grupArrows.setLayout(_grupArrows)

        grupCut = QGroupBox("Cut points")
        _grupCut = QVBoxLayout()
        _grupCut.addWidget(self.btn_b_a)
        _grupCut.addWidget(self.btn_reset_b_a)
        grupCut.setLayout(_grupCut)

        # ---- test btn ----
        self.test.clicked.connect(self.get_db_instances_list)

        # ---- Connections ----
        self.input = InputWidget(inputPath,parent=self)
        self.input_btn.clicked.connect(self.input.load_raw_file)
        self.input.set_data.connect(self.create_db)
        if inputPath != "": self.create_db(*self.input.get_df_data())
        self.btn_b_a.before_after.connect(self.plot_widget.setMode)
        
        # ---- controls Widget order ----
        
        controls.addWidget(grupInput)
        controls.addWidget(grupArrows)
        controls.addWidget(grupCut)
        controls.addWidget(self.test)
        controls.addStretch()

        # ---- Style Sheet----

        self.setStyleSheet("""
            QGroupBox {
                border: 1px solid #aaa;
                border-radius: 6px;
                margin-top: 10px;
                padding: 10px;
            }

            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 5px;
                left: 10px;
            }
            """)
        
    def temp_func(self):
        print("test")

    def get_db_instances_list(self):
        managers = self.findChildren(DbManager)
        print("DbManager instances:", managers)
        print("Count:", len(managers))

    def create_db(self,*args):
        self.db = DbManager(*args,parent=self)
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
        self.db.draw.connect(self.plot_widget.draw_main_plot)
        self.arrows.add_delta.connect(self.db.add_displacement)
        self.plot_widget.before.connect(self.db.set_before)
        self.plot_widget.after.connect(self.db.set_after)
        self.btn_reset_b_a.clicked.connect(self.db.reset_before_after)
        self.config_connect()