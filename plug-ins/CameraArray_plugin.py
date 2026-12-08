
import maya.api.OpenMaya as om  # type: ignore
from CameraArray.colmap import generate_colmap_command  # type: ignore
from CameraArray.rig import create_rig_command, render_command  # type: ignore
from CameraArray.ui import show_ui_command  # type: ignore

COMMANDS = [
    ["show_ui", show_ui_command],
    ["create_rig", create_rig_command],
    ["render", render_command],
    ["generate_colmap", generate_colmap_command],
]

def maya_useNewAPI():
    pass

def initializePlugin(plugin_obj):

    plugin_fn = om.MFnPlugin(plugin_obj, "Charles Masse", "0.1", "Any")

    for command in COMMANDS:
        try:
            plugin_fn.registerCommand(f"CameraArray_{command[0]}", command[1])
        except Exception as e:
            om.MGlobal.displayError(f"Failed to register command: {e}")

def uninitializePlugin(plugin_obj):
    plugin_fn = om.MFnPlugin(plugin_obj)

    for command in COMMANDS:
        try:
            plugin_fn.deregisterCommand(f"CameraArray_{command[0]}")
        except Exception as e:
            om.MGlobal.displayError(f"Failed to deregister command: {e}")
