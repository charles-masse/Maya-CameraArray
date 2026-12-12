
import os

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from ..utilities import get_rig_cameras  # type: ignore
from .cameras import Camera  # type: ignore
from .images import Image  # type: ignore
from .points import Point3D, create_pointcloud  # type: ignore


class generate_colmap_command(om.MPxCommand):

    COMMAND_NAME = "CameraArray_generate_colmap"
    
    @staticmethod
    def creator():
        return generate_colmap_command()

    @staticmethod
    def flags():

        syntax = om.MSyntax()

        syntax.addArg(om.MSyntax.kString)

        syntax.addFlag("-c", "-count", om.MSyntax.kLong)
        syntax.addFlag("-p", "-prefix", om.MSyntax.kString)
        syntax.addFlag("-pc", "-pointColor", om.MSyntax.kBoolean)
        syntax.addFlag("-ri", "-relaxIterations", om.MSyntax.kLong)
        syntax.addFlag("-s", "-seed", om.MSyntax.kString)
        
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

        count = 1000
        if arg_db.isFlagSet("-c"):
            count = arg_db.flagArgumentInt("-c", 0)

        prefix = ""
        if arg_db.isFlagSet("-p"):
            prefix = arg_db.flagArgumentStr("-p", 0)

        pointColor = True
        if arg_db.isFlagSet("-pc"):
            pointColor = arg_db.flagArgumentBool("-pc", 0)

        relaxIterations = 1
        if arg_db.isFlagSet("-ri"):
            relaxIterations = arg_db.flagArgumentInt("-ri", 0)

        seed = "42"
        if arg_db.isFlagSet("-s"):
            seed = arg_db.flagArgumentStr("-s", 0)

        self.setResult(generate_colmap(object_name, count, prefix, pointColor, relaxIterations, seed))

def generate_colmap(cam_rig: str, count: int, prefix: str, pointColor: bool, relaxIterations: int, seed: str):
    #Get the cameras
    rig_cameras = get_rig_cameras(cam_rig)
    if not rig_cameras:
        cmds.error(f"No camera array found under {cam_rig}.")
    cameras = [Camera(cam, i+1) for i, cam in enumerate(rig_cameras)]
    #Get the images
    project_path = os.path.join(cmds.workspace(query=True, rootDirectory=True), "images", "tmp")
    render_images = os.listdir(project_path)
    if not render_images:
        cmds.error("No images found in the project directory : make sure to render first.")
    images = [Image(camera, prefix, i+1) for i, camera in enumerate(cameras)]
    #Create a point cloud over all renderable meshes in the scene
    renderable_meshes = [mesh for mesh in cmds.ls(type="mesh", noIntermediate=True) if cmds.getAttr(f"{mesh}.primaryVisibility")]   #TODO make it an utility
    if not renderable_meshes:
        cmds.error("No renderable meshes in the scene.")
    point_cloud = create_pointcloud(renderable_meshes, count, relaxIterations, seed)
    if not point_cloud:
        cmds.error("No point cloud generated.")
    points = [Point3D(point, i+1) for i, point in enumerate(point_cloud)]
    #Track points on each image
    for image in images:
        for point in points:
            image.add_point2d(point, pointColor)
    #Exporting COMLAP files
    os.makedirs(os.path.join(project_path, "sparse", "0"), exist_ok=True)

    with open(os.path.join(project_path, "sparse", "0", "cameras.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([camera.text() for camera in cameras]))

    with open(os.path.join(project_path, "sparse", "0", "images.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([image.text() for image in images]))

    with open(os.path.join(project_path, "sparse", "0", "points3D.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([point.text() for point in points]))

    cmds.warning(f"COLMAP files have been created inside {project_path}.")

    return [
        os.path.join(project_path, "sparse", "0", "cameras.txt"),
        os.path.join(project_path, "sparse", "0", "images.txt"),
        os.path.join(project_path, "sparse", "0", "points3D.txt"),
    ]
