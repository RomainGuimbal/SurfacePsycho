# Test plan :
# - 1. Read assets.blend of the resource directory as a library and compare its node
#      group names with common/asset_list.py (NODELIB) and with the mesher names of
#      common/enums.py. The add-on copies src/surfacepsycho/assets/assets.blend there at
#      register time, see common/resources.py, so that is the file it appends from.
#      Only the name lists are read here, nothing is appended or saved.
# - 2. Refresh that copy when the packaged blend is newer, even at the same version:
#      the tooling rebuilds assets.blend without bumping the version, and serving the
#      previous node groups then looks like an outdated library. Pinned on a temporary
#      directory, so nothing is copied for real.
# - 3. Every name MesherName points at is packaged as an asset: that is what the
#      add-object operators append at runtime through common/asset_append.py.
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

import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy

from packaging.version import Version

import surfacepsycho
from surfacepsycho.common import resources
from surfacepsycho.common.asset_list import NODELIB
from surfacepsycho.common.enums import VERSION_STR, MesherName
from surfacepsycho.common.resources import (
    get_addon_directory,
    get_assets_file,
    get_resource_directory,
)
from surfacepsycho.common.version_utils import get_node_version, is_current_version

# sp_test_env registered the add-on above, so the resource directory is populated
# and this is the file append_node_group reads from.
ASSETS_FILE = get_assets_file()

_asset_names = None
_created_groups = []


def asset_node_group_names():
    """Names assets.blend can be asked for by asset_append.append_node_group."""
    global _asset_names
    if _asset_names is None:
        with bpy.data.libraries.load(str(ASSETS_FILE), assets_only=True) as (source, _):
            _asset_names = set(source.node_groups)
    return _asset_names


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

    def test_assets_file_is_the_copy_of_the_packaged_blend(self):
        # two files, two jobs: the extension folder holds the packaged blend, and the
        # resource directory holds the copy the asset library points at
        bundled = get_addon_directory() / "assets" / "assets.blend"
        self.assertTrue(bundled.is_relative_to(Path(surfacepsycho.__file__).parent))
        self.assertTrue(bundled.is_file(), str(bundled))

        self.assertEqual(ASSETS_FILE.parent, get_resource_directory())
        self.assertTrue(ASSETS_FILE.is_file(), str(ASSETS_FILE))
        self.assertGreater(ASSETS_FILE.stat().st_size, 0)

    def test_a_copy_older_than_the_packaged_blend_is_unpacked_again(self):
        # the tooling rebuilds assets.blend at the version already installed, so a
        # version comparison alone keeps serving the previous node groups
        with tempfile.TemporaryDirectory() as tmp:
            copy_dir = Path(tmp)
            for name in resources.CHECK_PATHS:
                copy_dir.joinpath(name).write_text("")
            copy_dir.joinpath(".version").write_text(
                str(resources.get_addon_version())
            )
            # copy_resources_to_dir copies with copy2, so the mtime of the copy is the
            # mtime of the packaged file: an epoch mtime is a copy older than the build
            os.utime(copy_dir.joinpath("assets.blend"), (0, 0))

            with (
                mock.patch.object(
                    resources, "get_resource_directory", return_value=copy_dir
                ),
                mock.patch.object(resources, "copy_resources_to_dir") as copy_resources,
                mock.patch.object(resources, "update_asset_lib_path"),
            ):
                resources.unpack_resources()
                copy_resources.assert_called_once()

                # a copy at least as new as the packaged file is left alone, otherwise
                # every file load would copy 80 MB of assets again
                copy_resources.reset_mock()
                os.utime(copy_dir.joinpath("assets.blend"))
                resources.unpack_resources()
                copy_resources.assert_not_called()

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
