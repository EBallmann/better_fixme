from PyQt5.QtWidgets import (
    QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QDoubleSpinBox, QRadioButton,
    QMenu, QWidgetAction, QRadioButton, QButtonGroup, QDialog, QComboBox, QLineEdit
)
from PyQt5.QtCore import pyqtSignal


#Code for helper functions to organize the buttons
class ColSelect(QWidget):

    def __init__(self,bName=""):
        super().__init__()

        
        self.name = bName
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Main button
        self.btn = QPushButton(bName)

        # Gear button
        self.menu_btn = QPushButton("⚙")
        self.menu_btn.setFixedWidth(30)

        main_layout.addWidget(self.btn)
        main_layout.addWidget(self.menu_btn)

        # ---- Menu ----
        self.menu = QMenu(self)

        scale_widget = QWidget()
        scale_layout = QVBoxLayout(scale_widget)

        scale_layout.addWidget(QLabel("Scale value"))

        self.scale = QDoubleSpinBox()
        self.scale.setDecimals(6)
        self.scale.setRange(-1e6, 1e6)
        self.scale.setValue(1.0)
        scale_layout.addWidget(self.scale)

        self.multiply = QRadioButton("Multiply")
        self.divide = QRadioButton("Divide")
        self.multiply.setChecked(True)

        self.apply = QPushButton("Apply")

        scale_layout.addWidget(self.multiply)
        scale_layout.addWidget(self.divide)
        scale_layout.addWidget(self.apply)
        scale_layout.addStretch()

        action = QWidgetAction(self.menu)
        action.setDefaultWidget(scale_widget)
        self.menu.addAction(action)

        self.menu_btn.setMenu(self.menu)

    def getOperation(self):
        operation = "Multiply" if self.multiply.isChecked() else "Divide"
        return operation
        

class ArrowBtn(QWidget):
    add_delta = pyqtSignal(float,str)
    def __init__(self,parent=None):
        super().__init__(parent)
        
        self.main_window = parent
        self.db_manager = self.main_window.db

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        top_layout = QHBoxLayout()
        bot_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)
        bot_layout.setContentsMargins(0, 0, 0, 0)

        dx_layout = QHBoxLayout()
        dy_layout = QHBoxLayout()
        
        self.step_x = QDoubleSpinBox()
        self.step_x.setDecimals(4)
        self.step_x.setRange(0, 1e6)

        self.step_y = QDoubleSpinBox()
        self.step_y.setDecimals(4)
        self.step_y.setRange(0, 1e6)        

        # Arrow buttons
        up = QPushButton("↑")
        down = QPushButton("↓")
        left = QPushButton("←")
        right = QPushButton("→")

        dx_layout.addWidget(QLabel("ΔX"))
        dx_layout.addWidget(self.step_x)
        dy_layout.addWidget(QLabel("ΔY"))
        dy_layout.addWidget(self.step_y)
    
        top_layout.addLayout(dx_layout,1)
        top_layout.addWidget(up,1)
        top_layout.addLayout(dy_layout,1)

        bot_layout.addWidget(left)
        bot_layout.addWidget(down)
        bot_layout.addWidget(right)

        #up.setFixedWidth(140)

        main_layout.addLayout(top_layout)
        main_layout.addLayout(bot_layout)

        up.clicked.connect(lambda:self.arrowMovement("up"))
        left.clicked.connect(lambda:self.arrowMovement("left"))
        down.clicked.connect(lambda:self.arrowMovement("down"))
        right.clicked.connect(lambda:self.arrowMovement("right"))

    def set_step(self,axis,col):
        data = self.db_manager.get_col_transformed(col) 
        delta = round(0.05*(max(data)-min(data))*100)/100
        if axis.upper() == "X":
            self.step_x.setValue(delta)
        elif axis.upper() == "Y":
            self.step_y.setValue(delta)
    
    def arrowMovement(self,direction):
        if direction in ["left","down"]:
            m = -1
        else:
            m = 1
        if direction in ["left","right"]:
            self.add_delta.emit(m*self.step_x.value(),"X")
        elif direction in ["up","down"]:
            self.add_delta.emit(m*self.step_y.value(),"Y")

class BeforeAfter(QWidget):
    before_after = pyqtSignal(str)
    def __init__(self):
        super().__init__()

        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

        self.btn_after = QPushButton("Cut after")
        self.btn_before = QPushButton("Cut before")
        
        main_layout.addWidget(self.btn_before)
        main_layout.addWidget(self.btn_after)

        self.btn_before.setCheckable(True)
        self.btn_after.setCheckable(True)
        self.btn_after.setChecked(True)

        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.group.addButton(self.btn_before)
        self.group.addButton(self.btn_after)

        self.btn_before.clicked.connect(self.set_mode_b)
        self.btn_after.clicked.connect(self.set_mode_a)

    def set_mode_b(self):
        self.btn_after.setChecked(False)
        self.before_after.emit("Cut before")
        self.btn_before.setChecked(True)

    def set_mode_a(self):
        self.btn_before.setChecked(False)
        self.before_after.emit("Cut after")
        self.btn_after.setChecked(True)

class CollapsibleBox(QWidget):
    def __init__(self, title="",checked=True, parent=None):
        super().__init__(parent)

        if checked:
            self.toggle_button = QPushButton("▼ "+title)
            self.toggle_button.setCheckable(True)
            self.toggle_button.setChecked(True)
        else:
            self.toggle_button = QPushButton("► "+title)
            self.toggle_button.setCheckable(True)
            self.toggle_button.setChecked(False)

        self.toggle_button.clicked.connect(self.toggle)

        self.content_area = QWidget()
        self.content_layout = QVBoxLayout(self.content_area)
        self.content_layout.setContentsMargins(10, 1, 10, 1)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.toggle_button)
        main_layout.addWidget(self.content_area)

        self.toggle_button.setStyleSheet("""
            QPushButton {
                background-color: #eee;
                border: 1px solid #aaa;
                margin: 0px;
                border-radius: 5px;
                padding: 5px 8px;
                text-align: left;
            }
            QPushButton:checked {
                background-color: #ddd;
            }
        """)

    def toggle(self):
        visible = self.toggle_button.isChecked()
        self.content_area.setVisible(visible)
        self.toggle_button.setText(("▼ " if visible else "► ") + self.toggle_button.text().lstrip("▼► "))

    def addWidget(self, widget):
        self.content_layout.addWidget(widget)

    def addLayout(self, layout):
        self.content_layout.addLayout(layout)

class RenameColumnDialog(QDialog):
    def __init__(self, col_list, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Rename Column")

        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("Select column:"))
        self.combo = QComboBox()
        self.combo.addItems(col_list)
        layout.addWidget(self.combo)

        layout.addWidget(QLabel("New name:"))
        self.textbox = QLineEdit()
        layout.addWidget(self.textbox)

        self.ok_btn = QPushButton("Rename")
        self.ok_btn.clicked.connect(self.accept)
        layout.addWidget(self.ok_btn)

    def get_values(self):
        return self.combo.currentText(), self.textbox.text()