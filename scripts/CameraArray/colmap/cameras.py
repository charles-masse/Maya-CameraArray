
import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

FLIP = om.MMatrix([
    1,  0,  0, 0,
    0, -1,  0, 0,
    0,  0, -1, 0,
    0,  0,  0, 1,
])

def convert_to_pixels(value, aperture, lenght):
    return (value / aperture) * lenght

class Camera:

    def __init__(self, camera: str, id: int):

        self.id = id
        self.name = camera

        self.width = cmds.getAttr(camera, "defaultResolution.width")
        self.height = cmds.getAttr(camera, "defaultResolution.height")
        #Focal
        focal_length = cmds.getAttr(f"{camera}.fl")
        horizontal_aperture = cmds.getAttr(f"{camera}.horizontalFilmAperture") * 25.4
        vertical_aperture = cmds.getAttr(f"{camera}.verticalFilmAperture") * 25.4
        
        self.fx = convert_to_pixels(focal_length, horizontal_aperture, self.width)
        self.fy = convert_to_pixels(focal_length, vertical_aperture, self.height)
        #Center
        horizontal_offset = cmds.getAttr(f"{camera}.horizontalFilmOffset") * 25.4
        vertical_offset = cmds.getAttr(f"{camera}.verticalFilmOffset") * 25.4
        #TODO double check the sign inside Maya
        self.cx = (self.width / 2) + convert_to_pixels(horizontal_offset, horizontal_aperture, self.width)
        self.cy = (self.height / 2) + convert_to_pixels(vertical_offset, vertical_aperture, self.height)
        #World postion
        sel = om.MSelectionList()
        sel.add(camera)
        dag_path = sel.getDagPath(0)

        self.matrix = om.MTransformationMatrix(dag_path.inclusiveMatrix())

        self.test =  om.MPoint(self.matrix.translation(om.MSpace.kWorld)) #TODO

        self.matrix.setScale([1, 1, 1], om.MSpace.kTransform)
        self.matrix.setShear([0, 0, 0], om.MSpace.kTransform)

        self.matrix = self.matrix.asMatrix()

        self.inverse_matrix = self.matrix.inverse()

        world_to_camera_matrix = (FLIP * self.matrix).inverse()
        world_transform = om.MTransformationMatrix(world_to_camera_matrix)

        self.rotation = world_transform.rotation(asQuaternion=True)
        self.position = om.MPoint(world_transform.translation(om.MSpace.kWorld))

    def text(self) -> str:
        #CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]
        return f"{self.id} PINHOLE {self.width} {self.height} {self.fx:.6f} {self.fx:.6f} {self.cx:.6f} {self.cy:.6f}"
