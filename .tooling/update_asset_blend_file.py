"""Rebuild src/surfacepsycho/assets/assets.blend from feature_table.yaml.

Blender is imported as a Python module, like tests/sp_test_env.py does, so no
Blender process is launched: run `python .tooling/update_asset_blend_file.py`.
The blend file is opened in the Blender UI at the end for a last check
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path
from typing import NamedTuple

SCRIPT_PATH = Path(__file__).resolve()
REPO_ROOT = SCRIPT_PATH.parent.parent  # surfacepsycho/
QUEST_ROOT = REPO_ROOT.parent  # folder holding the source .blend files
ADDON_DIR = REPO_ROOT / "src" / "surfacepsycho"
FEATURES_TABLE_PATH = REPO_ROOT / "feature_table.yaml"
ASSET_LIST_PATH = ADDON_DIR / "common" / "asset_list.py"
ASSETS_FILE = ADDON_DIR / "assets" / "assets.blend"

# Blender reads those folders when it initializes, so they must be set before the
# bpy import below, which is why it sits mid-file. A scratch user folder keeps the
# run away from the real Blender configuration.
#
# The environment is copied first: the Blender launched at the end of the run must
# start from the caller's environment, not from the redirected one below, or it
# opens with a factory configuration (no keymaps, no add-on, no asset library).
_CALLER_ENV = dict(os.environ)
_SCRATCH_USER_DIR = os.path.join(tempfile.gettempdir(), "surfacepsycho-assets-user")
for _folder in ("CONFIG", "SCRIPTS", "EXTENSIONS", "DATAFILES"):
    os.environ["BLENDER_USER_" + _folder] = os.path.join(_SCRATCH_USER_DIR, _folder)

import bpy
from packaging.version import Version

bpy.context.preferences.use_preferences_save = False

sys.path.insert(0, str(ADDON_DIR))

from common import enums, version_utils

VERSION = Version(enums.VERSION_STR)
set_nodes_version = version_utils.set_nodes_version
replace_duplicates = version_utils.replace_duplicates

RED = "\033[91m"
GREEN = "\033[32m"
BLUE = "\033[94m"
RESET = "\033[0m"
YELLOW = "\033[33m"


def enable_console_colors():
    """Blender used to switch that on for us, a plain python run does not. Redirected
    output has no console mode to change, so this is a no-op there.
    """
    if os.name != "nt":
        return

    import ctypes

    kernel32 = ctypes.windll.kernel32
    enable_virtual_terminal_processing = 0x0004
    for std_handle in (-11, -12):  # STD_OUTPUT_HANDLE, STD_ERROR_HANDLE
        handle = kernel32.GetStdHandle(std_handle)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(
                handle, mode.value | enable_virtual_terminal_processing
            )

TABLE_ID_PREFIX = "- id: "
TABLE_TYPE_KEY = "  type:"
TABLE_CATALOG_KEY = "  catalog:"
TABLE_TAGS_KEY = "  tags:"
TABLE_TAG_ITEM = "    - "

NODE_GROUP_TYPES = ("modifier", "nodegroup")
OBJECT_TYPES = ("object",)
COLLECTION_TYPES = ("collection",)

# The table records no file of its own: node group assets always come from the lib at
# the repo root, objects and collections from the shapes presets of the quest folder.
NODE_GROUP_FILE = "SP NodeLib.blend"
NODELIB_SET_NAME = "NODELIB"
SHAPE_FILE = "SP - Shapes presets.blend"

ROOT_CATALOG = "SurfacePsycho"


class AssetSpec(NamedTuple):
    """What the table says about one asset."""

    name: str  # asset name in Blender
    catalog: str  # catalog name, None when the table files the asset under nothing
    tags: tuple  # tag names, in table order


class FeaturesTable(NamedTuple):
    """The rows of feature_table.yaml this script appends.

    The asset lists hold one AssetSpec per row, in table order. The table is the
    source of truth, so a name it gives twice is kept and reported rather than
    merged: only the append step needs one entry per name.
    """

    sources: list  # AssetSpec of the node group rows
    objects: list  # AssetSpec of the object rows
    collections: list  # AssetSpec of the collection rows
    catalogs: list  # catalog names in table order
    uncatalogued: list  # node groups filed under no catalog
    duplicated: list  # asset names the table gives more than one row


def delete_all_data():
    bpy.data.batch_remove(bpy.data.objects)
    bpy.data.batch_remove(bpy.data.collections)
    bpy.data.batch_remove(bpy.data.node_groups)
    bpy.data.batch_remove(bpy.data.meshes)
    bpy.data.batch_remove(bpy.data.curves)
    bpy.data.batch_remove(bpy.data.grease_pencils)
    bpy.data.batch_remove(bpy.data.fonts)
    bpy.data.batch_remove(bpy.data.materials)


def write_catalog_file(catalog_file, catalog_names):
    """Rewrite the catalog definition file, one catalog per name.

    Returns {catalog name: catalog uuid}.
    """
    lines = [
        "# This is an Asset Catalog Definition file for Blender.",
        "#",
        "# Empty lines and lines starting with `#` will be ignored.",
        "# The first non-ignored line should be the version indicator.",
        '# Other lines are of the format "UUID:catalog/path/for/assets:simple catalog name"',
        "",
        "VERSION 1",
        "",
    ]

    catalog_uuids = {}
    for catalog_name in (ROOT_CATALOG, *catalog_names):
        catalog_uuid = str(uuid.uuid4())
        catalog_uuids[catalog_name] = catalog_uuid
        if catalog_name == ROOT_CATALOG:
            catalog_path = catalog_name
        else:
            catalog_path = ROOT_CATALOG + "/" + catalog_name
        lines.append(f"{catalog_uuid}:{catalog_path}:{catalog_name}")
        print(f"Created catalog: {catalog_name} ({catalog_path})")

    catalog_file.write_text("\n".join(lines) + "\n")
    print(f"Wrote catalog file at: {catalog_file}")
    return catalog_uuids


def assign_asset(asset_name, catalog_uuid, tags):
    """File the asset under its catalog, and set its tags and credits."""
    asset = None

    # Check different data types
    if asset_name in bpy.data.collections:
        asset = bpy.data.collections[asset_name]
    elif asset_name in bpy.data.objects:
        asset = bpy.data.objects[asset_name]
    elif asset_name in bpy.data.node_groups:
        asset = bpy.data.node_groups[asset_name]
    elif asset_name in bpy.data.materials:
        asset = bpy.data.materials[asset_name]
    elif asset_name in bpy.data.meshes:
        asset = bpy.data.meshes[asset_name]
    else:
        print(f"Asset '{asset_name}' not found in any data category")
        return

    if asset.asset_data is None:
        raise ValueError(f"'{asset_name}' is not marked as an asset")

    if catalog_uuid is not None:
        asset.asset_data.catalog_id = catalog_uuid

    # The table is the source of truth, so source tags are replaced, not merged.
    for tag in list(asset.asset_data.tags):
        asset.asset_data.tags.remove(tag)
    for tag in tags:
        asset.asset_data.tags.new(tag)

    asset.asset_data.license = "GPL 3.0"
    asset.asset_data.copyright = "2026 Romain Guimbal"
    asset.asset_data.author = "Romain Guimbal"


def unique(values):
    """Return the values without their repeats, in order."""
    kept = []
    for value in values:
        if value not in kept:
            kept.append(value)
    return kept


def append_by_name(filepath, specs, catalog_uuids, asset_type="node_groups"):
    datablock_path = {
        "node_groups": "node_groups",
        "objects": "objects",
        "collections": "collections",
    }.get(asset_type, "node_groups")

    filepath = str(filepath)

    # link=False because link=True does not keep asset_data
    with bpy.data.libraries.load(filepath, link=False, assets_only=True) as (
        data_from,
        data_to,
    ):
        # Get all available names from the file
        available = getattr(data_from, datablock_path)

        # Load only the assets we need, once each: Blender appends by name, and the
        # rows a name repeats are reported by read_features_table.
        for name in unique(spec.name for spec in specs):
            if name in available:
                getattr(data_to, datablock_path).append(name)

    # Access the loaded assets and file them under the catalog the table gives
    loaded_data = getattr(data_to, datablock_path)
    for item in loaded_data:
        if item is None or item.asset_data is None:
            continue
        spec = next((spec for spec in specs if spec.name == item.name), None)
        if spec is None:
            continue
        catalog_uuid = None if spec.catalog is None else catalog_uuids[spec.catalog]
        assign_asset(item.name, catalog_uuid, spec.tags)

    # link object
    if asset_type == "objects":
        for obj in data_to.objects:
            if obj is not None:
                bpy.context.collection.objects.link(obj)
                obj.location = (0, 0, 0)

    # Link collections
    elif asset_type == "collections":
        for collection in data_to.collections:
            if collection is not None:
                bpy.context.scene.collection.children.link(collection)


def remove_fake_user_node_groups():
    for ng in bpy.data.node_groups:
        if ng.use_fake_user and ng.asset_data is None:
            ng.use_fake_user = False


def hide_manage_panel():
    for ng in bpy.data.node_groups:
        if ng.type == "GEOMETRY":
            ng.show_modifier_manage_panel = False

    for o in bpy.data.objects:
        for m in o.modifiers:
            if m.type == "NODES":
                m.show_manage_panel = False


def read_table_value(line, key):
    """Read table lines values"""
    value = line[len(key) :].split(" #")[0].strip().strip("'\"")
    return None if value in ("", "null", "~") else value


def read_features_table():
    """Group the features table by datablock kind, in table order."""
    records = []
    record = None
    reading_tags = False
    for line in FEATURES_TABLE_PATH.read_bytes().decode("utf-8").splitlines():
        if line.startswith(TABLE_ID_PREFIX):
            record = {}
            records.append(record)
            record[TABLE_ID_PREFIX] = read_table_value(line, TABLE_ID_PREFIX)
            reading_tags = False
        elif record is not None:
            if reading_tags and line.startswith(TABLE_TAG_ITEM):
                record[TABLE_TAGS_KEY].append(
                    read_table_value(line, TABLE_TAG_ITEM)
                )
                continue
            reading_tags = False
            for key in (TABLE_TYPE_KEY, TABLE_CATALOG_KEY):
                # First occurrence wins, so a repeated key cannot overwrite the
                # record's own value.
                if line.startswith(key):
                    record.setdefault(key, read_table_value(line, key))
            if line.startswith(TABLE_TAGS_KEY):
                record.setdefault(TABLE_TAGS_KEY, [])
                reading_tags = True

    sources = []
    objects = []
    collections = []
    catalogs = []  # ordered set
    uncatalogued = []
    duplicated = []
    seen = []
    for record in records:
        name = record[TABLE_ID_PREFIX]
        feature_type = record.get(TABLE_TYPE_KEY)
        if feature_type not in NODE_GROUP_TYPES + OBJECT_TYPES + COLLECTION_TYPES:
            continue
        catalog = record.get(TABLE_CATALOG_KEY)
        if catalog is not None and catalog not in catalogs:
            catalogs.append(catalog)
        if name in seen:
            duplicated.append(name)
        else:
            seen.append(name)
        spec = AssetSpec(name, catalog, tuple(record.get(TABLE_TAGS_KEY) or ()))
        if feature_type in NODE_GROUP_TYPES:
            if catalog is None:
                uncatalogued.append(name)
            sources.append(spec)
        elif feature_type in OBJECT_TYPES:
            objects.append(spec)
        else:
            collections.append(spec)

    return FeaturesTable(
        sources,
        objects,
        collections,
        catalogs,
        uncatalogued,
        duplicated,
    )


def write_asset_list(sources):
    """Regenerate asset_list.py from the features table."""
    text = ASSET_LIST_PATH.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in text else "\n"

    names = sorted(unique(spec.name for spec in sources))
    lines = [f"{NODELIB_SET_NAME} = {{"]
    lines.extend(f'    "{name}",' for name in names)
    lines.append("}")
    lines.append("")
    lines.append("ASSET_NODE_GROUPS = (")
    lines.append(f"    {NODELIB_SET_NAME}")
    lines.append(")")

    ASSET_LIST_PATH.write_bytes((eol.join(lines) + eol).encode("utf-8"))
    return len(names)


def focus_window(process_id, timeout=20.0):
    """Raise the first window of `process_id` to the foreground (Windows only).

    Blender takes a while to show its window, hence the polling, and Windows only
    lets the foreground application take the focus, so the foreground thread's
    input queue is borrowed for the call. Returns False when no window showed up.
    Other platforms open their windows in front already, so there is nothing to do.
    """
    if os.name != "nt":
        return True

    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    windows = []

    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def collect(hwnd, _lparam):
        owner = wintypes.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == process_id and user32.IsWindowVisible(hwnd):
            windows.append(hwnd)
        return True

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        windows.clear()
        user32.EnumWindows(collect, 0)
        if windows:
            hwnd = windows[0]
            foreground_thread = user32.GetWindowThreadProcessId(
                user32.GetForegroundWindow(), None
            )
            own_thread = kernel32.GetCurrentThreadId()
            user32.AttachThreadInput(foreground_thread, own_thread, True)
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            user32.SetForegroundWindow(hwnd)
            user32.AttachThreadInput(foreground_thread, own_thread, False)
            for _ in range(20):
                if user32.GetForegroundWindow() == hwnd:
                    return True
                time.sleep(0.05)
            return False
        time.sleep(0.5)

    return False


def open_in_blender(file_path):
    """Show the result in the Blender UI, as the Open assets task does."""
    blender = shutil.which("blender")
    if blender is None:
        print(f"{YELLOW}No blender on PATH, open {file_path} by hand{RESET}")
        return

    process = subprocess.Popen([blender, str(file_path)], env=_CALLER_ENV)
    print(f"Opening {file_path} in Blender")
    if not focus_window(process.pid):
        print(f"{YELLOW}Could not bring the Blender window to the front{RESET}")


################################
#                              #
#            MAIN              #
#                              #
################################

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--file",
        type=Path,
        default=ASSETS_FILE,
        help=f"blend file to rebuild (default: {ASSETS_FILE})",
    )
    args = parser.parse_args()

    assets_file = args.file.resolve()
    catalog_file = assets_file.parent / "blender_assets.cats.txt"

    enable_console_colors()
    print(f"\n\n{BLUE}==================================================")
    print("                UPDATE ASSET FILE")
    print(f"=================================================={RESET}\n")

    print("Reading features table..")
    table = read_features_table()

    print("\nOpening asset file..")
    bpy.ops.wm.open_mainfile(filepath=str(assets_file), load_ui=True)

    print("\n______________________________________________________\n")
    print("Deleting Data..")
    delete_all_data()

    print("\n______________________________________________________\n")
    print("Create Catalogs..")
    catalog_uuids = write_catalog_file(catalog_file, table.catalogs)

    print("\n______________________________________________________\n")
    print("Appending Groups..")
    append_by_name(
        REPO_ROOT / NODE_GROUP_FILE,
        table.sources,
        catalog_uuids,
        "node_groups",
    )

    print("\n______________________________________________________\n")
    print("Appending Objects..")
    append_by_name(
        QUEST_ROOT / SHAPE_FILE, table.objects, catalog_uuids, "objects"
    )

    print("\n______________________________________________________\n")
    print("Appending Collections..")
    append_by_name(
        QUEST_ROOT / SHAPE_FILE, table.collections, catalog_uuids, "collections"
    )

    print("\n______________________________________________________\n")
    print("Make Local..")
    bpy.ops.object.make_local(type="ALL")

    print("\nReplace duplicates..")
    replace_duplicates()

    print("\nClear unused data..")
    remove_fake_user_node_groups()
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    print("\n")
    set_nodes_version()

    print("Hide manage panels..")
    hide_manage_panel()

    print("\n______________________________________________________\n")
    print("Update asset list..")
    count = write_asset_list(table.sources)
    print(f"{count} node groups written to {ASSET_LIST_PATH}")
    if table.uncatalogued:
        print(f"\n{YELLOW}{len(table.uncatalogued)} node groups with no catalog :")
        for name in table.uncatalogued:
            print("   " + name)
        print(f"{RESET}")
    if table.duplicated:
        print(f"\n{YELLOW}{len(table.duplicated)} assets with more than one row in the table :")
        for name in table.duplicated:
            print("   " + name)
        print(f"{RESET}")

    missing = {}
    for data_name, expected in (
        ("node_groups", table.sources),
        ("objects", table.objects),
        ("collections", table.collections),
    ):
        present = getattr(bpy.data, data_name).keys()
        absent = sorted(unique(spec.name for spec in expected))
        absent = [name for name in absent if name not in present]
        if absent:
            missing[data_name] = absent

    print("\n______________________________________________________\n")
    print("Save..")
    bpy.ops.wm.save_as_mainfile(filepath=str(assets_file))

    # Print Final status
    if not missing:
        print("\n" + GREEN + "=" * 50)
        print("\n         Assets successfully updated !\n")
        print("=" * 50 + RESET)
    else:
        print("\n" + RED + "=" * 50)
        print("\n         Missing assets\n")
        for data_name, names in missing.items():
            print(f"  {data_name}:")
            for name in names:
                print(f'- "{name}"')
        print("=" * 50 + RESET)

    open_in_blender(assets_file)
