# Test plan :
# - 1. Read src/surfacepsycho/assets/assets.blend as a library and compare its node group
#      names with common/asset_list.py (NODELIB) and with the mesher names of
#      common/enums.py. Only the name lists are read here, nothing is appended or saved.
# - 2. Every name MesherName points at is packaged as an asset: that is what the
#      add-object operators append at runtime through common/asset_append.py.
# - 3. Pin the gap between NODELIB and the packaged assets name by name: the names the
#      list announces that the file does not hold at all, the ones it holds only as plain
#      node groups (not marked as assets, so appending cannot fetch them) and the assets
#      of the file that the list misses. Those mismatches are defects of the shipped
#      library, recorded so that regenerating it shows up as a test failure.
# - 4. Append the node groups NODELIB and the file agree on, one library load, and check
#      with common/version_utils.py that none of them is out of date, then that every node
#      group the same library brought in (the nested ones) is current too.
# - 5. Pin get_node_version / is_current_version on locally built node groups: an
#      unversioned "SP - " group reads as 0.0.0 and counts as outdated, a group
#      carrying the sp_version property is versioned whatever its name, another
#      add-on's node group has no version and always counts as current.
#
# Run with : python tests/asset_library_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest
from pathlib import Path

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy

from packaging.version import Version

import surfacepsycho
from surfacepsycho.common.asset_list import NODELIB
from surfacepsycho.common.enums import ASSETS_FILE, VERSION_STR, MesherName
from surfacepsycho.common.version_utils import get_node_version, is_current_version

# Pinned state of the shipped library against common/asset_list.py. Every list should be
# empty once the asset file and NODELIB agree again.
ABSENT_FROM_ASSET_FILE = [
    "SP - Connect Surface",
    "SP - Crop Patch to Point",
    "SP - Crop or Extend Patch",
    "SP - Crown Surface",
    "SP - NURBS to Bezier Patch",
    "SP - Plot Curve Torsion",
    "SP - Trim Bezier Patch as Compound",
]
PRESENT_BUT_NOT_MARKED_AS_ASSETS = [
    "SP - Disc CP",
    "SP - Set Patch Instance Type",
    "SP - Set Segment Type",
]
ASSETS_ABSENT_FROM_NODELIB = [
    "SP - Convert Segment to NURBS",
]

_asset_names = None
_library_names = None
_created_groups = []


def asset_node_group_names():
    """Names assets.blend can be asked for by asset_append.append_node_group."""
    global _asset_names
    if _asset_names is None:
        with bpy.data.libraries.load(str(ASSETS_FILE), assets_only=True) as (source, _):
            _asset_names = set(source.node_groups)
    return _asset_names


def library_node_group_names():
    """Names of every node group of assets.blend, asset or not."""
    global _library_names
    if _library_names is None:
        with bpy.data.libraries.load(str(ASSETS_FILE)) as (source, _):
            _library_names = set(source.node_groups)
    return _library_names


def make_node_group(name, sp_version=None):
    node_group = bpy.data.node_groups.new(name, "GeometryNodeTree")
    _created_groups.append(node_group)
    if sp_version is not None:
        node_group["sp_version"] = sp_version
    return node_group


def is_from_assets_file(node_group):
    return (
        node_group.library is not None
        and Path(node_group.library.filepath).resolve() == ASSETS_FILE.resolve()
    )


