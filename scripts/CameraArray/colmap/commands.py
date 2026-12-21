
import os

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from ..utilities import get_rig_cameras, get_visible_meshes
from .cameras import Camera
from .images import Image
from .points import Point3D, create_pointcloud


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
        syntax.addFlag("-d", "-directory", om.MSyntax.kString)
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

        directory = ""
        if arg_db.isFlagSet("-d"):
            directory = arg_db.flagArgumentStr("-d", 0)

        pointColor = True
        if arg_db.isFlagSet("-pc"):
            pointColor = arg_db.flagArgumentBool("-pc", 0)

        relaxIterations = 0
        if arg_db.isFlagSet("-ri"):
            relaxIterations = arg_db.flagArgumentInt("-ri", 0)

        seed = "42"
        if arg_db.isFlagSet("-s"):
            seed = arg_db.flagArgumentStr("-s", 0)

        self.setResult(generate_colmap(object_name, count, directory, pointColor, relaxIterations, seed))

def generate_colmap(cam_rig: str, count: int, directory: str, pointColor: bool, relaxIterations: int, seed: str):
    #Get the images
    images_path = os.path.join(cmds.workspace(expandName="images"), directory)
    if not os.path.isdir(images_path):
        cmds.error(f"{images_path} not found : make sure to render first.")
    rendered_images = [f for f in os.listdir(images_path) if os.path.isfile(os.path.join(images_path, f))]
    image_objects = [Image(image, directory, i+1) for i, image in enumerate(rendered_images)]
    #Get the cameras
    rig_cameras = get_rig_cameras(cam_rig)
    if not rig_cameras:
        cmds.error(f"No cameras found under {cam_rig}.")
    camera_objects = [Camera(cam, i+1) for i, cam in enumerate(rig_cameras)]
    #Link images to their cameras #TODO
    for image in image_objects:
        for camera in camera_objects:
            if camera.name == image.name.split(".")[0]:
                
                image.camera = camera
                camera.image = image

                break
    #Create a point cloud over all renderable meshes in the scene
    visible_meshes = get_visible_meshes()
    if not visible_meshes:
        cmds.error("No renderable meshes in the scene.")
    point_cloud = create_pointcloud(visible_meshes, count, relaxIterations, seed)
    if not point_cloud:
        cmds.error("No point cloud generated.")
    point_objects = [Point3D(point, i+1) for i, point in enumerate(point_cloud)]
    #Track points on each image
    for image in image_objects:
        for point in point_objects:
            image.add_point2d(point, pointColor)
    #Exporting COMLAP files
    os.makedirs(os.path.join(images_path, "sparse", "0"), exist_ok=True)

    with open(os.path.join(images_path, "sparse", "0", "cameras.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([camera.text() for camera in camera_objects]))

    with open(os.path.join(images_path, "sparse", "0", "images.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([image.text() for image in image_objects]))

    with open(os.path.join(images_path, "sparse", "0", "points3D.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([point.text() for point in point_objects]))

    cmds.warning(f"COLMAP files have been created inside {images_path}.")

    return [
        os.path.join(images_path, "sparse", "0", "cameras.txt"),
        os.path.join(images_path, "sparse", "0", "images.txt"),
        os.path.join(images_path, "sparse", "0", "points3D.txt"),
    ]
