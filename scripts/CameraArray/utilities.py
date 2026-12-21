
from maya import cmds  # type: ignore


#TODO create a custom attr instead?
def get_rig_cameras(mesh: str):
    return [
        cam
        for child in cmds.listRelatives(mesh, children=True) or []
        for cam in cmds.listRelatives(child, children=True, type="camera") or []
        if cam.startswith("CameraArray_")
    ]

def get_visible_meshes():
    return [mesh for mesh in cmds.ls(type="mesh", noIntermediate=True) if cmds.getAttr(f"{mesh}.primaryVisibility")]
