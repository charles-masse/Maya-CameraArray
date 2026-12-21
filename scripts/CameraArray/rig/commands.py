
import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from .array import create_array


class create_array_command(om.MPxCommand):

    COMMAND_NAME = "CameraArray_create_array"

    def __init__(self):
        super().__init__()

        self._cameras = []
    
    @staticmethod
    def creator():
        return create_array_command()

    @staticmethod
    def flags():

        syntax = om.MSyntax()

        syntax.addArg(om.MSyntax.kString)

        syntax.addFlag("-i", "-inversed", om.MSyntax.kBoolean)

        return syntax

    def doIt(self, args):
        """Deletes all previous CameraArray cameras and creates a camera on each faces of
           the target object pointing towards that face's normal.
    
        Returns:
            None
        """
        #Object
        if len(args) > 0:
            object_name = args.asString(0)
        else:
            selection = cmds.ls(selection=True)
            if len(selection):
                object_name = selection[0]
            else:
                cmds.error("Please select a valid object.")

        arg_db = om.MArgDatabase(self.syntax(), args)
        #Inversed
        inversed = True
        if arg_db.isFlagSet("-i"):
            inversed = arg_db.flagArgumentBool("-i", 0)

        self._cameras = create_array(object_name, inversed)

        self.setResult(self._cameras)

    def undoIt(self):
        #TODO make it into a function--delete old nodes too
        if self._cameras:
            for cam in self._cameras:
                if cmds.objExists(cam):
                    cmds.delete(cam)
            
            self._cameras = []
