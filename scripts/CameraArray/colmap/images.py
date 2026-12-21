
import ctypes
import os

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

from .points import Point3D


class Image:

    def __init__(self, image_name: str, dir: str, id: int):

        self.name = image_name
        self.id = id

        self._image = om.MImage()
        self._image.readFromFile(os.path.join(cmds.workspace(expandName="images"), dir, self.name))
        self.width, self.height = self._image.getSize()

        buffer_size = self.width * self.height * 4
        self.pixel_data = (ctypes.c_ubyte * buffer_size).from_address(self._image.pixels())

        self.points2d: list[float | int] = []

        self.camera = None #TODO

    def add_point2d(self, point: Point3D, pointColor: bool):

        if self.camera:
            point_2d = self.point3d_to_uv(point)
            if point_2d and not point.raycast(self.camera):

                point.add_track(self.id, (len(self.points2d) // 3))
                self.points2d.extend([*point_2d, point.id])

                if point.color == None and pointColor:

                    index = ((self.height - 1 - int(point_2d[1])) * self.width + int(point_2d[0])) * 4
                    r, g, b, _ = self.pixel_data[index:index + 4]

                    point.color = (r, g, b)

    def point3d_to_uv(self, point: Point3D) -> tuple[int, int] | None:

        point_camera_space = point.position * self.camera.inverse_matrix
        #If behind the camera
        if point_camera_space.z >= 0:
            return None

        u = self.camera.fx() * (point_camera_space.x / -point_camera_space.z) + self.camera.cx()
        v = self.camera.cy() - self.camera.fy() * (point_camera_space.y / -point_camera_space.z)

        if not (0 <= u < self.width and 0 <= v < self.height):
            return None

        return (u, v)

    def text(self) -> str:
        #IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME
        #POINTS2D[] as (X, Y, POINT3D_ID)
        rotation = self.camera.rotation
        position = self.camera.position

        return f"{self.id} {rotation.w:.6f} {rotation.x:.6f} {rotation.y:.6f} {rotation.z:.6f} {position.x:.6f} {position.y:.6f} {position.z:.6f} {self.camera.id} {self.name}\n{' '.join([str(p) for p in self.points2d])}"
