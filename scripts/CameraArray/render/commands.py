
import re

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from CameraArray.utilities import get_rig_cameras


class render_command(om.MPxCommand):

    COMMAND_NAME = "CameraArray_render"

    @staticmethod
    def creator():
        return render_command()

    @staticmethod
    def flags():

        syntax = om.MSyntax()

        syntax.addArg(om.MSyntax.kString)

        syntax.addFlag("-i", "-inversed", om.MSyntax.kBoolean)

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

        self.setResult(render(object_name, prefix))

def render(mesh: str, prefix: str, start: int | None = None, end: int | None = None, colmap=None):
    
    if (start is None) != (end is None):
        raise ValueError("Please specify a Start and End Frame.")

    if not colmap:
        colmap = {}
    #Find array cameras
    render_cameras = get_rig_cameras(mesh)
    if not render_cameras:
        cmds.error("Cannot find cameras. Make sure you created the array first.")

    if start is not None and end is not None:
        cmds.setAttr("defaultRenderGlobals.animation", True)
        cmds.setAttr("defaultRenderGlobals.startFrame", start)
        cmds.setAttr("defaultRenderGlobals.endFrame", end)

        cmds.setAttr("defaultRenderGlobals.periodInExt", 1)
        cmds.setAttr('defaultRenderGlobals.putFrameBeforeExt', 1)
        cmds.setAttr('defaultRenderGlobals.extensionPadding', 4)

    else:
        cmds.setAttr("defaultRenderGlobals.animation", False)

    cmds.setAttr("defaultRenderGlobals.imageFilePrefix", f"<Camera>_{prefix}", type="string")
    cmds.setAttr("defaultRenderGlobals.outFormatControl", 0)
    #Make array camera renderable
    for camera in cmds.ls(type="camera"):
        cmds.setAttr(f"{camera}.renderable", camera in render_cameras)
    #Setup post render script
    post_script = cmds.getAttr("defaultRenderGlobals.postMel") or ""
    render_script = (
        f'//CameraArray start\n'
        f'python("from CameraArray.render import post_render; post_render.run({render_cameras!s}, {colmap})");\n'
        f'//CameraArray end\n'
    )
    #Replace old script with an updated one
    post_script, matches = re.subn(
        r"//CameraArray start\r?\n.*?//CameraArray end(?:\r?\n|$)",
        lambda _: render_script,
        post_script,
        count=1,
        flags=re.DOTALL,
    )
    #New scene
    if not matches:
        #Add line break after user's script
        if post_script and not post_script.endswith("\n"):
            post_script += "\n"
        #Add script
        post_script += render_script

    cmds.setAttr("defaultRenderGlobals.postMel", post_script, type="string")
    #Save and batch
    cmds.file(save=True)
    cmds.BatchRender()
