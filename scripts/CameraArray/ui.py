
import maya.api.OpenMaya as om  # type: ignore
import maya.OpenMayaUI as omui  # type: ignore
from maya import cmds  # type: ignore
from PySide2 import QtWidgets  # type: ignore
from PySide2.QtCore import Qt  # type: ignore
from PySide2.QtGui import QValidator  # type: ignore
from PySide2.QtWidgets import QCheckBox, QFormLayout, QLineEdit, QPushButton, QSpinBox  # type: ignore
from shiboken2 import wrapInstance  # type: ignore

from .colmap import generate_colmap  # type: ignore
from .rig import create_array, render  # type: ignore

ui = None

class show_ui_command(om.MPxCommand):
    
    COMMAND_NAME = "CameraArray_show_ui"
    
    @staticmethod
    def creator():
        return show_ui_command()

    @staticmethod
    def flags():
        return om.MSyntax()
    #I Shouldn't...
    def doIt(self, _):
        global ui
        #Kill old window
        if ui is not None:
            ui.close()
            ui.deleteLater()
        #Show window
        main_window_ptr = omui.MQtUtil.mainWindow()
        instance = wrapInstance(int(main_window_ptr), QtWidgets.QWidget)
        ui = CameraArrayWindow(instance)
        ui.show()

class CameraArrayWindow(QtWidgets.QDialog):

    def __init__(self, parent):
        super().__init__(parent)
        
        self.setWindowTitle("Camera Array tool")

        self.setFixedWidth(200)

        layout = QFormLayout(self)
        layout.setLabelAlignment(Qt.AlignLeft)
        layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        #Create array
        self.inversed_check = QCheckBox()
        self.inversed_check.setChecked(True)
        layout.addRow("Inversed", self.inversed_check)

        build_button = QPushButton("Create/Update Array")
        build_button.clicked.connect(self.press_create)
        layout.addRow(build_button)
        #Render
        self.prefix_line = QLineEdit()
        layout.addRow("Prefix", self.prefix_line)

        render_button = QPushButton("Render")
        render_button.clicked.connect(self.press_render)
        layout.addRow(render_button)
        #COLMAP
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 999999)
        self.count_spin.setSuffix(" pts")
        self.count_spin.setValue(1000)
        layout.addRow("Count", self.count_spin)

        self.seed_line = QLineEdit("42")
        layout.addRow("Seed", self.seed_line)

        self.relax_spin = QSpinBox()
        self.relax_spin.setRange(1, 99)
        self.relax_spin.setValue(1)
        layout.addRow("Relax Iterations", self.relax_spin)

        self.point_color_check = QCheckBox()
        self.point_color_check.setChecked(True)
        layout.addRow("Point Color", self.point_color_check)

        colmap_button = QPushButton("Export COLMAP")
        colmap_button.clicked.connect(self.press_colmap)
        layout.addRow(colmap_button)

    def press_create(self):
        create_array(cmds.ls(selection=True)[0], self.inversed_check.isChecked())

    def press_render(self):
        render(cmds.ls(selection=True)[0], self.prefix_line.text())

    def press_colmap(self):
        generate_colmap(cmds.ls(selection=True)[0], self.count_spin.value(), self.prefix_line.text(), self.point_color_check.isChecked(), self.relax_spin.value(), self.seed_line.text())
