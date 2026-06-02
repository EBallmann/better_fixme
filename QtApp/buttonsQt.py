from PyQt5.QtWidgets import (
    QCheckBox, QDialogButtonBox, QWidget, QPushButton, QLabel, QVBoxLayout, QHBoxLayout, QDoubleSpinBox, QTableWidget,
    QButtonGroup, QDialog, QHeaderView, QLineEdit
)
from PyQt5.QtCore import pyqtSignal

#Code for helper functions to organize the buttons
class ArrowBtn(QWidget):
    add_delta = pyqtSignal(float,str)
    def __init__(self):
        super().__init__()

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

        main_layout.addLayout(top_layout)
        main_layout.addLayout(bot_layout)

        up.clicked.connect(lambda:self.arrowMovement("up"))
        left.clicked.connect(lambda:self.arrowMovement("left"))
        down.clicked.connect(lambda:self.arrowMovement("down"))
        right.clicked.connect(lambda:self.arrowMovement("right"))

    def set_step(self,axis,col):
        delta = round(0.05*(max(col)[0]-min(col)[0])*100)/100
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
        self.toggle()
        
    def toggle(self):
        visible = self.toggle_button.isChecked()
        self.content_area.setVisible(visible)
        self.toggle_button.setText(("▼ " if visible else "► ") + self.toggle_button.text().lstrip("▼► "))

    def addWidget(self, widget):
        self.content_layout.addWidget(widget)

    def addLayout(self, layout):
        self.content_layout.addLayout(layout)

class CreateTable(QTableWidget):
    def __init__(self,headers,parent):
        super().__init__(parent)
        self.parent = parent
        self.setColumnCount(len(headers))
        self.setHorizontalHeaderLabels(headers)
        self.horizontalHeader().setStretchLastSection(True)
        self.verticalHeader().setVisible(False)
        self.setSelectionBehavior(self.SelectRows)

    def update_table_height(self):
        rows = self.rowCount()
        self.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        if rows == 0:
            self.setFixedHeight(0)
            return

        row_height = self.verticalHeader().defaultSectionSize()
        header_height = self.horizontalHeader().height()

        max_rows = 6
        visible_rows = min(rows, max_rows)

        height = header_height + row_height * visible_rows + 2
        self.setFixedHeight(height)

class MultiSelectDialog(QDialog):
    def __init__(self, options, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Choose options")
        layout = QVBoxLayout(self)

        text = QLabel("Select which data to save in the template")
        layout.addWidget(text)

        self.checkboxes = []

        for key, value in options.items():
            cb = QCheckBox(key)
            cb.setChecked(value)
            layout.addWidget(cb)
            self.checkboxes.append(cb)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout.addWidget(buttons)

    def selected_options(self):
        return {cb.text(): cb.isChecked() for cb in self.checkboxes}

class UnitOtherDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Custom Unit")

        layout = QVBoxLayout()

        # Unit name
        name_layout = QHBoxLayout()
        name_label = QLabel("Unit name:")
        self.name_edit = QLineEdit()
        name_layout.addWidget(name_label)
        name_layout.addWidget(self.name_edit)

        # Factor
        factor_layout = QHBoxLayout()
        factor_label = QLabel("Conversion factor:")
        self.factor_spin = QDoubleSpinBox()
        self.factor_spin.setDecimals(6)
        self.factor_spin.setRange(-1e9, 1e9)
        self.factor_spin.setValue(1.0)
        factor_layout.addWidget(factor_label)
        factor_layout.addWidget(self.factor_spin)

        # Buttons
        button_layout = QHBoxLayout()
        ok_button = QPushButton("OK")
        cancel_button = QPushButton("Cancel")

        ok_button.clicked.connect(self.accept)
        cancel_button.clicked.connect(self.reject)

        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)

        # Add everything
        layout.addLayout(name_layout)
        layout.addLayout(factor_layout)
        layout.addLayout(button_layout)

        self.setLayout(layout)

    def get_values(self):
        return self.name_edit.text(), self.factor_spin.value()
    