from pathlib import Path

import bpy

from ..tools import overlay_endpoints, overlay_segment_selection
from .keymap import EDIT_KEYMAP, OBJ_KEYMAP

_ICON_NAME = "ops.generic.surface_psycho"
_custom_icon_value = None


def _load_custom_icon():
    global _custom_icon_value
    icon_path = Path(__file__).parent.parent / "icons" / (_ICON_NAME + ".dat")
    _custom_icon_value = bpy.app.icons.new_triangles_from_file(str(icon_path))
    from bl_ui.space_toolsystem_common import _icon_cache  # type: ignore
    _icon_cache[_ICON_NAME] = _custom_icon_value


def _unload_custom_icon():
    global _custom_icon_value
    if _custom_icon_value:
        bpy.app.icons.release(_custom_icon_value)
        from bl_ui.space_toolsystem_common import _icon_cache  # type: ignore

        _icon_cache.pop(_ICON_NAME, None)
    _custom_icon_value = None


def _tag_redraw():
    for window in bpy.context.window_manager.windows:
        for area in window.screen.areas:
            if area.type == "VIEW_3D":
                area.tag_redraw()


def remove_draw_handler():
    overlay_endpoints.active_object = None
    _tag_redraw()


class SP_Tool_ObjectMode(bpy.types.WorkSpaceTool):
    bl_space_type = "VIEW_3D"
    bl_context_mode = "OBJECT"
    bl_idname = "object.sp_mode_tool"
    bl_label = "Psycho Mode"
    bl_description = (
        "SurfacePsycho overlays and shortcuts for surface and curve editing"
    )
    bl_icon = _ICON_NAME
    bl_keymap = OBJ_KEYMAP


class SP_Tool_EditMesh(bpy.types.WorkSpaceTool):
    bl_space_type = "VIEW_3D"
    bl_context_mode = "EDIT_MESH"
    bl_idname = "mesh.sp_mode_tool"
    bl_label = "Psycho Mode"
    bl_description = (
        "SurfacePsycho overlays and shortcuts for surface and segment editing"
    )
    bl_icon = _ICON_NAME
    bl_keymap = EDIT_KEYMAP


_TOOL_CLASSES = (SP_Tool_ObjectMode, SP_Tool_EditMesh)
_TOOL_IDNAMES = [cls.bl_idname for cls in _TOOL_CLASSES]


_endpoints_draw_handler = None
_segment_draw_handler = None

_msgbus_owner = object()


def _on_tool_changed():
    remove_draw_handler()


def _subscribe_to_tool():
    bpy.msgbus.subscribe_rna(
        key=(bpy.types.WorkSpaceTool, "idname"),
        owner=_msgbus_owner,
        args=(),
        notify=_on_tool_changed,
    )


@bpy.app.handlers.persistent
def _on_load_post(*_):
    _subscribe_to_tool()


def register():
    global _endpoints_draw_handler, _segment_draw_handler
    _load_custom_icon()
    for i, cls in enumerate(_TOOL_CLASSES):
        bpy.utils.register_tool(cls, separator=(i == 0))

    # Endpoints overlay
    overlay_endpoints.active_group_name = "Endpoints"
    overlay_endpoints.valid_tool_idnames = set(_TOOL_IDNAMES)
    _endpoints_draw_handler = bpy.types.SpaceView3D.draw_handler_add(
        overlay_endpoints.draw_callback, (), "WINDOW", "POST_VIEW"
    )

    # Segment selection overlay
    overlay_segment_selection.active_tool_idname = SP_Tool_ObjectMode.bl_idname
    overlay_segment_selection.register()
    _segment_draw_handler = bpy.types.SpaceView3D.draw_handler_add(
        overlay_segment_selection.draw_callback, (), "WINDOW", "POST_VIEW"
    )

    _subscribe_to_tool()
    bpy.app.handlers.load_post.append(_on_load_post)


def unregister():
    global _endpoints_draw_handler
    bpy.app.handlers.load_post.remove(_on_load_post)
    bpy.msgbus.clear_by_owner(_msgbus_owner)

    if _segment_draw_handler is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_segment_draw_handler, "WINDOW")
    overlay_segment_selection.unregister()
    remove_draw_handler()

    if _endpoints_draw_handler is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_endpoints_draw_handler, "WINDOW")
        _endpoints_draw_handler = None
        overlay_endpoints.shader = None
        overlay_endpoints.batch = None
        overlay_endpoints.active_group_name = None
        overlay_endpoints.valid_tool_idnames = set()

    for cls in reversed(_TOOL_CLASSES):
        bpy.utils.unregister_tool(cls)
    _unload_custom_icon()
