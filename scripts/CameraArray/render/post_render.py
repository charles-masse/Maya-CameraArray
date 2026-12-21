
import os
import shutil

from maya import cmds  # type: ignore

FRAME_PADDING = 4
FRAME_TOKEN = "[FRAME]"

def run(cameras: list[str], prefix: str):

    animated = cmds.getAttr("defaultRenderGlobals.animation")
    if animated:
        current_frame = int(cmds.currentTime(query=True))
        padded_frame = str(current_frame).zfill(FRAME_PADDING)
        
    for cam in cameras:

        filename = cmds.renderSettings(camera=cam, genericFrameImageName=FRAME_TOKEN)[0]
        if animated:
            filename = filename.replace(FRAME_TOKEN, padded_frame or "")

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
