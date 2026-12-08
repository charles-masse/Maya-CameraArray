
import os
import shutil


def get_maya_paths():

    paths = []
    #Custom MAYA_APP_DIR environment variable
    env_dir = os.environ.get('MAYA_APP_DIR')
    if env_dir:
        paths.append(os.path.abspath(env_dir))
    #Default path
    user_profile = os.environ.get('USERPROFILE') or os.path.expanduser('~')
    paths.append(os.path.abspath(os.path.join(user_profile, 'Documents', 'maya')))

    return paths

def install(target_directory):
    source_directory = os.path.dirname(os.path.abspath(__file__))

    for directory in ["plug-ins", "prefs", "scripts"]:
        source = os.path.join(source_directory, directory)
        destination = os.path.join(target_directory, directory)
        shutil.copytree(source, destination, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))

def main():
    #Get each Maya versions's preference directory
    for path in get_maya_paths():
        for version in (dir for dir in os.listdir(path) if dir.isdigit() and len(dir) == 4):
            install(os.path.join(path, version))
            print(f"Installed plugin for Maya {version}")

    print("You can now open Maya and load the plugin in `Windows > Plug-in Manager`")

if __name__ == '__main__':
    main()
