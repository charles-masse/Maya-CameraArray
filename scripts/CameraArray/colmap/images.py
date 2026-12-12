
import ctypes
import os

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from .cameras import Camera
from .points import Point3D  # type: ignore


def point_3d_to_2d(point: Point3D, camera: Camera) -> tuple[int, int] | None:

    point_camera_space = point.position * camera.inverse_matrix
    #Behind the camera
    if point_camera_space.z >= 0:
        return None

    u = camera.fx * (point_camera_space.x / -point_camera_space.z) + camera.cx
    v = camera.cy - camera.fy * (point_camera_space.y / -point_camera_space.z)

    if not (0 <= u < camera.width and 0 <= v < camera.height):
        return None

    return (u, v)

class Image:

    def __init__(self, camera: Camera, prefix: str, id: int):

        self.id = id

        self.camera = camera
        self.rotation = self.camera.rotation
        self.position = self.camera.position

        camera_transform = cmds.listRelatives(self.camera.name, parent=True)[0]

        project_path = os.path.join(cmds.workspace(query=True, rootDirectory=True), "images", "tmp")
        self.name = prefix + "_" + camera_transform + ".png" if prefix else camera_transform + ".png"

        self._image = om.MImage()
        self._image.readFromFile(os.path.join(project_path, self.name))

        buffer_size = self.camera.width * self.camera.height * 4
        self.pixel_data = (ctypes.c_ubyte * buffer_size).from_address(self._image.pixels())

        self.points2d: list[float | int] = []

    def add_point2d(self, point: Point3D, pointColor: bool):

        point_2d = point_3d_to_2d(point, self.camera)
        if point_2d and not point.raycast(self.camera):

            point.add_track(self.id, (len(self.points2d) // 3))
            self.points2d.extend([*point_2d, point.id])

            if point.color == None and pointColor:

                index = ((self.camera.height - 1 - int(point_2d[1])) * self.camera.width + int(point_2d[0])) * 4
                r, g, b, _ = self.pixel_data[index:index + 4]

                point.color = (r, g, b)

    def text(self) -> str:
        #IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME
        #POINTS2D[] as (X, Y, POINT3D_ID)
        return f"{self.id} {self.rotation.w:.6f} {self.rotation.x:.6f} {self.rotation.y:.6f} {self.rotation.z:.6f} {self.position.x:.6f} {self.position.y:.6f} {self.position.z:.6f} {self.camera.id} {self.name}\n{' '.join([str(p) for p in self.points2d])}"
