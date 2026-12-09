import bpy
import gpu  # type: ignore
import numpy as np
from bpy.types import Operator  # type: ignore
from bpy_extras import view3d_utils  # type: ignore
from gpu_extras.batch import batch_for_shader  # type: ignore
from mathutils import Vector  # type: ignore

shader = None
active_tool_idname = ""  # set by toolbar_tools

_mouse_abs_y = 0
_mouse_region_x = 0
_mouse_region_y = 0
_hovered_object = None

LINE_WIDTH = 4.0
_HOVER_COLOR = (0.5, 0.5, 1.0, 0.6)
_WHITE = (1.0, 1.0, 1.0, 1.0)

# The segment id closest to the cursor on the hovered object, updated each draw
_hovered_sid = None
_hovered_mid = None  # median vertex of the boundary vertices of the hovered segment

_addon_keymaps : list[tuple] = []


# The selection lives in scene.sp_properties.selected_segments (see macros.SP_Props_Group)
def get_selected_segments(context=None) -> list[tuple]:
    """Selected segments as a list of (obj_name, segment_id, position) tuples."""
    context = context or bpy.context
    return [
        (item.obj_name, item.segment_id, tuple(item.position))
        for item in context.scene.sp_properties.selected_segments
    ]


def clear_selected_segments(context=None):
    context = context or bpy.context
    context.scene.sp_properties.selected_segments.clear()


def _segment_key(obj_name, segment_id, position):
    """Positions are stored as float32, so quantise before comparing them."""
    return (
        obj_name,
        segment_id,
        tuple(float(np.float32(c)) for c in position),
    )


def _add_selected_segment(segments, key):
    item = segments.add()
    item.obj_name = key[0]
    item.segment_id = key[1]
    item.position = key[2]


def get_boundary_edge_data(obj, depsgraph):
    """Returns (boundary_verts_by_seg, midpoints) for boundary edges.
    boundary_verts_by_seg: {segment_id: [pos0, pos1, pos0, pos1, ...]} (in world-space)
    midpoints: [(mid_3d, segment_id), ...]
    """
    if obj is None or obj.type != "MESH":
        return {}, []

    obj_eval = obj.evaluated_get(depsgraph)
    mesh = obj_eval.data
    if "segment_id" not in mesh.attributes:
        return {}, []

    n_verts = len(mesh.vertices)
    n_edges = len(mesh.edges)
    if n_verts == 0 or n_edges == 0:
        return {}, []

    mat = obj.matrix_world

    pos = np.zeros(n_verts * 3, dtype=np.float64)
    mesh.attributes["position"].data.foreach_get("vector", pos)
    pos = pos.reshape((-1, 3))

    pos_w = np.array([(mat @ Vector(p))[:] for p in pos], dtype=np.float32)

    seg_ids = np.zeros(n_edges, dtype=np.int32)
    mesh.attributes["segment_id"].data.foreach_get("value", seg_ids)

    edge_vi = np.zeros(n_edges * 2, dtype=np.int32)
    mesh.edges.foreach_get("vertices", edge_vi)
    edge_vi = edge_vi.reshape((-1, 2))

    # boundary edges: appear in exactly one face loop
    n_loops = len(mesh.loops)
    loop_edge_idx = np.zeros(n_loops, dtype=np.int32)
    mesh.loops.foreach_get("edge_index", loop_edge_idx)
    edge_face_count = np.bincount(loop_edge_idx, minlength=n_edges)
    boundary_mask = edge_face_count <= 1

    boundary_verts_by_seg = {}
    midpoints = []
    for i in range(n_edges):
        if not boundary_mask[i]:
            continue
        sid = int(seg_ids[i])
        v0 = pos_w[edge_vi[i, 0]]
        v1 = pos_w[edge_vi[i, 1]]
        if sid not in boundary_verts_by_seg:
            boundary_verts_by_seg[sid] = []
        boundary_verts_by_seg[sid].append(tuple(v0))
        boundary_verts_by_seg[sid].append(tuple(v1))
        mid = (
            (float(v0[0]) + float(v1[0])) * 0.5,
            (float(v0[1]) + float(v1[1])) * 0.5,
            (float(v0[2]) + float(v1[2])) * 0.5,
        )
        midpoints.append((mid, sid))

    return boundary_verts_by_seg, midpoints


