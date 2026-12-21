
import maya.api.OpenMaya as om  # type: ignore
from maya import cmds  # type: ignore

FLIP_MATRIX = om.MMatrix([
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
        self.name = cmds.listRelatives(camera, parent=True)[0]
        #Focal
        self.focal_length = cmds.getAttr(f"{camera}.fl")
        self.horizontal_aperture = cmds.getAttr(f"{camera}.horizontalFilmAperture") * 25.4
        self.vertical_aperture = cmds.getAttr(f"{camera}.verticalFilmAperture") * 25.4
        #Center
        self.horizontal_offset = cmds.getAttr(f"{camera}.horizontalFilmOffset") * 25.4
        self.vertical_offset = cmds.getAttr(f"{camera}.verticalFilmOffset") * 25.4
        #World postion
        sel = om.MSelectionList()
        sel.add(camera)
        dag_path = sel.getDagPath(0)

        self.matrix = om.MTransformationMatrix(dag_path.inclusiveMatrix())
        self.world_position =  om.MPoint(self.matrix.translation(om.MSpace.kWorld))

        self.matrix.setScale([1, 1, 1], om.MSpace.kTransform)
        self.matrix.setShear([0, 0, 0], om.MSpace.kTransform)

        self.matrix = self.matrix.asMatrix()

        self.inverse_matrix = self.matrix.inverse()

        world_to_camera_matrix = (FLIP_MATRIX * self.matrix).inverse()
        world_transform = om.MTransformationMatrix(world_to_camera_matrix)

        self.rotation = world_transform.rotation(asQuaternion=True)
        self.position = om.MPoint(world_transform.translation(om.MSpace.kWorld))

        self.image = None #TODO
    #TODO double check the sign inside Maya
    def cx(self):
        return (self.width() / 2) + convert_to_pixels(self.horizontal_offset, self.horizontal_aperture, self.width())

    def cy(self):
        return (self.height() / 2) + convert_to_pixels(self.vertical_offset, self.vertical_aperture, self.height())

    def fx(self):
        return convert_to_pixels(self.focal_length, self.horizontal_aperture, self.width())
    
    def fy(self):
        #Maya renders square pixels
        return self.fx()
    
    def height(self):
        return self.image.height

    def width(self):
        return self.image.width

    def text(self) -> str:
        #CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]
        return f"{self.id} PINHOLE {self.width()} {self.height()} {self.fx():.6f} {self.fy():.6f} {self.cx():.6f} {self.cy():.6f}"
