
import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from ..utilities import get_rig_cameras
from .nodes import (
    create_cross_node,
    create_subtract_node,
    lock_transforms,
    zero_transforms,
)


def create_array(mesh: str, inversed: bool = True) -> list[str]:
    #Delete old cameras #TODO delete old nodes too
    for cam in get_rig_cameras(mesh):
        cmds.delete(cmds.listRelatives(cam, parent=True)[0])

    cameras = []
    #Get the mesh
    selection = om.MSelectionList()
    selection.add(mesh)

    mesh_dag = selection.getDagPath(0)
    mesh_shape = mesh_dag.extendToShape().fullPathName()
    mesh_transform = cmds.listRelatives(mesh_shape, parent=True, fullPath=True)[0]
    #Make it wireframe and non-renderable
    cmds.setAttr(f"{mesh_shape}.overrideEnabled", True)
    cmds.setAttr(f"{mesh_shape}.overrideShading", 0)
    cmds.setAttr(f"{mesh_shape}.overrideColor", 2)
    cmds.setAttr(f"{mesh_shape}.primaryVisibility", 0)
    cmds.setAttr(f"{mesh_shape}.castsShadows", 0)
    #Loop through every face
    mesh_fn = om.MFnMesh(mesh_dag)
    face_iter = om.MItMeshPolygon(mesh_dag)
    
    while not face_iter.isDone():
        face_id = face_iter.index()
        #Create camera parented to the mesh
        cam = cmds.camera(name=f"CameraArray_cam{face_id}")
        cmds.parent(cam[0], mesh_transform, relative=True)
        cam_transform = f"{mesh_transform}|{cam[0]}"
        cameras.append(cam_transform)
        #Smaller
        cmds.xform(cam_transform, scale=(0.1, 0.1, 0.1))
        #Color
        cmds.setAttr(f"{cam_transform}.overrideEnabled", True)
        cmds.setAttr(f"{cam_transform}.overrideColor", 1)
        #Create uvPin
        uvs = [mesh_fn.getPolygonUV(face_id, i) for i in range(mesh_fn.polygonVertexCount(face_id))]

        uv_pin = cmds.createNode("uvPin")
        cmds.connectAttr(f"{mesh_shape}.outMesh", f"{uv_pin}.deformedGeometry", force=True)
        cmds.connectAttr(f"{mesh_shape}.outMesh", f"{uv_pin}.originalGeometry", force=True)
        #Find corners' position
        corner_pos = []
        for i, (cu, cv) in enumerate(uvs):
            cmds.setAttr(f"{uv_pin}.coordinate[{i}].coordinateU", cu)
            cmds.setAttr(f"{uv_pin}.coordinate[{i}].coordinateV", cv)
            dec = cmds.createNode("decomposeMatrix")
            cmds.connectAttr(f"{uv_pin}.outputMatrix[{i}]", f"{dec}.inputMatrix", force=True)
            corner_pos.append(f"{dec}.outputTranslate")
        #Find average center
        center_node = cmds.createNode("plusMinusAverage")
        cmds.setAttr(f"{center_node}.operation", 3)
        for i, pos in enumerate(corner_pos):
            cmds.connectAttr(pos, f"{center_node}.input3D[{i}]", force=True)
        center = f"{center_node}.output3D"
        #Find face direction
        if len(uvs) == 3:
            d1 = create_subtract_node(corner_pos[1], corner_pos[0])
            d2 = create_subtract_node(corner_pos[2], corner_pos[0])
        else:
            d1 = create_subtract_node(corner_pos[2], corner_pos[0])
            d2 = create_subtract_node(corner_pos[3], corner_pos[1])
        #Flip direction
        if inversed:
            z_axis = create_cross_node(d1, d2)
            edge = create_subtract_node(corner_pos[1], corner_pos[0])
        else:
            z_axis = create_cross_node(d2, d1)
            edge = create_subtract_node(corner_pos[0], corner_pos[1])

        y_axis = create_cross_node(z_axis, edge)
        x_axis = create_cross_node(y_axis, z_axis)
        #Build the matrix
        matrix = cmds.createNode("fourByFourMatrix")
        for row, vec in enumerate((x_axis, y_axis, z_axis, center)):
            for col, axis in enumerate("xyz"):
                comp = axis if vec.endswith("output3D") else axis.upper()
                cmds.connectAttr(f"{vec}{comp}", f"{matrix}.in{row}{col}", force=True)
        cmds.setAttr(f"{matrix}.in33", 1)
        cmds.connectAttr(f"{matrix}.output", f"{cam_transform}.offsetParentMatrix", force=True)
        #Zero and lock the camera's transform
        zero_transforms(cam_transform, ["t", "r"])
        lock_transforms(cam_transform)
        #Next face
        face_iter.next()

    return cameras