class SP_OT_segment_update_mouse(Operator):
    """Internal: records mouse position for the segment ID overlay."""

    bl_idname = "view3d.segment_update_mouse"
    bl_label = "Segment Update Mouse"
    bl_options = {"INTERNAL"}

    def invoke(self, context, event):
        global _mouse_abs_x, _mouse_abs_y, _mouse_region_x, _mouse_region_y, _hovered_object
        _mouse_abs_x = event.mouse_x
        _mouse_abs_y = event.mouse_y

        region = context.region
        if region is not None:
            _mouse_region_x = event.mouse_x - region.x
            _mouse_region_y = event.mouse_y - region.y

        if context.mode == "OBJECT":
            try:
                tool = context.workspace.tools.from_space_view3d_mode("OBJECT")
            except Exception:
                tool = None

            if tool is not None and tool.idname == active_tool_idname:
                old_active = context.view_layer.objects.active
                old_selected = list(context.selected_objects)

                select_ran = False
                try:
                    bpy.ops.view3d.select(
                        "EXEC_REGION_WIN",
                        extend=False,
                        deselect=False,
                        toggle=False,
                        center=False,
                        enumerate=False,
                        object=False,
                        location=(_mouse_region_x, _mouse_region_y),
                    )
                    select_ran = True
                except Exception:
                    pass

                if select_ran:
                    picked = (
                        context.selected_objects[0]
                        if context.selected_objects
                        else None
                    )
                else:
                    picked = None
                _hovered_object = picked

                # Restore original selection state
                if picked is not None:
                    try:
                        picked.select_set(False)
                    except ReferenceError:
                        pass
                for obj in old_selected:
                    try:
                        obj.select_set(True)
                    except ReferenceError:
                        pass
                try:
                    context.view_layer.objects.active = old_active
                except ReferenceError:
                    pass
            else:
                _hovered_object = None

        if context.area:
            context.area.tag_redraw()
        return {"PASS_THROUGH"}


class SP_OT_segment_select_click(Operator):
    bl_idname = "view3d.segment_select_click"
    bl_description = "Toggle segment selection for hovered segment"
    bl_label = "Segment Select Click"
    bl_options = {"INTERNAL"}

    def invoke(self, context, event):
        try:
            tool = context.workspace.tools.from_space_view3d_mode("OBJECT")
        except Exception:
            return {"PASS_THROUGH"}

        if tool is None or tool.idname != active_tool_idname:
            return {"PASS_THROUGH"}

        if _hovered_object is None or _hovered_sid is None:
            clear_selected_segments(context)
            if context.area:
                context.area.tag_redraw()
            return {"FINISHED"}

        segments = context.scene.sp_properties.selected_segments
        key = _segment_key(_hovered_object.name, _hovered_sid, _hovered_mid)
        if not event.shift:
            segments.clear()
            _add_selected_segment(segments, key)
        else:
            hovered_index = next(
                (
                    i
                    for i, item in enumerate(segments)
                    if _segment_key(item.obj_name, item.segment_id, item.position)
                    == key
                ),
                None,
            )
            if hovered_index is None:
                _add_selected_segment(segments, key)
            else:
                segments.remove(hovered_index)

        if context.area:
            context.area.tag_redraw()
        return {"FINISHED"}


