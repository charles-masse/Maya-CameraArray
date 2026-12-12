
from maya import cmds  # type: ignore


#TODO create a custom attr instead
def get_rig_cameras(mesh: str):
    return [
        cam
        for child in cmds.listRelatives(mesh, children=True) or []
        for cam in cmds.listRelatives(child, children=True, type="camera") or []
        if cam.startswith("CameraArray_")
    ]
