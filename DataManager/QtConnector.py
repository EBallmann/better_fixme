from PyQt5.QtWidgets import QMessageBox, QFileDialog, QApplication
from abc import ABC, abstractmethod
from . import DbObject, SaveManager, InputData, Units
from QtApp.mainWindowQt import MainWindow
from QtApp.plotQt import ColPlot, PlotWidget
import sys

def execution_mode(type):
    if type == "CLI":
        return CLI()
    elif type == "GUI":
        return GUI(None)  

class UI(ABC):
    def __init__(self):
        self.show_new_units = False
        self.units = Units()
        self.loaded_db = []
        self.curent_db = None

    @abstractmethod
    def message_information(self, title, text):
        pass
    
    @abstractmethod
    def message_critical(self, title, text):
        pass

    @abstractmethod
    def message_warning(self, title, text):
        pass

    @abstractmethod
    def message_save_cancel(self, title, text):
        pass
    
    @abstractmethod
    def open_raw_file(self):
        pass

    def save_fixme_info(self, db: DbObject):
        SaveManager.save(db, self.message_save_cancel)

    def load_fixme_info(self, db: DbObject):
        SaveManager.load(db, self.message_information)

    def load_db_from_path(self, path):
        raw_file_path = InputData.input_raw_file(path)
        if raw_file_path is None:
            return self.message_critical("No data", "No .raw file loaded.")
        db = InputData.load_raw_file(raw_file_path, self.message_warning)
        if db is None:
            return self.message_critical("No data", "No data loaded from the file.")
        return DbObject(db)
    

class CLI(UI):
    NotImplemented
    def __init__(self):
        super().__init__()

    def message_information(self, title, text):
        print(f"{title}: {text}")

    def message_warning(self, title, text):
        print(f"WARNING - {title}: {text}")

    def message_critical(self, title, text):
        print(f"CRITICAL - {title}: {text}")

    def message_save_cancel(self, title, text):
        print(f"{title}: {text}")
        response = input("Type 'save' to save, 'cancel' to cancel: ")
        while response.lower() not in ['save', 'cancel']:
            response = input("Invalid input. Type 'save' to save, 'cancel' to cancel: ")
        return response.lower() == 'save'
    
    def open_raw_file(self):
        path = input("Enter the path to the .raw file: ")
        return path

