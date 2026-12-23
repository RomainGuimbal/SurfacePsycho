# Test plan :
# - 1. Time surfacepsycho.register(), the work Blender does when it enables the add-on,
#      over a few cycles and keep the fastest one. The panels and operators have to be
#      there afterwards, so a register that is fast because it did nothing fails.
# - 2. Guard the two costs that dominate a load and can silently come back: the copy of
#      the 150 MB assets of common/resources.py, patched here so a load that starts
#      copying them is caught, and the asset library entry, which must be pointed at the
#      resource directory once, not recreated on every load.
# - 3. Everything stays registered at the end, so the next file starts from the same
#      state. Measured times are printed, the budget only catches a regression of an
#      order of magnitude, it is not a benchmark of the machine.
#
# Run with : python tests/load_time_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import time
import unittest
from unittest import mock

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

import surfacepsycho
from surfacepsycho.common import resources

# Cycles of unregister/register, the fastest one is kept so a slow first cycle (cold
# file cache, allocation of the asset library entry) does not decide the verdict.
CYCLES = 3

# Seconds. register() takes in the order of 10 ms once the modules are imported and the
# assets are in place; the budget is a hundred times that, so it only fails when a load
# picks up a whole new cost, a copy of the 150 MB assets or a node group update.
BUDGET_SECONDS = 0.05 # 50ms is seems reasonable 

MAIN_PANEL = "SP_PT_MainPanel"
QUICK_EXPORT = "wm.sp_quick_export"


def operator_is_registered(idname):
    """True when bpy.ops exposes idname, KeyError from get_rna_type means it does not."""
    category, name = idname.split(".")
    try:
        getattr(getattr(bpy.ops, category), name).get_rna_type()
    except KeyError:
        return False
    return True


def register():
    start = time.perf_counter()
    surfacepsycho.register()
    return time.perf_counter() - start


def ensure_registered():
    """Leave the add-on registered, whatever the test did."""
    if not hasattr(bpy.types, MAIN_PANEL):
        surfacepsycho.register()


class LoadTimeTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        ensure_registered()

    def tearDown(self):
        ensure_registered()

    def test_register_time_stays_within_budget(self):
        register_durations = []
        unregister_durations = []
        for _ in range(CYCLES):
            start = time.perf_counter()
            surfacepsycho.unregister()
            unregister_durations.append(time.perf_counter() - start)
            start = time.perf_counter()
            surfacepsycho.register()
            register_durations.append(time.perf_counter() - start)

        for label, durations in (
            ("unregister", unregister_durations),
            ("register", register_durations),
        ):
            print(
                f"\n{label}: "
                + ", ".join(f"{duration * 1000:.0f} ms" for duration in durations)
            )

        self.assertLess(min(register_durations), BUDGET_SECONDS)

        # a register that did nothing would be fast, so check it did its job
        self.assertTrue(hasattr(bpy.types, MAIN_PANEL))
        self.assertTrue(hasattr(bpy.types, "SP_MT_PIE_SegmentEdit"))
        self.assertTrue(operator_is_registered(QUICK_EXPORT))

    def test_register_does_not_copy_the_assets_again(self):
        # the copy of unpack_resources is what makes a load long when the resource
        # directory is stale, so it must stay out of a load where it is already there
        self.assertTrue(resources.check_resources_valid())
        surfacepsycho.unregister()
        with mock.patch.object(resources, "copy_resources_to_dir") as copy:
            register()
        copy.assert_not_called()

        self.assertTrue(resources.check_resources_valid())
        self.assertEqual(
            resources.get_resource_directory(), resources.get_default_resource_directory()
        )

    def test_register_does_not_duplicate_the_asset_library_entry(self):
        def library_names():
            return [
                lib.name for lib in bpy.context.preferences.filepaths.asset_libraries
            ]

        surfacepsycho.unregister()
        register()
        surfacepsycho.unregister()
        register()

        self.assertEqual(library_names().count(resources.asset_lib_name), 1)
        lib = bpy.context.preferences.filepaths.asset_libraries[
            resources.asset_lib_name
        ]
        self.assertEqual(lib.path, str(resources.get_resource_directory()))


if __name__ == "__main__":
    unittest.main()
