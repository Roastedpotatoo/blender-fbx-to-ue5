"""FBX export of a single object into a UE-ready local space."""

import bpy
import mathutils

# Deliberate choices:
#   mesh_smooth_type='FACE' - Blender defaults to 'OFF', which writes no normal
#       or smoothing information at all. Turning off "Recompute Normals" on the
#       Unreal side only makes sense if the FBX actually carries normals.
#   axis_forward/-up        - these are Blender's own defaults and match what
#       Unreal's FBX importer expects. Changing them to X-forward/Z-up is the
#       usual cause of models arriving rotated by 90 degrees.
#   bake_space_transform    - left off, its behaviour is not fully reliable.
#   use_triangles           - off by choice; Unreal triangulates on import.
FBX_OPTIONS = {
    "use_selection": True,
    "object_types": {"MESH"},
    "use_mesh_modifiers": True,
    "mesh_smooth_type": "FACE",
    "path_mode": "STRIP",
    "embed_textures": False,
    "axis_forward": "-Z",
    "axis_up": "Y",
    "global_scale": 1.0,
    "apply_unit_scale": True,
    "bake_space_transform": False,
    "use_triangles": False,
    "add_leaf_bones": False,
    "use_custom_props": False,
}

_TEMP_SUFFIX = "__fbx_export"


def export_object(context, obj, filepath, name, keep_material_slots=True):
    """Write obj to filepath as a UE-ready FBX.

    The source object is never modified. Instead the evaluated mesh (modifiers
    applied) is copied, the object's scale is baked into that copy's vertices,
    and a throwaway object carrying it is what actually gets exported.

    Baking scale into the vertices - rather than leaving it on the object
    transform - matters because an FBX node scale is interpreted differently
    depending on which importer Unreal uses. Baked geometry is unambiguous.

    Location and rotation are deliberately NOT baked: that is what keeps the
    asset pivot at the object's own origin. Since matrix_world decomposes as
    T * R * S, baking only S here and letting the Unreal actor supply T and R
    reproduces the original transform exactly.

    Material slots are kept by default. They carry no texture or material
    definition into Unreal - "Import Materials" and "Import Textures" control
    that - but they do preserve which faces belong to which section, which is
    not recoverable once dropped.

    Returns the scale that was baked in, so the caller knows not to apply it
    again on the Unreal side.
    """
    scale = obj.matrix_world.decompose()[2]

    depsgraph = context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(
        obj.evaluated_get(depsgraph),
        preserve_all_data_layers=True,
        depsgraph=depsgraph,
    )
    mesh.transform(mathutils.Matrix.Diagonal(scale).to_4x4())
    if scale.x * scale.y * scale.z < 0.0:
        # A negative determinant turns the mesh inside out.
        mesh.flip_normals()
    if not keep_material_slots:
        # Destroys the face-to-slot split permanently, so it is opt-in only.
        mesh.materials.clear()

    temp = bpy.data.objects.new(name + _TEMP_SUFFIX, mesh)
    context.scene.collection.objects.link(temp)
    try:
        context.view_layer.update()
        bpy.ops.object.select_all(action="DESELECT")
        temp.select_set(True)
        context.view_layer.objects.active = temp
        bpy.ops.export_scene.fbx(filepath=filepath, **FBX_OPTIONS)
    finally:
        bpy.data.objects.remove(temp, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        context.view_layer.update()

    return tuple(scale)
