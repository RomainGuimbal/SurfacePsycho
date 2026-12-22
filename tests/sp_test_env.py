"""Blender-as-a-module bootstrap shared by the tests.

Import this before bpy, and before anything that imports bpy: it points Blender's
user folders at a scratch directory, so a run never reads or writes the real
Blender configuration, then imports Blender and registers SurfacePsycho from
src/ so the tests exercise the working tree and not an installed extension.

    import sp_test_env  # noqa: F401  sets BLENDER_USER_* and registers the addon
    from sp_test_env import bpy
"""

import os
import sys
import tempfile

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(TESTS_DIR)
SRC_DIR = os.path.join(PROJECT_DIR, "src")

# Blender resolves those when it initializes, so they must be set before the
# bpy import below, which is why it sits mid-file.
_SCRATCH_USER_DIR = os.path.join(tempfile.gettempdir(), "surfacepsycho-test-user")
for _folder in ("CONFIG", "SCRIPTS", "EXTENSIONS", "DATAFILES"):
    os.environ["BLENDER_USER_" + _folder] = os.path.join(_SCRATCH_USER_DIR, _folder)

os.environ["SP_RESOURCE_DIR"] = os.path.join(_SCRATCH_USER_DIR, "assets")

import bpy  # noqa: E402

bpy.context.preferences.use_preferences_save = False

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

import surfacepsycho  # noqa: E402

surfacepsycho.register()


def clear_scene():
    """Remove every object, then the collections that held them."""
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for collection in list(bpy.data.collections):
        bpy.data.collections.remove(collection)


def reset_last_used_options(operator_idname):
    """Forget the options a previous call left behind.

    Blender replays the last used options when an operator is called without
    arguments. Without this, a test asserting the defaults would depend on the
    test that ran before it.
    """
    last_used = bpy.context.window_manager.operator_properties_last(operator_idname)
    if last_used is None:
        return
    for prop in last_used.bl_rna.properties:
        if prop.identifier == "rna_type" or prop.is_readonly:
            continue
        try:
            setattr(last_used, prop.identifier, prop.default)
        except (AttributeError, TypeError):
            pass
