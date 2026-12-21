# FBX to UE5

A Blender add-on that exports each selected mesh as its own FBX file and generates an Unreal Engine Python script that imports the files and places them in the level where they were in your Blender scene.

When moving environment assets from Blender to Unreal Engine 5, objects often arrive with the wrong scale, an off-center pivot, or the wrong position and rotation in the level, and each one has to be fixed by hand. This add-on automates that hand-off.

## Features

- **One FBX per object.** Every selected mesh is exported as a separate file.
- **Scale baked, pivot kept.** Object scale is baked into the vertices of a temporary copy, and the pivot stays at the object origin. Your original objects are never modified.
- **Blender to Unreal transform conversion.** Metres to centimetres, plus the right-handed to left-handed axis change (see [How the conversion works](#how-the-conversion-works)).
- **Generated Unreal import script.** Imports the FBX files (Interchange first, with the legacy FBX importer as a fallback) and can spawn a Static Mesh Actor for each asset at its Blender position.
- **Safe file names.** Object names are sanitized and de-duplicated so exported files never overwrite each other.
- **Material slots preserved.** Which faces belong to which material slot is kept, so Unreal rebuilds the same mesh sections.
- **Sidebar panel** in the 3D Viewport for all settings.

## Requirements

- Blender 4.2 or later (packaged as a Blender extension)
- Unreal Engine 5 with the **Python Editor Script Plugin** enabled (only needed to run the generated import script)

## Tested with

- Blender 4.3.2 and 5.2
- Unreal Engine 5.8

## Installation

1. Download the latest `blender_fbx_to_ue5.zip` from the [Releases](../../releases) page.
2. In Blender, open **Edit → Preferences → Get Extensions**.
3. Open the dropdown at the top right and choose **Install from Disk...**, then select the downloaded zip.
4. Make sure the add-on is enabled.

## Usage

1. In Blender, open the sidebar in the 3D Viewport (`N`) and go to the **FBX to UE5** tab.
2. Set the **Export Folder**.
3. Select the mesh objects you want to export (Object Mode).
4. Click **Export & Generate UE Script**.
5. In Unreal Engine, choose **Tools → Execute Python Script** and pick the generated `_import_to_ue.py` from your export folder.

The script imports the assets into the content path you chose and, if enabled, places them in the currently open level.

## Settings

| Setting | Description |
|---|---|
| Export Folder | Where the `.fbx` files and the generated UE script are written. |
| Keep Material Slots | Keeps the mesh's material slots in the FBX. No material or texture assets are exported either way. Turning it off collapses the mesh to a single slot permanently. |
| Generate UE Import Script | Also writes the Unreal Python script. Turn it off to export FBX only and import manually. |
| UE Content Path | Destination inside the Unreal project. Must start with `/Game`, for example `/Game/Meshes`. |
| Import Materials / Import Textures | Unreal import options applied by the generated script. Off by default (model-only pipeline). |
| Recompute Normals | Off means Unreal keeps the normals stored in the FBX. |
| Place Actors In Level | Spawns a Static Mesh Actor per asset so the level matches your Blender layout. **This modifies the level that is open in Unreal.** |

## How the conversion works

Blender is Z-up, right-handed, in metres. Unreal is Z-up, left-handed, in centimetres. The handedness change is a mirror across the Y axis, which gives:

```text
location  (x, y, z)     ->  (x, -y, z) * 100
rotation  (rx, ry, rz)  ->  roll = rx, pitch = -ry, yaw = -rz
scale     (sx, sy, sz)  ->  baked into the mesh, so the actor scale stays 1
```

Because location and rotation are not baked into the mesh, each asset keeps its pivot at its own origin, and the Unreal actor supplies the position and rotation. The rotation mapping was verified in the Unreal Editor with an asymmetric test object.

## Limitations

- Only mesh objects are exported. Other object types are ignored.
- Textures and materials are not exported. Material slots are preserved, and materials are assigned separately in Unreal.
- File names are sanitized to letters, digits, `_`, `.` and `-`. Other characters, including non-Latin ones, are replaced with `_`, and name collisions get a numeric suffix.
- With **Place Actors In Level** on, the script adds actors to the level that is open in Unreal.

## Project structure

```text
blender_fbx_to_ue5/
├── __init__.py             register / unregister
├── blender_manifest.toml   extension metadata
├── exporter.py             per-object FBX export with baked scale
├── transform.py            Blender -> Unreal transform conversion
├── naming.py               file name sanitizing and de-duplication
├── ops.py                  the export operator
├── props.py                scene settings
├── ui.py                   sidebar panel
└── ue_script.py            Unreal import script generator
```

`transform.py`, `naming.py` and `ue_script.py` do not depend on `bpy`, so they can be tested outside Blender.

## License

GPL-3.0-or-later, the same license family as Blender itself. See [LICENSE](LICENSE).
