# Camera Array Tool for Maya

> [!NOTE]
> This tool is heavily inspired by the [Camera Array Tool for Blender](https://toppinappi.gumroad.com/l/Camarray) by [Olli Huttunen](https://www.youtube.com/@OlliHuttunen78) : please go and support him!

This Maya plug-in creates an array of cameras from any geo.

Use the array to create your own digital photogrammetry studio and generate 3DGS/4DGS datasets.

## Installation

- **On Windows** run `install.bat`.

- **On Mac** copy the folders `plug-ins`, `prefs` and `scripts` inside `~/Library/Preferences/Autodesk/maya/<version>/`.

- **On Linux** copy the folders `plug-ins`, `prefs` and `scripts` inside `~/maya/<version>/prefs`.

> [!IMPORTANT]
> Change `<version>` to the Maya version you are using e.g.: `~/maya/2026/prefs/`.

After all the files have been copied, launch Maya and load the plugin inside `Windows > Plug-in Manager`.

## How to Use

1. Create a mesh or use one that is provided with the plug-in.

## Commands

The plug-in includes a few commands to help you integrate the tool in your existing Gaussian Splatting pipeline :

### CameraArray_show_ui

```CameraArray_show_ui(  )```

CameraArray_show_ui is **NOT undoable**, **NOT queryable**, and **NOT editable**.

The command displays the plugin's GUI.

#### Return value

*None*

### CameraArray_create_array

```CameraArray_create_array( [object], [inversed=boolean] )```

CameraArray_create_array is undoable, **NOT queryable**, and **NOT editable**.

The command deletes all previous CameraArray cameras and creates a camera on each faces of the target object pointing towards that face's normal.

#### Return value

*string[]* A list of the resulting cameras.

#### Flags

| Flag | Short | Type | Description |
|---|---|---|---|
| `-inversed` | `-i` | *boolean* | Uses the inversed normal instead. Default is True. |

### CameraArray_render

```CameraArray_render( [object], [prefix=string] )```

CameraArray_render is **NOT undoable**, **NOT queryable**, and **NOT editable**.

The command renders from all the selected CameraArray object's cameras and saves the results in your project's folder.

#### Return value

*string[]* A list of the resulting images.

#### Flags

| Flag | Short | Type | Description |
|---|---|---|---|
| `-prefix` | `-p` | *string* | The file name prefix that will be used for the rendered images. Naming convention is `<Prefix_><Camera>`. |

### CameraArray_generate_colmap

```CameraArray_generate_colmap( [object], [count=integer], [prefix=string], [pointColor=boolean], [relaxIterations=integer], [seed=string] )```

CameraArray_generate_colmap is **NOT undoable**, **NOT queryable**, and **NOT editable**.

The command creates the COLMAP files for all renderable objects in the scene using the selected CameraArray object and saves the results in your project's folder.

#### Return value

*string[]* A list of the resulting files.

#### Flags

| Flag | Short | Type | Description |
|---|---|---|---|
| `-count` | `-c` | *integer* | Number of 3D points to create. Default is 1000. |
| `-prefix` | `-p` | *string* | The file name prefix that the command will use to find the rendered images inside the project's folder. |
| `-pointColor` | `-pc` | *boolean* | Samples each point's color from the rendered images. Default is True. |
| `-relaxIterations` | `-ri` | *integer* | Number of iterations used to spread points more evenly. Default is 1.<br>Useful for low point counts; increases generation time for larger counts. |
| `-seed` | `-s` | *string* | The seed used for the points creation. |
