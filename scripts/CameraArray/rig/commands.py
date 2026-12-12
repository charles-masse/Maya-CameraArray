
import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from ..utilities import get_rig_cameras  # type: ignore
from .array import create_array  # type: ignore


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

        if self._cameras:
            for cam in self._cameras:
                if cmds.objExists(cam):
                    cmds.delete(cam)
            
            self._cameras = []

class render_command(om.MPxCommand):

    COMMAND_NAME = "CameraArray_render"
    
    @classmethod
    def creator(cls):
        return render_command()

    @staticmethod
    def flags():

        syntax = om.MSyntax()

        syntax.addArg(om.MSyntax.kString)

        syntax.addFlag("-p", "-prefix", om.MSyntax.kString)
        
        return syntax

    def doIt(self, args):
        #Object
        if len(args) > 0:
            object_name = args.asString(0)
        else:
            selection = cmds.ls(selection=True)
            if len(selection):
                object_name = selection[0]
            else:
                cmds.error("Please select a camera array.")

        arg_db = om.MArgDatabase(self.syntax(), args)

        prefix = ""
        if arg_db.isFlagSet("-p"):
            prefix = arg_db.flagArgumentStr("-p", 0)

        render(object_name, prefix)

def render(mesh: str, prefix: str):
    #Find array cameras
    render_cameras = get_rig_cameras(mesh)
    if render_cameras:

        old_prefix = cmds.getAttr("defaultRenderGlobals.imageFilePrefix")

        cmds.setAttr("defaultRenderGlobals.imageFilePrefix", prefix + "_<Camera>" if prefix else "<Camera>", type="string")

        original_frame = cmds.currentTime(query=True)

        cmds.warning(f"Starting Render for {mesh}...")

        # for frame in range(start_frame, end_frame + 1):
        for frame in range(int(original_frame), int(original_frame) + 1):

            cmds.warning(f"Rendering frame {frame}...")

            for cam in render_cameras:
                cmds.render(cam)
        #Return to the user's original frame
        cmds.currentTime(int(original_frame))

        cmds.warning("Render done.")

        cmds.setAttr("defaultRenderGlobals.imageFilePrefix", old_prefix or "", type="string")

    else:
        cmds.error("Cannot find cameras. Make sure you created the array first.")
