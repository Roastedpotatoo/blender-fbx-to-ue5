"""File name sanitising and de-duplication.

Pure functions - no bpy import, so this module is unit-testable outside Blender.
"""

import re

_ILLEGAL = re.compile(r"[^A-Za-z0-9_.-]")
_FALLBACK = "unnamed"


def sanitize(name):
    """Return a name safe to use as a file name stem."""
    cleaned = _ILLEGAL.sub("_", name).strip("._")
    return cleaned or _FALLBACK


def resolve(names):
    """Map object names to unique, safe file name stems.

    Returns a list of (original, final, was_changed) in input order.
    Collisions get a numeric suffix rather than silently overwriting.
    """
    used = set()
    out = []
    for original in names:
        base = sanitize(original)
        final = base
        counter = 0
        while final.lower() in used:
            counter += 1
            final = "{0}_{1:03d}".format(base, counter)
        used.add(final.lower())
        out.append((original, final, final != original))
    return out
