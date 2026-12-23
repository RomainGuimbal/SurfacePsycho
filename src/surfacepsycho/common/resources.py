# Asset library resources, adapted from the brushstroke_tools add-on of Blender
# Studio Tools (SPDX-FileCopyrightText: 2025 Blender Studio Tools Authors,
# SPDX-License-Identifier: GPL-3.0-or-later, distributed by extensions.blender.org).
# Their common/utils.py and preferences.py solve this exact problem and this module
# keeps their mechanism, function names and control flow, so the two add-ons behave
# the same way.
#
# The problem: Blender installs an extension under a version specific folder
# (`.../Blender/5.3/extensions/...`), so the absolute path of the asset library it
# registers is stale after the next Blender upgrade.
#
# The fix: keep the library files in a version free directory of their own. At
# start-up the assets are copied there, re-copied when the add-on version changed,
# and the asset library entry is pointed at that directory, looked up by name so an
# existing entry is repaired instead of duplicated.

import ast
import errno
import os
import platform
import shutil
import subprocess
from pathlib import Path

import bpy

from .enums import ADDON_PREF_KEY, VERSION_STR

asset_lib_name = "SurfacePsycho"

# A resource directory holding all three is a complete copy of the shipped assets.
CHECK_PATHS = [
    "assets.blend",
    "blender_assets.cats.txt",
    ".version",
]

# Written by the test harness and by tooling that must not touch the real home
# directory. The value is read on every call, not at import.
RESOURCE_DIR_ENV_VAR = "SP_RESOURCE_DIR"


def get_addon_directory() -> Path:
    """
    Returns the path of the addon directory, the parent of this common/ package.
    """
    path = os.path.dirname(os.path.realpath(__file__))
    abspath = bpy.path.abspath(path)
    return Path(abspath).parent


def get_bundled_assets_path() -> Path:
    """
    Returns the assets directory shipped with the add-on, i.e. the copy source.
    """
    return get_addon_directory().joinpath("assets")


def get_default_resource_directory() -> Path:
    """
    Returns the version free directory the assets are copied to.

    It sits outside of Blender's own folders on purpose: nothing there is named
    after a Blender version, so a Blender upgrade leaves it in place.
    """
    override = os.environ.get(RESOURCE_DIR_ENV_VAR)
    if override:
        return Path(override)
    path = Path.home().joinpath("SurfacePsycho/Assets/")
    if platform.system() == "Windows":
        path = Path.home().joinpath("AppData/Roaming/SurfacePsycho/Assets/")
    elif platform.system() == "Darwin":
        path = Path.home().joinpath(
            "Library/Application Support/SurfacePsycho/Assets/"
        )
    else:
        path = Path.home().joinpath(".config/surfacepsycho/assets/")
    return path


def get_addon_prefs():
    """
    Returns the add-on preferences, or None when the add-on is imported (tests,
    tooling) instead of enabled, in which case it has no preferences entry.
    """
    addon = bpy.context.preferences.addons.get(ADDON_PREF_KEY)
    if addon is None:
        return None
    return addon.preferences


def get_resource_directory() -> Path:
    """
    Returns the path to be used as asset library, and to copy the assets to.
    """
    addon_prefs = get_addon_prefs()
    resource_dir = addon_prefs.resource_path if addon_prefs else ""
    if resource_dir:
        return Path(resource_dir)
    return get_default_resource_directory()


def get_assets_path() -> Path:
    """
    Returns the directory to read datablocks from: the resource copy, or the
    bundled assets when that copy is missing (add-on not enabled yet, copy failed).
    """
    path = get_resource_directory()
    if path.joinpath("assets.blend").is_file():
        return path
    return get_bundled_assets_path()


def get_assets_file() -> Path:
    """
    Returns assets.blend of the resource directory.
    """
    return get_assets_path().joinpath("assets.blend")


def get_addon_version() -> tuple:
    """
    Returns the version of the running add-on as a tuple, the way .version stores it.
    """
    return tuple(int(part) for part in VERSION_STR.split("."))