class AssetLibraryTest(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        # Node groups outlive clear_scene() and append_node_group returns whatever is
        # already loaded, so leaving them behind would make the next file run against a
        # library this one loaded instead of appending its own.
        for node_group in list(bpy.data.node_groups):
            if node_group in _created_groups or is_from_assets_file(node_group):
                bpy.data.node_groups.remove(node_group)
        _created_groups.clear()

    def test_assets_file_is_the_packaged_blend_of_the_addon(self):
        self.assertTrue(ASSETS_FILE.is_relative_to(Path(surfacepsycho.__file__).parent))
        self.assertTrue(ASSETS_FILE.is_file(), str(ASSETS_FILE))
        self.assertGreater(ASSETS_FILE.stat().st_size, 0)

    def test_every_mesher_name_is_packaged_as_an_asset(self):
        mesher_names = {str(name) for name in MesherName if name}
        # OFFSET_SURFACE and INVALID are the two mesher names left empty, and since
        # they share the same empty value INVALID is an alias, so the enum has one
        # member less than its declared names
        self.assertEqual(MesherName.INVALID.value, "")
        self.assertEqual(MesherName.INVALID, MesherName.OFFSET_SURFACE)
        self.assertEqual(len(mesher_names), len(MesherName) - 1)
        self.assertEqual(
            sorted(mesher_names - asset_node_group_names()),
            [],
            "mesher named by common/enums.py but not appendable from assets.blend",
        )

    def test_nodelib_names_absent_from_the_asset_file(self):
        self.assertEqual(
            sorted(NODELIB - asset_node_group_names()),
            sorted(ABSENT_FROM_ASSET_FILE + PRESENT_BUT_NOT_MARKED_AS_ASSETS),
            "NODELIB entries that appending cannot fetch from assets.blend",
        )
        # seven of those are not in the file at all, the other three are plain node groups
        self.assertEqual(
            sorted(NODELIB - library_node_group_names()),
            sorted(ABSENT_FROM_ASSET_FILE),
        )

    def test_nodelib_names_that_are_not_marked_as_assets(self):
        asset_names = asset_node_group_names()
        library_names = library_node_group_names()
        for name in PRESENT_BUT_NOT_MARKED_AS_ASSETS:
            self.assertIn(name, library_names)
            self.assertNotIn(
                name, asset_names, f"{name} is now marked as an asset, update the test"
            )

    def test_assets_of_the_file_missing_from_nodelib(self):
        self.assertEqual(
            sorted(asset_node_group_names() - NODELIB), sorted(ASSETS_ABSENT_FROM_NODELIB)
        )

    def test_appended_nodelib_node_groups_report_the_current_version(self):
        present = sorted(NODELIB & asset_node_group_names())
        self.assertGreater(len(present), 0)
        with bpy.data.libraries.load(
            str(ASSETS_FILE), link=True, assets_only=True
        ) as (source, target):
            target.node_groups = present

        self.assertEqual(len(target.node_groups), len(present))
        outdated = {
            node_group.name: str(get_node_version(node_group))
            for node_group in target.node_groups
            if not is_current_version(node_group)
        }
        self.assertEqual(outdated, {}, f"current version is {VERSION_STR}")
        self.assertEqual(
            {get_node_version(node_group) for node_group in target.node_groups},
            {Version(VERSION_STR)},
        )

        nested = [ng for ng in bpy.data.node_groups if is_from_assets_file(ng)]
        self.assertGreater(len(nested), len(present), "no nested node group was linked")
        self.assertEqual(
            [ng.name for ng in nested if not is_current_version(ng)],
            [],
            f"node groups of assets.blend older than {VERSION_STR}",
        )

    def test_get_node_version_of_a_local_node_group(self):
        unversioned = make_node_group("SP - Test Without Version")
        self.assertEqual(get_node_version(unversioned), Version("0.0.0"))

        versioned = make_node_group("SP - Test With Version", sp_version="0.9.0")
        self.assertEqual(get_node_version(versioned), Version("0.9.0"))

        # the sp_version property is read before the name, so a group without the "SP - "
        # prefix but carrying the property is versioned too
        foreign_with_version = make_node_group("Third Party Group", sp_version="0.9.0")
        self.assertEqual(get_node_version(foreign_with_version), Version("0.9.0"))

        foreign = make_node_group("Another Group")
        self.assertIsNone(get_node_version(foreign))

    def test_is_current_version_of_a_local_node_group(self):
        current = make_node_group("SP - Test Current", sp_version=VERSION_STR)
        self.assertTrue(is_current_version(current))

        older = make_node_group("SP - Test Older", sp_version="0.9.0")
        self.assertFalse(is_current_version(older))

        unversioned = make_node_group("SP - Test Unversioned")
        self.assertEqual(get_node_version(unversioned), Version("0.0.0"))
        self.assertFalse(is_current_version(unversioned))

        foreign = make_node_group("Third Party Group Unversioned")
        self.assertIsNone(get_node_version(foreign))
        self.assertTrue(is_current_version(foreign))


if __name__ == "__main__":
    unittest.main()
