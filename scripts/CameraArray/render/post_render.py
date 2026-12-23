
import os
import shutil

from maya import cmds  # type: ignore

from CameraArray.colmap import generate_colmap

FRAME_PADDING = 4
FRAME_TOKEN = "[FRAME]"

def run(cameras: list[str], colmap : dict):

    animated = cmds.getAttr("defaultRenderGlobals.animation")
    start = int(cmds.getAttr("defaultRenderGlobals.startFrame")) if animated else int(cmds.currentTime(query=True))
    end = int(cmds.getAttr("defaultRenderGlobals.endFrame")) if animated else int(cmds.currentTime(query=True))

    for frame in range(start, end + 1):

        padded_frame = str(frame).zfill(FRAME_PADDING) if animated else None

        for cam in cameras:

            filename = cmds.renderSettings(camera=cam, genericFrameImageName=FRAME_TOKEN)[0]
            if animated:
                filename = filename.replace(FRAME_TOKEN, padded_frame or "")

            cam_name = cmds.listRelatives(cam, parent=True)[0]
            prefix = os.path.basename(filename).replace(cam_name, "", 1).split(".", 1)[0].lstrip("_")

            project_images = cmds.workspace(expandName="images")
            rendered_path = os.path.join(project_images, filename)
            destination_path = os.path.join(project_images, prefix + "_" + padded_frame if animated else prefix)
            #Create folder and move images
            os.makedirs(destination_path, exist_ok=True)
            moved_path = shutil.move(rendered_path, os.path.join(destination_path, filename))
            #Rename file
            moved_directory, moved_filename = os.path.split(moved_path)
            name, extension = os.path.splitext(moved_filename)
            trimmed_name = "_".join(name.split("_")[:2])

            os.rename(moved_path, os.path.join(moved_directory, trimmed_name + extension))

        if colmap: #TODO CBB

            cmds.currentTime(frame)

            generate_colmap(
                colmap["cam_rig"],
                colmap["count"],
                colmap["directory"] + "_" + padded_frame if animated else colmap["directory"],
                colmap["pointColor"],
                colmap["relaxIterations"],
                colmap["seed"]
            )
