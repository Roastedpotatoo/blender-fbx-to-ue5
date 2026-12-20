"""The export operator: validate, export, generate the UE script, report."""

import datetime
import os

import bpy

from . import exporter, naming, transform, ue_script

SCRIPT_NAME = "_import_to_ue.py"


class FBXUE5_OT_Export(bpy.types.Operator):
    bl_idname = "fbx_ue5.export"
    bl_label = "Export & Generate UE Script"
    bl_description = (
        "Export each selected mesh to its own FBX and write an Unreal Python "
        "script that imports them with the chosen settings"
    )
    bl_options = {"REGISTER"}

    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def execute(self, context):
        settings = context.scene.fbx_ue5

        meshes = [o for o in context.selected_objects if o.type == "MESH"]
        if not meshes:
            self.report({"ERROR"}, "No mesh objects selected")
            return {"CANCELLED"}

        raw_dir = settings.export_dir.strip()
        if not raw_dir:
            self.report({"ERROR"}, "Export Folder is empty")
            return {"CANCELLED"}
        export_dir = bpy.path.abspath(raw_dir)
        try:
            os.makedirs(export_dir, exist_ok=True)
        except OSError as exc:
            self.report({"ERROR"}, "Cannot create export folder: %s" % exc)
            return {"CANCELLED"}
        if not os.access(export_dir, os.W_OK):
            self.report({"ERROR"}, "Export folder is not writable: %s" % export_dir)
            return {"CANCELLED"}

        content_path = settings.ue_content_path.strip().rstrip("/")
        if settings.generate_ue_script and not content_path.startswith("/Game"):
            self.report({"ERROR"}, "UE Content Path must start with /Game")
            return {"CANCELLED"}

        # Snapshot the selection so the scene is left exactly as we found it.
        previously_selected = list(context.selected_objects)
        previously_active = context.view_layer.objects.active

        resolved = naming.resolve([o.name for o in meshes])
        renamed = [(orig, final) for orig, final, changed in resolved if changed]

        timestamp = datetime.datetime.now()
        batch = timestamp.strftime("%Y%m%d_%H%M%S")

        assets = []
        failures = []

        try:
            for obj, (_orig, stem, _changed) in zip(meshes, resolved):
                fbx_path = os.path.join(export_dir, stem + ".fbx")
                location, rotation, _scale = transform.to_ue(obj.matrix_world)
                try:
                    exporter.export_object(
                        context, obj, fbx_path, stem,
                        keep_material_slots=settings.keep_material_slots,
                    )
                except Exception as exc:
                    failures.append((obj.name, str(exc)))
                    continue
                assets.append(
                    {
                        "fbx": fbx_path.replace("\\", "/"),
                        "name": stem,
                        "loc": list(location),
                        "rot": {
                            "roll": rotation[0],
                            "pitch": rotation[1],
                            "yaw": rotation[2],
                        },
                        # The exporter bakes scale into the mesh, so the actor
                        # must stay at 1 - applying it here too would scale the
                        # object twice.
                        "scale": [1.0, 1.0, 1.0],
                    }
                )
        finally:
            bpy.ops.object.select_all(action="DESELECT")
            for obj in previously_selected:
                try:
                    obj.select_set(True)
                except RuntimeError:
                    pass
            context.view_layer.objects.active = previously_active

        if not assets:
            self.report({"ERROR"}, "Every export failed - nothing written")
            for name, reason in failures:
                self.report({"ERROR"}, "%s: %s" % (name, reason))
            return {"CANCELLED"}

        if not settings.generate_ue_script:
            self.report(
                {"INFO"},
                "Exported %d mesh(es) to %s (FBX only)" % (len(assets), export_dir),
            )
            self._report_warnings(renamed, failures)
            return {"FINISHED"}

        script_text = ue_script.render(
            blend_name=os.path.basename(bpy.data.filepath) or "<unsaved>",
            generated_at=timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            content_path=content_path,
            folder_path="BlenderImport/" + batch,
            spawn_actors=settings.spawn_actors,
            settings={
                "import_materials": settings.import_materials,
                "import_textures": settings.import_textures,
                "recompute_normals": settings.recompute_normals,
            },
            assets=assets,
        )
        script_path = os.path.join(export_dir, SCRIPT_NAME)
        try:
            with open(script_path, "w", encoding="utf-8") as handle:
                handle.write(script_text)
        except OSError as exc:
            self.report({"ERROR"}, "Could not write UE script: %s" % exc)
            return {"CANCELLED"}

        self.report(
            {"INFO"},
            "Exported %d mesh(es), script: %s" % (len(assets), script_path),
        )
        self._report_warnings(renamed, failures)
        return {"FINISHED"}

    def _report_warnings(self, renamed, failures):
        for original, final in renamed:
            self.report({"WARNING"}, "Renamed '%s' ->
