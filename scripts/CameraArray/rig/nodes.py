
from maya import cmds  # type: ignore


def create_subtract_node(a: str, b: str) -> str:

    node = cmds.createNode("plusMinusAverage")
    cmds.setAttr(f"{node}.operation", 2)
    cmds.connectAttr(a, f"{node}.input3D[0]", force=True)
    cmds.connectAttr(b, f"{node}.input3D[1]", force=True)

    return f"{node}.output3D"

def create_cross_node(a: str, b: str) -> str:

    node = cmds.createNode("vectorProduct")
    cmds.setAttr(f"{node}.operation", 2)
    cmds.setAttr(f"{node}.normalizeOutput", True)
    cmds.connectAttr(a, f"{node}.input1", force=True)
    cmds.connectAttr(b, f"{node}.input2", force=True)

    return f"{node}.output"

def zero_transforms(object: str, transforms: list[str] | None = None, axes: list[str] | None = None):

    if transforms is None:
        transforms = ["t", "r", "s"]

    if axes is None:
        axes = ["x", "y", "z"]

    for attr in transforms:
        for axis in axes:
            cmds.setAttr(f"{object}.{attr}{axis}", 0)

def lock_transforms(object, transforms=None, axes=None):

    if transforms is None:
        transforms = ["translate", "rotate", "scale"]

    if axes is None:
        axes = ["x", "y", "z"]

    for attr in transforms:
        for axis in axes:
            cmds.setAttr(f"{object}.{attr}{axis.upper()}", lock=True)