class GUI(UI):
    def __init__(self, parent):
        self.parent = parent
        super().__init__()
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Data editor")
        self.plot = PlotWidget()
        self.window = MainWindow(self.plot)
        self.window.show()
        self.connections()
        sys.exit(self.app.exec_())

    def connections(self):
        self.window.input_btn.clicked.connect(self.load_db)
        self.window.x_axis_bnt.clicked.connect(lambda: self.set_axis("X"))
        self.window.y_axis_bnt.clicked.connect(lambda: self.set_axis("Y"))
        self.window.b_a_btn.before_after.connect(self.plot.setMode)
        self.window.reset_b_a_btn.clicked.connect(self.reset_before_after)
        self.window.reset_btn.clicked.connect(self.reset_displacement)
        self.window.save_btn.clicked.connect(self.save)
        self.window.load_btn.clicked.connect(self.load)
        self.plot.canvas.mpl_connect("button_press_event", self.plot_onclick)
        self.window.arrows_bnt.add_delta.connect(self.add_delta)
        self.window.renaming_table.itemChanged.connect(self.renamed_table_changed)
        self.window.update_dat.connect(self.dat_checkbox_changed)
        self.window.test_btn.clicked.connect(self.test)

    def message_information(self, title, text):
        QMessageBox.information(self.parent, title, text)

    def message_warning(self, title, text):
        QMessageBox.warning(self.parent, title, text)

    def message_critical(self, title, text):
        QMessageBox.critical(self.parent, title, text)

    def message_save_cancel(self, title, text):
        reply = QMessageBox.question(self.parent, title, text, QMessageBox.Save | QMessageBox.Cancel)
        return reply == QMessageBox.Save
    
    def open_raw_file(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self.parent,
            "Select .raw file",
            "",
            "RAW files (*.raw);;All files (*)"
        )
        if not filepath:
            return None
        return filepath

    def plot_draw(self):
        if self.plot.col_x is None or self.plot.col_y is None:
            return
        self.plot.draw_main_plot(self.curent_db.get_col_transformed(self.plot.col_x), 
                                 self.curent_db.get_col_transformed(self.plot.col_y), 
                                 self.curent_db.pointBefore, 
                                 self.curent_db.pointAfter)

    def plot_onclick(self, event):
        if event is None:
            return
        mode, value = self.plot.onclick(event, 
                            self.curent_db.get_col_transformed(self.plot.col_x), 
                            self.curent_db.get_col_transformed(self.plot.col_y), 
                            self.curent_db.pointBefore, 
                            self.curent_db.pointAfter)
        if mode == "After":
            self.curent_db.pointAfter = value
        else:
            self.curent_db.pointBefore = value
        self.plot_draw()

    def reset_before_after(self):
        if self.curent_db is None:
            return
        self.curent_db.reset_before_after()
        self.plot_draw()

    def add_delta(self,value,axis):
        if self.curent_db is None:
            return self.message_warning("No data", "Please load a .raw file first.")
        if hasattr(self, "col_x") and axis == "X": 
            col = self.col_x
        elif hasattr(self, "col_y") and axis == "Y":
            col = self.col_y
        else:
            return
        if col:
            self.curent_db.add_displacement(col,value)
            self.plot_draw()

    def reset_displacement(self):
        if hasattr(self, "col_x") and hasattr(self, "col_y"): 
            self.curent_db.reset_displacement(self.col_x,self.col_y)
        elif hasattr(self, "col_x"):
            self.curent_db.reset_displacement(self.col_x,self.col_x)
        elif hasattr(self, "col_y"):
            self.curent_db.reset_displacement(self.col_y,self.col_y)
        else:
            return
        self.plot_draw()

    def set_axis(self, axis):
        if self.curent_db is None:
            return self.message_warning("No data", "Please load a .raw file first.")
        col = ColPlot().select_col(axis, self.curent_db.col_list_raw)
        if col:
            if axis == "X":
                self.col_x = col
            elif axis == "Y":
                self.col_y = col
            col_units = self.curent_db.units()[col]
            self.window.arrows_bnt.set_step(axis, self.curent_db.get_col_raw(col))
            self.plot.set_axis(axis, col, col_units)
            self.plot_draw()

    def save(self):
        SaveManager.save(self.curent_db, self.message_save_cancel)

    def load(self):
        if self.curent_db is None:
            return self.message_warning("No data", "Please load a .raw file first.")
        metadata = SaveManager.load(self.curent_db, self.message_save_cancel)
        metadata["path"] = self.curent_db.path
        metadata["name"] = self.curent_db.name
        
        self.curent_db.metadata = metadata

        if metadata != None:
            self.plot_draw()
        self.update_main_window()

    def load_db(self):
        path = self.open_raw_file()
        db = self.load_db_from_path(path)
        if db is not None:
            self.loaded_db.append(db) 
            self.curent_db = db
        self.update_main_window()

    def update_main_window(self):
        db = self.curent_db
        self.window.renaming_table.blockSignals(True)
        self.window.units_table.blockSignals(True)

        self.window.set_tables(db.col_names_dict, db.to_dat, db.units_raw, db.units_new, db.scales)
        
        self.window.renaming_table.blockSignals(False)
        self.window.units_table.blockSignals(False)

    def renamed_table_changed(self, item):
        if item.column() != 2:
            return 

        row = item.row()
        old = self.window.renaming_table.item(row, 0).text()
        new = item.text().strip()

        if not new:
            return

        self.curent_db.set_col_names_new(old,new)   

    def dat_checkbox_changed(self,col,state):
        self.curent_db.to_dat[col] = state

    def test(self):
        self.plot_draw()
        print("Point Before",self.curent_db.pointBefore)
        print("Point After",self.curent_db.pointAfter)

main = execution_mode("GUI")