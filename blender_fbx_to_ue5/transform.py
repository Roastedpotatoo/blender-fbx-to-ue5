"""Blender world transform -> Unreal Engine transform.

Only depends on mathutils, not bpy, so it can be exercised outside Blender.

CONVENTIONS
-----------
Blender : Z-up, right-handed, scene unit = metre.
Unreal  : Z-up, left-handed, X-forward, unit = centimetre.

The handedness difference is a mirror across the Y axis. Applying that mirror
as a similarity transform gives:

    location  (x, y, z)      ->  (x, -y, z) * 100
    rotation  (rx, ry, rz)   ->  roll = rx, pitch = -ry, yaw = -rz
    scale     (sx, sy, sz)   ->  unchanged (a ratio, so no unit conversion)

VERIFIED: the rotation mapping above was checked in the Unreal Editor
using an asymmetric test object at a deliberately awkward transform.
"""

import math

UNIT_SCALE = 100.0  # metres -> centimetres


def to_ue(matrix_world):
    """Decompose a Blender world matrix into UE location / rotation / scale.

    Returns ((x, y, z) cm, (roll, pitch, yaw) degrees, (x, y, z) scale).

    Note that the add-on bakes scale into the exported mesh, so the scale
    component is informational only - callers building an Unreal actor should
    use 1 to avoid scaling the object twice.

    Going through decompose() rather than reading obj.rotation_euler means
    the result is correct regardless of the object's rotation_mode and
    accounts for parent hierarchies.
    """
    loc, quat, scale = matrix_world.decompose()
    eul = quat.to_euler("XYZ")

    ue_location = (
        loc.x * UNIT_SCALE,
        -loc.y * UNIT_SCALE,
        loc.z * UNIT_SCALE,
    )
    ue_rotation = (
        math.degrees(eul.x),
        -math.degrees(eul.y),
        -math.degrees(eul.z),
    )
    ue_scale = (scale.x, scale.y, scale.z)

    return ue_location, ue_rotation, ue_scale
