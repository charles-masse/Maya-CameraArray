
import maya.api.OpenMaya as om  # type: ignore
import maya.OpenMayaUI as omui  # type: ignore
from maya import cmds  # type: ignore
from PySide2 import QtWidgets  # type: ignore
from PySide2.QtCore import QRegularExpression, Qt  # type: ignore
from PySide2.QtGui import QRegularExpressionValidator  # type: ignore
from PySide2.QtWidgets import (  # type: ignore
    QCheckBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSpinBox,
)
from shiboken2 import wrapInstance  # type: ignore

from .colmap import generate_colmap
from .render import render
from .rig import create_array

INT_MAX = 2**31 - 1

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

        self.setFixedWidth(230)

        layout = QFormLayout(self)
        layout.setLabelAlignment(Qt.AlignLeft)
        layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)
        #Array        
        array_frame = QtWidgets.QFrame(self)
        array_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)

        array_layout = QFormLayout(array_frame)
        array_layout.setLabelAlignment(Qt.AlignLeft)
        array_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.inversed_check = QCheckBox()
        self.inversed_check.setChecked(True)
        array_layout.addRow("Inversed", self.inversed_check)

        build_button = QPushButton("Create/Update Array")
        build_button.clicked.connect(self.press_create)
        array_layout.addRow(build_button)
        layout.addRow(array_frame)
        #Export
        export_frame = QtWidgets.QFrame(self)
        export_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)

        export_layout = QFormLayout(export_frame)
        export_layout.setLabelAlignment(Qt.AlignLeft)
        export_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.prefix_line = QLineEdit("CameraArray")
        self.prefix_line.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"^[^/\\]*$"), self.prefix_line)
        )
        export_layout.addRow("Prefix", self.prefix_line)
        
        animated_frame = QtWidgets.QFrame(self)
        animated_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)

        animated_layout = QFormLayout(animated_frame)
        animated_layout.setLabelAlignment(Qt.AlignLeft)
        animated_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.animated_check = QCheckBox()
        animated_layout.addRow("Animated", self.animated_check)

        self.start_frame_spin = QSpinBox()
        self.start_frame_spin.setRange(0, INT_MAX)
        self.start_frame_spin.setValue(int(cmds.playbackOptions(q=1, minTime=1)))
        animated_layout.addRow("Start Frame", self.start_frame_spin)

        self.end_frame_spin = QSpinBox()
        self.end_frame_spin.setRange(0, INT_MAX)
        self.end_frame_spin.setValue(int(cmds.playbackOptions(q=1, maxTime=1)))
        animated_layout.addRow("End Frame", self.end_frame_spin)
        export_layout.addRow(animated_frame)
        #Render        
        render_frame = QtWidgets.QFrame(self)
        render_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)

        render_layout = QFormLayout(render_frame)
        render_layout.setLabelAlignment(Qt.AlignLeft)
        render_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.colmap_after_render_check = QCheckBox("Export COLMAP after render")
        render_layout.addRow(self.colmap_after_render_check)

        render_button = QPushButton("Render")
        render_button.clicked.connect(self.press_render)
        render_layout.addRow(render_button)
        export_layout.addRow(render_frame)
        #COLMAP        
        colmap_frame = QtWidgets.QFrame(self)
        colmap_frame.setFrameShape(QtWidgets.QFrame.StyledPanel)
        
        colmap_layout = QFormLayout(colmap_frame)
        colmap_layout.setLabelAlignment(Qt.AlignLeft)
        colmap_layout.setFormAlignment(Qt.AlignLeft | Qt.AlignTop)

        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, INT_MAX)
        self.count_spin.setSuffix(" pts")
        self.count_spin.setValue(1000)
        colmap_layout.addRow("Point Count", self.count_spin)

        self.relax_spin = QSpinBox()
        self.relax_spin.setRange(0, 99)
        self.relax_spin.setValue(0)
        colmap_layout.addRow("Relax Iterations", self.relax_spin)

        self.point_color_check = QCheckBox()
        self.point_color_check.setChecked(True)
        colmap_layout.addRow("Point Color", self.point_color_check)

        self.seed_line = QLineEdit("42")
        colmap_layout.addRow("Seed", self.seed_line)

        colmap_button = QPushButton("Export COLMAP")
        colmap_button.clicked.connect(self.press_colmap)
        colmap_layout.addRow(colmap_button)
        export_layout.addRow(colmap_frame)
        layout.addRow(export_frame)

    def press_create(self):
        create_array(cmds.ls(selection=True)[0], self.inversed_check.isChecked())

    def press_render(self):
        start = self.start_frame_spin.value() if self.animated_check.isChecked() else None
        end = self.end_frame_spin.value() if self.animated_check.isChecked() else None

        if self.colmap_after_render_check.isChecked():

            colmap_settings = {
                "cam_rig": cmds.ls(selection=True)[0],
                "count": self.count_spin.value(),
                "directory": self.prefix_line.text(),
                "pointColor": self.point_color_check.isChecked(),
                "relaxIterations": self.relax_spin.value(),
                "seed": self.seed_line.text()
            }

        else:
            colmap_settings = {}

        render(cmds.ls(selection=True)[0], self.prefix_line.text(), start, end, colmap_settings)

    def press_colmap(self):

        if self.animated_check.isChecked():

            original_frame = cmds.currentTime(query=True)

            for frame in range(self.start_frame_spin.value(), self.end_frame_spin.value() + 1):
                
                cmds.currentTime(frame)

                frame_padding = str(frame).zfill(4)
                generate_colmap(cmds.ls(selection=True)[0], self.count_spin.value(), f"{self.prefix_line.text()}_{frame_padding}", self.point_color_check.isChecked(), self.relax_spin.value(), self.seed_line.text())
            #Return to the user's original frame
            cmds.currentTime(int(original_frame))

        else:
            generate_colmap(cmds.ls(selection=True)[0], self.count_spin.value(), self.prefix_line.text(), self.point_color_check.isChecked(), self.relax_spin.value(), self.seed_line.text())
