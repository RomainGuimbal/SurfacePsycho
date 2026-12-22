# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTIBILITY or FITNESS FOR A PARTICULAR PURPOSE. See the GNU
# General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see <http://www.gnu.org/licenses/>.

import os

import bpy
from bpy.app.handlers import persistent

from .common import gui, resources, versioning
from .tools import macros


@persistent
def load_handler(dummy):
    """Refresh the asset copy when a file is opened.

    The assets are copied out of the extension folder into a version free
    directory, see common/resources.py: an add-on update made while Blender was
    running only lands there once unpack_resources() runs again. A directory the
    user picked is left alone, only the default one is refreshed automatically.
    """
    addon_prefs = resources.get_addon_prefs()
    if addon_prefs is None or addon_prefs.resource_path:
        return
    resources.unpack_resources()


def update_resource_path(self, context):
    if resources.get_resource_directory() == resources.get_default_resource_directory():
        resources.unpack_resources()
    resources.update_asset_lib_path()


class SP_AddonPreferences(bpy.types.AddonPreferences):
    bl_idname = __package__

    resource_path: bpy.props.StringProperty(
        name="Asset Directory",
        subtype="DIR_PATH",
        description="Where the assets are stored.",
        update=update_resource_path,
    )

    matcaps: bpy.props.BoolProperty(
        name="matcaps installed",
        default=False,
    )

    def draw(self, context):
        layout = self.layout

        col = layout.column()
        col.label(text="Asset Library", icon="ASSET_MANAGER")

        resource_dir = resources.get_resource_directory()
        resources_valid = resources.check_resources_valid()
        col.alert = not resources_valid
        col.prop(self, "resource_path", placeholder=str(resource_dir))
        col.operator("wm.sp_open_resource_directory", icon="ASSET_MANAGER")

        if not os.path.isdir(resource_dir):
            row = col.row()
            row.alert = True
            row.label(text="The asset directory does not exist", icon="ERROR")
        elif not resources_valid:
            row = col.row()
            row.alert = True
            row.label(text="The asset library files were not found", icon="ERROR")
            row.operator("wm.sp_copy_resources", text="", icon="IMPORT")
        elif self.resource_path:
            lib_version = resources.read_lib_version()
            addon_version = resources.get_addon_version()
            version_comp = resources.compare_versions(lib_version, addon_version)
            if version_comp:
                older = ".".join(str(i) for i in lib_version)
                newer = ".".join(str(i) for i in addon_version)
                row = col.row()
                row.alert = True
                row.label(
                    text=f"Version mismatch: assets ({older}) "
                    f"{'>' if version_comp > 0 else '<'} add-on ({newer})",
                    icon="ERROR",
                )
                row = col.row()
                row.label(
                    text="Consider upgrading the add-on and re-copying the assets."
                    if version_comp > 0
                    else "Consider re-copying the assets."
                )
                row.operator("wm.sp_copy_resources", text="", icon="IMPORT")

        col = layout.column()
        row = col.row(align=True)
        row.label(text="Psycho Matcaps")
        row.operator("wm.sp_add_matcaps", text="Add")
        row.operator("wm.sp_remove_matcaps", text="Remove")


def register():
    macros.register()
    gui.register()
    versioning.register()
    bpy.utils.register_class(SP_AddonPreferences)
    bpy.app.handlers.load_post.append(load_handler)
    resources.register_asset_lib()
    resources.unpack_resources()
    # print("--- %s seconds ---" % (time.time() - start_time))


def unregister():
    resources.unregister_asset_lib()
    bpy.app.handlers.load_post.remove(load_handler)
    bpy.utils.unregister_class(SP_AddonPreferences)
    versioning.unregister()
    gui.unregister()
    macros.unregister()


if __package__ == "__main__":
    register()
