# Test plan :
# - 1. Read the catalog definition file sitting next to assets.blend, the one Blender
#      reads for that library: every catalog line holds a uuid, a path and a simple
#      name, ids and paths are unique, and each is a valid uuid.
# - 2. Pin the shape of the tree the add-on ships: one root catalog, every other
#      catalog nested under it, path SurfacePsycho/<name>.
# - 3. Append every asset of assets.blend (node groups, objects, collections) and check
#      each one carries a catalog id that the definition file declares. An asset filed
#      under no catalog, or under an id the file does not declare, shows up in the asset
#      browser outside of any catalog, which is the defect pinned here.
# - 4. Pin the shape of the filing: nothing sits in the root catalog, and no declared
#      catalog is left empty.
#
# Run with : python tests/assets_catalog_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest
from pathlib import Path
from uuid import UUID

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy

from surfacepsycho.common.resources import get_assets_file

# the copy the asset library points at, made from src/surfacepsycho/assets at register
# time, see common/resources.py
ASSETS_FILE = get_assets_file()

CATALOG_FILE = ASSETS_FILE.parent / "blender_assets.cats.txt"
ROOT_CATALOG = "SurfacePsycho"
ASSET_DATA_TYPES = ("node_groups", "objects", "collections")

# Blender reads the catalog file when the library is loaded, so a file at the wrong
# place, or one whose ids do not match the blend, silently shows an empty catalog tree.
EMPTY_CATALOG_ID = "00000000-0000-0000-0000-000000000000"


def read_catalog_file():
    """{catalog id: (catalog path, simple name)} of the file next to assets.blend."""
    catalogs = {}
    for line in CATALOG_FILE.read_bytes().decode("utf-8").splitlines():
        if not line.strip() or line.startswith(("#", "VERSION")):
            continue
        catalog_id, path, name = line.split(":")
        catalogs[catalog_id] = (path, name)
    return catalogs


def append_assets():
    """Append every asset of assets.blend, and return the datablocks by data type.

    Appending rather than linking: linking drops asset_data, and asset_data holds the
    catalog id this test is about.
    """
    appended = {}
    for data_type in ASSET_DATA_TYPES:
        with bpy.data.libraries.load(
            str(ASSETS_FILE), link=False, assets_only=True
        ) as (source, target):
            names = list(getattr(source, data_type))
            # The list handed to target is the one Blender fills with the appended
            # datablocks once the load is over, so it holds them after the block.
            setattr(target, data_type, names)
        appended[data_type] = [asset for asset in names if asset is not None]
    return appended


class AssetsCatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalogs = read_catalog_file()
        cls.appended = append_assets()
        cls.assets = [
            asset for data_type in ASSET_DATA_TYPES for asset in cls.appended[data_type]
        ]

    @classmethod
    def tearDownClass(cls):
        # The appended assets would otherwise be there for the next file of the suite.
        for data_type, assets in cls.appended.items():
            collection = getattr(bpy.data, data_type)
            for asset in assets:
                collection.remove(asset)
        bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)

    def catalog_of(self, asset):
        self.assertIsNotNone(asset.asset_data, f"{asset.name} is not an asset")
        return asset.asset_data.catalog_id

    def test_the_catalog_file_is_next_to_the_asset_file(self):
        self.assertEqual(CATALOG_FILE.parent, ASSETS_FILE.parent)
        self.assertTrue(CATALOG_FILE.is_file(), str(CATALOG_FILE))
        self.assertGreater(len(self.catalogs), 0)

    def test_catalog_ids_and_paths_are_valid_and_unique(self):
        paths = []
        for catalog_id, (path, name) in self.catalogs.items():
            UUID(catalog_id)  # raises if the id is not a uuid
            self.assertEqual(path.split("/")[-1], name, "name is not the path tail")
            paths.append(path)
        self.assertEqual(len(paths), len(set(paths)), "two catalogs share a path")

    def test_the_tree_hangs_under_one_root_catalog(self):
        paths = {path for path, _ in self.catalogs.values()}
        self.assertIn(ROOT_CATALOG, paths)
        nested = sorted(path for path in paths if path != ROOT_CATALOG)
        self.assertEqual(
            [path for path in nested if not path.startswith(ROOT_CATALOG + "/")],
            [],
            "a catalog is not nested under the root",
        )

    def test_every_asset_is_filed_in_a_declared_catalog(self):
        unfiled = []
        unknown = {}
        for asset in self.assets:
            catalog_id = self.catalog_of(asset)
            if not catalog_id or catalog_id == EMPTY_CATALOG_ID:
                unfiled.append(asset.name)
            elif catalog_id not in self.catalogs:
                unknown[asset.name] = catalog_id
        self.assertEqual(unfiled, [], "assets filed under no catalog")
        self.assertEqual(unknown, {}, "assets filed under a catalog the file lacks")

    def test_the_root_catalog_holds_nothing_and_the_others_are_used(self):
        root_ids = {
            catalog_id
            for catalog_id, (path, _) in self.catalogs.items()
            if path == ROOT_CATALOG
        }
        per_catalog = {}
        for asset in self.assets:
            catalog_id = self.catalog_of(asset)
            per_catalog[catalog_id] = per_catalog.get(catalog_id, 0) + 1
        self.assertEqual(
            {catalog_id for catalog_id in per_catalog if catalog_id in root_ids},
            set(),
            "assets filed in the root catalog",
        )
        self.assertEqual(
            sorted(
                self.catalogs[catalog_id][1]
                for catalog_id, (path, _) in self.catalogs.items()
                if path != ROOT_CATALOG and catalog_id not in per_catalog
            ),
            [],
            "declared catalogs left empty",
        )


if __name__ == "__main__":
    unittest.main()
