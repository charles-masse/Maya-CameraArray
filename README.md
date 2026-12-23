# Camera Array Tool for Maya

> [!NOTE]
> This tool is heavily inspired by the [Camera Array Tool for Blender](https://toppinappi.gumroad.com/l/Camarray) by [Olli Huttunen](https://www.youtube.com/@OlliHuttunen78) : please go and support him!

![Cover](/../gh-images/cover.gif)

This Maya plugin generates a camera array from any mesh, allowing you to build your own digital photogrammetry studio.

Render and generate a COLMAP dataset for all your 3DGS/4DGS training purposes!

## Installation

- **On Windows** run `install.bat`.

- **On Mac** copy the folders `plug-ins`, `prefs` and `scripts` inside `~/Library/Preferences/Autodesk/maya/<version>/`.

- **On Linux** copy the folders `plug-ins`, `prefs` and `scripts` inside `~/maya/<version>/prefs`.

> [!IMPORTANT]
> Change `<version>` to the Maya version you are using e.g.: `~/maya/2026/prefs/`.

After all the files have been copied, launch Maya and load the plugin inside `Windows > Plug-in Manager`.

## How to Use

![GUI](/../gh-images/gui.png)

### Create the Camera Array

1. **Create a mesh** or use one of the meshes provided with the plugin.
2. **Position and scale the mesh** until it covers everything you want to capture.
3. By default, the cameras will be created facing the **inverse normal** of each face. Uncheck `Inversed` if you want them facing the normal direction.
4. Go in the `CameraArray` shelf and click the `UI` button.
5. **Select the mesh and click `Create/Update Array`** inside the UI.
6. **Adjust the mesh as needed.** You can move, rotate, and scale it even after generating the array. If you need to add or remove faces, make your changes and click `Create/Update Array` again.

> [!NOTE]
> The preset meshes are available in the CameraArray shelf:
>
> - Min26 – Captures the 26 minimum camera angles, covering the top, middle, and bottom of your object.
> - Min17 – Captures the 17 minimum camera angles, covering the top and middle of your object.

### Render from every camera

1. **Set up your project location** `File > Set Project...`.
2. **Configure Maya's Render Settings** using the renderer of your choice; the plugin will automatically handle the output filename and framerange.
3. **Enter a name in the `Prefix` field**: this will be used to identify the rendered images.
4. **If you want to render an animated dataset, check `Animated`** and specify a `Start Frame` and `End Frame`.
5. If you would like the dataset to be generated as soon as your render is done with the current COLMAP settings, check `Export COLMAP after render`.
6. **Select your camera array and click `Render`** inside the UI.

> [!CAUTION]
> The plugin uses Maya's Batch Render functionality: please note that some renderers require a special license to use Batch Rendering.

### Generate the dataset

0. Make sure your project is correctly setup where your images have been saved `File > Set Project...`.
1. **In the `Prefix` field, enter the name of the images** you want to generate a COLMAP for. For 4DGS, specify the name before the frame number i.e. `<Prefix>_0001`.
2. **If you rendered a frame range, check `Animated`** and make sure the `Start Frame` and `End Frame` are correct.
3. **Define how many points you want to generate on the surface of the captured objects using the `Point Cound` field.** If you're generating a relatively small number of points, you can increase the `Relax Iterations` value to achieve a more uniform distribution.
4. Make sure that all your cameras and frames have finished rendering and **Click `Export COLMAP`** to export your dataset.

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
| --- | --- | --- | --- |
| `inversed` | `i` | *boolean* | Uses the inversed normal instead. Default is True. |

### CameraArray_render

```CameraArray_render( [object], [prefix=string] )```

CameraArray_render is **NOT undoable**, **NOT queryable**, and **NOT editable**.

The command renders from all the selected CameraArray's cameras using the current render settings and saves the results in your project's folder.

#### Return value

*None*

#### Flags

| Flag | Short | Type | Description |
| --- | --- | --- | --- |
| `prefix` | `p` | *string* | The file name prefix that will be used for the rendered images. |

### CameraArray_generate_colmap

```CameraArray_generate_colmap( [object], [count=integer], [directory=string], [pointColor=boolean], [relaxIterations=integer], [seed=string] )```

CameraArray_generate_colmap is **NOT undoable**, **NOT queryable**, and **NOT editable**.

The command creates the COLMAP files for all renderable objects in the scene using the selected CameraArray object and saves the results in your project's folder.

#### Return value

*string[]* A list of the resulting files.

#### Flags

| Flag | Short | Type | Description |
| --- | --- | --- | --- |
| `count` | `c` | *integer* | Number of 3D points to create. Default is 1000. |
| `directory` | `d` | *string* | The directory name for the rendered images inside the project's folder. For 4DGS, specify the name before the frame number i.e. `<DIRECTORY>_0001` |
| `pointColor` | `pc` | *boolean* | Samples each point's color from the rendered images. Default is True. |
| `relaxIterations` | `ri` | *integer* | Number of iterations used to spread points more evenly. Default is 0. Useful for low point counts; increases generation time for larger counts. |
| `seed` | `s` | *string* | The seed used for the points creation. |
