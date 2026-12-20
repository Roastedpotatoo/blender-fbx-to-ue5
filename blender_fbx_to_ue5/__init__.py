"""FBX to UE5 - export selected meshes and generate an Unreal import script.

Packaged as a Blender extension; metadata lives in blender_manifest.toml.
"""

from . import ops, props, ui

_MODULES = (props, ops, ui)


def register():
    for module in _MODULES:
        module.register()


def unregister():
    for module in reversed(_MODULES):
        module.unregister()
