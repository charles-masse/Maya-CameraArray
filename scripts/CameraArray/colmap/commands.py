
import os

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from ..utilities import get_rig_cameras  # type: ignore
from .cameras import Camera  # type: ignore
from .images import Image  # type: ignore
from .points import Point3D, create_pointcloud  # type: ignore


class generate_colmap_command(om.MPxCommand):
    COMMAND_NAME = "CameraArray_generate_colmap"
    
    @classmethod
    def creator(cls):
        return generate_colmap_command()

    def doIt(self, args):
        generate_colmap(args.asString(0), args.asInt(1)) #TODO parse args

def generate_colmap(cam_rig: str, count: int):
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
    images = [Image(camera, i+1) for i, camera in enumerate(cameras)]
    #Create a point cloud over all renderable meshes in the scene
    renderable_meshes = [mesh for mesh in cmds.ls(type="mesh", noIntermediate=True) if cmds.getAttr(f"{mesh}.primaryVisibility")]
    point_cloud = create_pointcloud(renderable_meshes, count)
    if not point_cloud:
        cmds.error("No point cloud generated.")
    points = [Point3D(point, i+1) for i, point in enumerate(point_cloud)]
    #Track points on each image
    for image in images:
        for point in points:
            image.add_point2d(point)
    #Exporting COMLAP files
    os.makedirs(os.path.join(project_path, "sparse", "0"), exist_ok=True)

    with open(os.path.join(project_path, "sparse", "0", "cameras.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([camera.text() for camera in cameras]))

    with open(os.path.join(project_path, "sparse", "0", "images.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([image.text() for image in images]))

    with open(os.path.join(project_path, "sparse", "0", "points3D.txt"), "w", encoding="utf-8") as file:
        file.write("\n".join([point.text() for point in points]))
