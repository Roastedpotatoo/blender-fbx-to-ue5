"""Scene-level settings for the FBX to UE5 add-on."""

import bpy


class FBXUE5_Settings(bpy.types.PropertyGroup):
    export_dir: bpy.props.StringProperty(
        name="Export Folder",
        description="Where the .fbx files and the generated UE script are written",
        subtype="DIR_PATH",
        default="",
    )
    keep_material_slots: bpy.props.BoolProperty(
        name="Keep Material Slots",
        description=(
            "Write the mesh's material slots into the FBX so Unreal rebuilds the "
            "same sections. No material assets or textures are exported either "
            "way - this only preserves which faces belong to which slot. Turning "
            "it off collapses the mesh to a single slot and that split cannot be "
            "recovered in Unreal"
        ),
        default=True,
    )
    generate_ue_script: bpy.props.BoolProperty(
        name="Generate UE Import Script",
        description=(
            "Also write an Unreal Python script that imports the FBX files with "
            "the settings below. Turn this off to export FBX only and import "
            "them by hand in Unreal - the import settings below then have no "
            "effect, since they live in the script rather than in the FBX"
        ),
        default=True,
    )
    ue_content_path: bpy.props.StringProperty(
        name="UE Content Path",
        description="Destination inside the Unreal project, e.g. /Game/Meshes",
        default="/Game/Meshes",
    )
    import_materials: bpy.props.BoolProperty(
        name="Import Materials",
        description="UE import setting. Off for a model-only pipeline",
        default=False,
    )
    import_textures: bpy.props.BoolProperty(
        name="Import Textures",
        description="UE import setting. Off for a model-only pipeline",
        default=False,
    )
    recompute_normals: bpy.props.BoolProperty(
        name="Recompute Normals",
        description=(
            "UE import setting. Off means Unreal keeps the normals baked into the "
            "FBX instead of regenerating them"
        ),
        default=False,
    )
    spawn_actors: bpy.props.BoolProperty(
        name="Place Actors In Level",
        description=(
            "Also spawn a StaticMeshActor per asset so the Unreal level matches the "
            "Blender layout. This modifies the level that is open in Unreal"
        ),
        default=True,
    )


_CLASSES = (FBXUE5_Settings,)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.fbx_ue5 = bpy.props.PointerProperty(type=FBXUE5_Settings)


def unregister():
    del bpy.types.Scene.fbx_ue5
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
