
import maya.api.OpenMaya as om  # type: ignore
import maya.OpenMayaUI as omui  # type: ignore
from maya import cmds  # type: ignore
from PySide2 import QtWidgets  # type: ignore
from PySide2.QtGui import QIntValidator  # type: ignore
from PySide2.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout  # type: ignore
from shiboken2 import wrapInstance  # type: ignore

from .colmap import generate_colmap  # type: ignore
from .rig import create_rig, render  # type: ignore

ui = None

class show_ui_command(om.MPxCommand):
    COMMAND_NAME = "CameraArray_show_ui"
    
    @classmethod
    def creator(cls):
        return show_ui_command()
    #I Shouldn't...
    def doIt(self, args):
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

        layout = QVBoxLayout(self)
        #Create array button
        build_button = QPushButton('Create/Update Array')
        build_button.clicked.connect(self.press_create)
        layout.addWidget(build_button)
        #Render button
        render_button = QPushButton('Render')
        render_button.clicked.connect(self.press_render)
        layout.addWidget(render_button)
        #Density
        density_layout = QHBoxLayout()
        density_label = QLabel('Density:')
        density_layout.addWidget(density_label)
        self.density_button = QLineEdit('1000')
        validator = QIntValidator(1, 9999999) 
        self.density_button.setValidator(validator)
        density_layout.addWidget(self.density_button)
        layout.addLayout(density_layout)
        #COLMAP button
        colmap_button = QPushButton('Export COLMAP')
        colmap_button.clicked.connect(self.press_colmap)
        layout.addWidget(colmap_button)

    def press_create(self):
        create_rig(cmds.ls(selection=True)[0])

    def press_render(self):
        render(cmds.ls(selection=True)[0])

    def press_colmap(self):
        generate_colmap(cmds.ls(selection=True)[0], int(self.density_button.text()))
