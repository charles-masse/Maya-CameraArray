
import random

import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

# #DEBUG
# from maya import cmds  # type: ignore

class Point3D:

    def __init__(self, point: om.MPoint, id: int, error: float = 0.0):

        self.id = id

        self.position = point
        self.color: tuple[int, int, int] | None = None
        self.error = error
        self.track: list[int] = []

    def add_track(self, image_id: int, point2D_idx: int):
        self.track.extend([image_id, point2D_idx])

    def text(self) -> str:
        #POINT3D_ID, X, Y, Z, R, G, B, ERROR, TRACK[] as (IMAGE_ID, POINT2D_IDX)
        color = self.color or [0, 0, 0]

        return f"{self.id} {self.position.x:.6f} {self.position.y:.6f} {self.position.z:.6f} {color[0]} {color[1]} {color[2]} {self.error:.6f} {' '.join([str(t) for t in self.track])}"

    def raycast(self, camera, start_offset=0.01):

        renderable_meshes = [mesh for mesh in cmds.ls(type="mesh", noIntermediate=True) if cmds.getAttr(f"{mesh}.primaryVisibility")]  #TODO make it an utility
        for mesh in renderable_meshes:

            selection = om.MSelectionList()
            selection.add(mesh)
            
            dag = selection.getDagPath(0)
            dag.extendToShape()

            fn_mesh = om.MFnMesh(dag)

            direction = camera.test - self.position

            hit = fn_mesh.closestIntersection(
                om.MFloatPoint(self.position + direction.normal() * start_offset),
                om.MFloatVector(direction.normal()), 
                om.MSpace.kWorld,
                direction.length(),
                False,
            )

            if hit is not None:
                return True

        return False

def get_random_bary_pos(a, b, c):

    u = random.random()
    v = random.random()

    if u + v > 1:
        u = 1 - u
        v = 1 - v

    ab = b - a
    ac = c - a

    return a + (ab * u) + (ac * v)

def create_pointcloud(meshes: list[str], count: int, relaxIterations: int, seed: str) -> list[om.MPoint]:

    random.seed(seed)

    triangles : list[tuple[om.MPoint, om.MPoint, om.MPoint, float]] = []

    for mesh in meshes:

        selection = om.MSelectionList()
        selection.add(mesh)

        dag = selection.getDagPath(0)
        dag.extendToShape()
        #Build triangles
        mesh_fn = om.MFnMesh(dag)
        points = mesh_fn.getPoints(om.MSpace.kWorld)
        _triangle_counts, triangle_vertices = mesh_fn.getTriangles()

        for i in range(0, len(triangle_vertices), 3):

            a, b, c = triangle_vertices[i:i+3]

            p0 = points[a]
            p1 = points[b]
            p2 = points[c]

            area = (p1 - p0 ^ p2 - p0).length() * 0.5

            triangles.append((p0, p1, p2, area))
    #Area-weighted random surface points
    surface_points: list[om.MPoint] = []

    for _ in range(count):
        #Find best spacing
        best_point = om.MPoint()
        max_dist = 0
        
        for _ in range(relaxIterations):

            random_triangle = random.choices(triangles, weights=[t[3] for t in triangles], k=1)[0]
            random_point = get_random_bary_pos(*random_triangle[:3])

            if max_dist > 0:
                min_dist = min([random_point.distanceTo(point) for point in surface_points])

                if min_dist > max_dist:
                    max_dist = min_dist
                    best_point = random_point

            else:
                best_point = random_point

        surface_points.append(best_point)
        # #DEBUG
        # loc = cmds.spaceLocator()
        # cmds.xform(loc, t=(best_point.x, best_point.y, best_point.z))

    return surface_points