def draw_callback():
    global shader, _hovered_object, _mouse_region_x, _mouse_region_y, _hovered_sid, _hovered_mid

    if bpy.context.mode != "OBJECT":
        return

    try:
        tool = bpy.context.workspace.tools.from_space_view3d_mode("OBJECT")
    except Exception:
        return

    if tool is None or tool.idname != active_tool_idname:
        return

    region = bpy.context.region
    rv3d = bpy.context.region_data
    if region is None or rv3d is None:
        return

    depsgraph = bpy.context.evaluated_depsgraph_get()

    if shader is None:
        shader = gpu.shader.from_builtin("POLYLINE_UNIFORM_COLOR")

    viewport = gpu.state.viewport_get()
    viewport_size = (float(viewport[2]), float(viewport[3]))

    gpu.state.blend_set("ALPHA")
    gpu.state.depth_test_set("NONE")
    shader.bind()
    shader.uniform_float("viewportSize", viewport_size)
    shader.uniform_float("lineWidth", LINE_WIDTH)

    # Hover detection: find closest segment on the hovered object only.
    _hovered_sid = None
    _hovered_mid = None
    hovered = _hovered_object
    if hovered is not None:
        try:
            boundary_verts_by_seg, midpoints = get_boundary_edge_data(
                hovered, depsgraph
            )
        except ReferenceError:
            _hovered_object = None
            boundary_verts_by_seg, midpoints = {}, []

        closest_sid = None
        min_dist_sq = float("inf")
        for mid_3d, sid in midpoints:
            p2d = view3d_utils.location_3d_to_region_2d(region, rv3d, Vector(mid_3d))
            if p2d is None:
                continue
            dx = p2d.x - _mouse_region_x
            dy = p2d.y - _mouse_region_y
            dist_sq = dx * dx + dy * dy
            if dist_sq < min_dist_sq:
                min_dist_sq = dist_sq
                closest_sid = sid

        _hovered_sid = closest_sid
        if closest_sid is not None and closest_sid in boundary_verts_by_seg:
            verts = boundary_verts_by_seg[closest_sid]
            n = len(verts)
            mid = n // 2
            if n % 2 == 1:
                _hovered_mid = verts[mid]
            else:
                a, b = verts[mid - 1], verts[mid]
                _hovered_mid = (
                    (a[0] + b[0]) * 0.5,
                    (a[1] + b[1]) * 0.5,
                    (a[2] + b[2]) * 0.5,
                )
        if closest_sid is not None and closest_sid in boundary_verts_by_seg:
            batch = batch_for_shader(
                shader, "LINES", {"pos": boundary_verts_by_seg[closest_sid]}
            )
            shader.uniform_float("color", _HOVER_COLOR)
            batch.draw(shader)

    # Draw selected segments in white on top, grouped by object to minimise get_boundary_edge_data calls
    selection = get_selected_segments()
    if selection:
        sids_by_obj_name = {}
        for obj_name, sid, _mid in selection:
            sids_by_obj_name.setdefault(obj_name, set()).add(sid)

        scene_objects = {
            obj.name: obj for obj in bpy.context.scene.objects if obj.type == "MESH"
        }
        for obj_name, sids in sids_by_obj_name.items():
            obj = scene_objects.get(obj_name)
            if obj is None:
                continue
            try:
                boundary_verts_by_seg, _ = get_boundary_edge_data(obj, depsgraph)
            except ReferenceError:
                continue
            for sid in sids:
                if sid not in boundary_verts_by_seg:
                    continue
                batch = batch_for_shader(
                    shader, "LINES", {"pos": boundary_verts_by_seg[sid]}
                )
                shader.uniform_float("color", _WHITE)
                batch.draw(shader)

    gpu.state.blend_set("NONE")
    gpu.state.depth_test_set("LESS_EQUAL")


class SP_OT_overwrite_segment_selection(Operator):
    bl_idname = "view3d.sp_overwrite_segment_selection"
    bl_label = "SP - Overwrite Segment Selection"
    bl_options = {"REGISTER", "UNDO"}

    select_string: bpy.props.StringProperty(name="select_string")

    def execute(self, context):
        segments = context.scene.sp_properties.selected_segments
        segments.clear()
        for obj_name, segment_id, position in eval(self.select_string):
            _add_selected_segment(
                segments, _segment_key(obj_name, segment_id, position)
            )
        return {"FINISHED"}


classes = [
    SP_OT_segment_update_mouse,
    SP_OT_segment_select_click,
    SP_OT_overwrite_segment_selection,
]


def register():
    for c in classes:
        bpy.utils.register_class(c)
    wm = bpy.context.window_manager
    kc = wm.keyconfigs.addon
    if kc:
        km = kc.keymaps.new(name="3D View", space_type="VIEW_3D")
        kmi = km.keymap_items.new(
            SP_OT_segment_update_mouse.bl_idname, "MOUSEMOVE", "ANY", any=True
        )
        _addon_keymaps.append((km, kmi))


def unregister():
    global shader, _hovered_sid, _hovered_mid
    shader = None
    _hovered_sid = None
    _hovered_mid = None
    for km, kmi in _addon_keymaps:
        km.keymap_items.remove(kmi)
    _addon_keymaps.clear()
    for c in classes[::-1]:
        bpy.utils.unregister_class(c)
