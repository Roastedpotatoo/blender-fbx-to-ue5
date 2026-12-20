"""N-panel UI in the 3D viewport."""

import bpy


class FBXUE5_PT_Panel(bpy.types.Panel):
    bl_label = "FBX to UE5"
    bl_idname = "FBXUE5_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "FBX to UE5"

    def draw(self, context):
        layout = self.layout
        settings = context.scene.fbx_ue5

        layout.prop(settings, "export_dir")

        # Affects the FBX itself, so it stays active regardless of whether the
        # UE script is generated.
        fbx_box = layout.box()
        fbx_box.label(text="FBX Export")
        fbx_box.prop(settings, "keep_material_slots")

        layout.separator()
        layout.prop(settings, "generate_ue_script")

        # Everything below only takes effect through the generated script - the
        # FBX itself carries none of it. Greying the block out when the script
        # is disabled keeps that honest.
        block = layout.column()
        block.enabled = settings.generate_ue_script

        block.prop(settings, "ue_content_path")
        box = block.box()
        box.label(text="Unreal Import Settings")
        box.prop(settings, "import_materials")
        box.prop(settings, "import_textures")
        box.prop(settings, "recompute_normals")
        block.prop(settings, "spawn_actors")

        if not settings.generate_ue_script:
            info = layout.column(align=True)
            info.label(text="FBX only - import manually in Unreal.", icon="INFO")

        selected = len([o for o in context.selected_objects if o.type == "MESH"])
        layout.separator()
        row = layout.row()
        row.enabled = selected > 0
        label = "Export & Generate UE Script" if settings.generate_ue_script else "Export FBX"
        row.operator("fbx_ue5.export", text=label, icon="EXPORT")
        layout.label(text="%d mesh object(s) selected" % selected)


_CLASSES = (FBXUE5_PT_Panel,)


def register():
    for cls in _CLASSES:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(_CLASSES):
        bpy.utils.unregister_class(cls)
