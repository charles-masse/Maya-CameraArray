
import maya.api.OpenMaya as om  # type: ignore
from CameraArray.colmap import generate_colmap_command  # type: ignore
from CameraArray.render import render_command  # type: ignore
from CameraArray.rig import create_array_command  # type: ignore
from CameraArray.ui import show_ui_command  # type: ignore

COMMANDS = [
    generate_colmap_command,
    render_command,
    create_array_command,
    show_ui_command,
]

def maya_useNewAPI():
    pass

def initializePlugin(plugin_obj):

    plugin_fn = om.MFnPlugin(plugin_obj, "Charles Masse", "0.3a", "Any")

    for command in COMMANDS:
        try:
            plugin_fn.registerCommand(
                command.COMMAND_NAME,
                command.creator,
                command.flags
            )
        except om.kFailure as e:
            om.MGlobal.displayError(f"Failed to register command: {e}")

def uninitializePlugin(plugin_obj):
    plugin_fn = om.MFnPlugin(plugin_obj)

    for command in COMMANDS:
        try:
            plugin_fn.deregisterCommand(command.COMMAND_NAME)
        except om.kFailure as e:
            om.MGlobal.displayError(f"Failed to deregister command: {e}")