def check_resources_valid() -> bool:
    path = get_resource_directory()
    if not path.exists():
        return False

    for name in CHECK_PATHS:
        if not path.joinpath(name).exists():
            return False
    return True


def read_lib_version(dir: Path = None) -> tuple:
    if not dir:
        dir = get_resource_directory()
    with open(dir.joinpath(".version"), "r") as file:
        version = ast.literal_eval(file.read())
        return version


def write_lib_version(dir: Path = None):
    if not dir:
        dir = get_resource_directory()
    with open(dir.joinpath(".version"), "w") as file:
        file.write(str(get_addon_version()))


def copy_resources_to_dir(tgt_dir=""):
    """
    Copy the assets shipped with the add-on over the resource directory.

    Overwriting in place keeps the directory, and so the asset library path, the
    same across add-on updates. .blend1 are Blender's own backups and are not
    shipped, so copying them would only duplicate the assets.
    """
    source_dir = get_bundled_assets_path()
    if not tgt_dir:
        tgt_dir = get_resource_directory()

    try:
        shutil.copytree(
            source_dir,
            tgt_dir,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("*.blend1"),
        )
        write_lib_version()
    except OSError as err:
        # error caused if the source was not a directory
        if err.errno == errno.ENOTDIR:
            shutil.copy2(source_dir, tgt_dir)
            write_lib_version()
        else:
            print("Error: % s" % (err))


def copy_is_outdated() -> bool:
    """
    Returns True when the packaged assets are newer than the copy.
    """
    bundled = get_bundled_assets_path().joinpath("assets.blend")
    copy = get_resource_directory().joinpath("assets.blend")
    return bundled.stat().st_mtime > copy.stat().st_mtime


def unpack_resources():
    """
    Copy the assets to the resource directory, unless the copy is already there,
    comes from this or a newer version of the add-on, and matches the packaged
    assets.

    Called at register and on every file load, so an add-on update refreshes the
    copy in place and the asset library path never has to change. A directory the
    user picked is only refreshed when the version moved: the tooling rebuilds
    assets.blend without bumping the version, and such a rebuild must not
    overwrite a directory the user pointed the add-on at.
    """
    if check_resources_valid():
        addon_prefs = get_addon_prefs()
        custom_path = addon_prefs is not None and addon_prefs.resource_path != ""
        version_current = (
            compare_versions(get_addon_version(), read_lib_version()) <= 0
        )
        if version_current and (custom_path or not copy_is_outdated()):
            return
    copy_resources_to_dir()
    update_asset_lib_path()


def compare_versions(v1: tuple, v2: tuple):
    """Returns n when v1 > v2, 0 when v1 == v2, -n when v1 < v2, while n = 'Index of first significant version tuple element' + 1.
    e.g. (0,2,0), (0,2,1) -> -3
    """
    c = 1
    for e1, e2 in zip(v1, v2):
        if e1 > e2:
            return c
        elif e1 < e2:
            return -c
        c += 1
    return 0


def register_asset_lib():
    """
    Point the asset library at the resource directory, creating the entry if needed.

    The entry is looked up by name, never by path: that is what repairs a library
    left pointing at the previous install, and what keeps a single entry over time.
    """
    asset_libs = bpy.context.preferences.filepaths.asset_libraries
    if asset_lib_name in [a.name for a in asset_libs]:
        return asset_libs[asset_lib_name]
    lib = asset_libs.new()
    lib.name = asset_lib_name
    lib.path = str(get_resource_directory())
    lib.use_relative_path = False


def unregister_asset_lib():
    asset_libs = bpy.context.preferences.filepaths.asset_libraries
    lib = asset_libs.get(asset_lib_name)
    if not lib:
        return
    asset_libs.remove(lib)


def update_asset_lib_path():
    asset_libs = bpy.context.preferences.filepaths.asset_libraries
    if asset_lib_name not in [a.name for a in asset_libs]:
        register_asset_lib()
        return
    lib = asset_libs[asset_lib_name]
    lib.path = str(get_resource_directory())


def open_in_file_manager(path):
    if platform.system() == "Windows":
        os.startfile(path)
    elif platform.system() == "Darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])
