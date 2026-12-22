import math
import os

import bmesh  # type: ignore
import bpy
import numpy as np
from bpy.types import Operator  # type: ignore
from mathutils import Matrix, Vector  # type: ignore

from ..common import resources
from ..common.asset_append import (
    append_multiple_node_groups,
    append_node_group,
)
from ..common.compound_utils import convert_compound_to_patches
from ..common.enums import ADDON_PREF_KEY, MESHERS, MesherName, SP_obj_type
from ..common.modifier_utils import (
    add_modifier_asset,
    add_modifier_asset_from_node_group,
    change_mod_settings_from_object,
    change_node_socket_value,
    get_modifier_value,
    move_modifier_above_mesher,
    set_modifier_values,
)
from ..common.utils import (
    flip_node_socket_bool,
    or_bool_attribute,
    read_attribute_by_name,
    select_by_attriute,
    selection_mean_point,
    set_segment_type,
    sp_type_of_object,
    toggle_bool_attribute,
)
from .overlay_segment_selection import (
    clear_selected_segments,
    get_selected_segments,
)

CONTINUITY_ITEMS = (
    ("G0", "G0", "Positional Continuity"),
    ("G1", "G1", "Tangential Continuity"),
    ("G2", "G2", "Curvature Continuity"),
    ("G3", "G3", "Higher Order Continuity"),
    ("G4", "G4", "Maximum Continuity"),
)

CONNECT_OPTIONS = ("invert", "continuity", "tension")
BLEND_OPTIONS = ("invert", "continuity1", "continuity2", "tension1", "tension2")


def restore_last_options(operator: Operator, context, prefix: str, names) -> None:
    """Reuse the options of the previous run, unless they were explicitly passed.

    A shortcut calls the operator without arguments, which would reset every option
    to its default. Called first thing in execute so it also covers the last operator
    panel: there the properties are already set back, so they are left untouched.
    """
    last = context.scene.sp_properties
    for name in names:
        if not operator.properties.is_property_set(name):
            setattr(operator, name, getattr(last, prefix + name))


def save_last_options(operator: Operator, context, prefix: str, names) -> None:
    """Store the options of this run so the next trigger reuses them."""
    last = context.scene.sp_properties
    for name in names:
        setattr(last, prefix + name, getattr(operator, name))


def square_fill(context, selection):
    fill_ng, meshing_ng = append_multiple_node_groups(
        ["SP - Square Fill", SP_obj_type.BEZIER_SURFACE.mesher_name]
    )

    # Create the patch
    mesh = bpy.data.meshes.new("Fill Patch")
    mesh.from_pydata([Vector((0, 0, 0))], [], [])
    fill_object = bpy.data.objects.new("Fill Patch", mesh)
    fill_object.location = selection_mean_point(selection)
    context.collection.objects.link(fill_object)

    add_modifier_asset_from_node_group(
        fill_object,
        fill_ng,
        {
            "Target 1": context.scene.objects[selection[0][0]],
            "Target Segment 1": selection[0][1],
            "Target 2": context.scene.objects[selection[1][0]],
            "Target Segment 2": selection[1][1],
            "Target 3": context.scene.objects[selection[2][0]],
            "Target Segment 3": selection[2][1],
            "Target 4": context.scene.objects[selection[3][0]],
            "Target Segment 4": selection[3][1],
        },
    )
    add_modifier_asset_from_node_group(
        fill_object,
        meshing_ng,
        {},
        pin=True,
    )
    return fill_object


def copy_selected_segments(context, selection, obj, copy_ng):
    target_objects = [context.scene.objects[seg[0]] for seg in selection]
    target_segments = [seg[1] for seg in selection]

    for i in range(len(target_objects)):
        add_modifier_asset_from_node_group(
            obj,
            copy_ng,
            {
                "Target": target_objects[i],
                "Target Segment": target_segments[i],
                "Target Shape": "Segment",
                "Keep Existing": True,
                "Auto": False,
                "Merge": True,
            },
        )


def selection_barycenter(selection):
    target_positions = [Vector(seg[2]) for seg in selection]
    loc = Vector()
    for tp in target_positions:
        loc += tp
    loc /= len(target_positions)
    return loc


def segments_to_wire(context, selection, mesher):
    copy_ng, meshing_ng = append_multiple_node_groups(["SP - Copy Geometry", mesher])

    mesh = bpy.data.meshes.new("Curve")
    mesh.from_pydata([], [], [])
    obj = bpy.data.objects.new("Curve", mesh)
    obj.location = selection_barycenter(selection)
    context.collection.objects.link(obj)

    copy_selected_segments(context, selection, obj, copy_ng)

    mesher_settings = {}
    if mesher == SP_obj_type.PLANE.mesher_name:
        mesher_settings.update({"Orient": True})

    add_modifier_asset_from_node_group(obj, meshing_ng, mesher_settings)
    return obj


def fit_fill(context, selection):
    copy_ng, fill_ng, meshing_ng = append_multiple_node_groups(
        [
            "SP - Copy Geometry",
            "SP - Fill 3D Contour",
            SP_obj_type.BEZIER_SURFACE.mesher_name,
        ]
    )
    mesh = bpy.data.meshes.new("Fill")
    mesh.from_pydata([], [], [])
    obj = bpy.data.objects.new("Curve", mesh)
    obj.location = selection_barycenter(selection)
    context.collection.objects.link(obj)

    copy_selected_segments(context, selection, obj, copy_ng)
    add_modifier_asset_from_node_group(obj, fill_ng, {})
    add_modifier_asset_from_node_group(obj, meshing_ng, {})
    return obj


class SP_OT_copy_resources(Operator):
    bl_idname = "wm.sp_copy_resources"
    bl_label = "SP - Copy Assets"
    bl_description = (
        "Copy the asset library files shipped with the add-on over the asset directory"
    )
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return os.path.isdir(resources.get_resource_directory())

    def execute(self, context):
        resources.copy_resources_to_dir()
        return {"FINISHED"}

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.label(
            text="This will overwrite the asset files in the target directory!",
            icon="ERROR",
        )
        layout.label(text=str(resources.get_resource_directory()))


class SP_OT_open_resource_directory(Operator):
    """
    Open the asset directory in the system's default file manager.
    """

    bl_idname = "wm.sp_open_resource_directory"
    bl_label = "SP - Open Asset Directory"
    bl_description = "Open the asset directory in the system's file manager"
    bl_options = {"REGISTER"}

    def execute(self, context):
        resources.open_in_file_manager(resources.get_resource_directory())
        return {"FINISHED"}


class SP_OT_toggle_control_geom(Operator):
    bl_idname = "object.sp_toggle_control_geom"
    bl_label = "SP - Toggle Control Geom"
    bl_options = {"REGISTER", "UNDO"}
    bl_description = "Toggle the control geometry of selected object. The active object determines whether to show or hide"

    def execute(self, context):
        objects = [ob for ob in context.selected_objects]
        first_obj_found = False
        for o in objects:
            for m in o.modifiers:
                if (
                    m.type == "NODES"
                    and m.node_group
                    and m.node_group.name[:5] == "SP - "
                ):
                    for it in m.node_group.interface.items_tree:
                        if (
                            it.name
                            in [
                                "Control Polygon",
                                "Control Geometry",
                                "Control Grid",
                                "Control Edges",
                            ]
                            and it.socket_type == "NodeSocketBool"
                        ):
                            input_id = it.identifier
                            if not first_obj_found:
                                first_obj_found = True
                                toggle_side = not getattr(
                                    m.properties.inputs, input_id
                                ).value
                            getattr(m.properties.inputs, input_id).value = toggle_side
                    m.node_group.interface_update(context)
        return {"FINISHED"}


class SP_OT_select_all(Operator):
    bl_idname = "object.sp_select_all"
    bl_label = "SP - Select All Visible"
    bl_description = "Select all visible SP objects"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objects = [ob for ob in context.visible_objects]
        for o in objects:
            if sp_type_of_object(o) != None:
                o.select_set(True)
        return {"FINISHED"}


class SP_OT_select_visible_curves(Operator):
    bl_idname = "object.sp_select_visible_curves"
    bl_label = "SP - Select Visible Curves"
    bl_description = "Select Visible Curves"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objects = [ob for ob in context.visible_objects]
        for o in objects:
            if sp_type_of_object(o) == SP_obj_type.CURVE:
                o.select_set(True)
        return {"FINISHED"}


class SP_OT_select_visible_surfaces(Operator):
    bl_idname = "object.sp_select_visible_surfaces"
    bl_label = "SP - Select Visible Surfaces"
    bl_description = "Select Visible Surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objects = [ob for ob in context.visible_objects]
        for o in objects:
            if sp_type_of_object(o) in [
                SP_obj_type.PLANE,
                SP_obj_type.CYLINDER,
                SP_obj_type.CONE,
                SP_obj_type.SPHERE,
                SP_obj_type.TORUS,
                SP_obj_type.BEZIER_SURFACE,
                SP_obj_type.BSPLINE_SURFACE,
                SP_obj_type.SURFACE_OF_REVOLUTION,
                SP_obj_type.SURFACE_OF_EXTRUSION,
                SP_obj_type.OTHER_SURFACE,
            ]:
                o.select_set(True)

        return {"FINISHED"}


# class SP_OT_update_modifiers(Operator):
#     bl_idname = "object.sp_update_modifiers"
#     bl_label = "SP - Update Modifiers"
#     bl_options = {"REGISTER", "UNDO"}

#     def execute(self, context):
#         old_new_pairs = {}
#         for node_group in bpy.data.node_groups:
#             if node_group.type == "GEOMETRY" and node_group.name[:5] == "SP - ":
#                 print(node_group.name)
#                 if node_group not in old_new_pairs.keys():
#                     old_new_pairs[node_group] = None
#         print("\n")
#         names = []
#         for p in old_new_pairs.keys():
#             names.append(p.name)
#             print(p.name)

#         new_ng = append_multiple_node_groups(names)

#         # TODO
#         self.report({"INFO"}, "Not Implemented")

#         return {"FINISHED"}


class SP_OT_psychopatch_to_bl_nurbs(Operator):
    bl_idname = "object.sp_psychopatch_to_bl_nurbs"
    bl_label = "SP - Convert Psychopatches to internal NURBS"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        spline_index = -1
        for o in context.selected_objects:
            sp_type = sp_type_of_object(o)
            ob = o.evaluated_get(context.evaluated_depsgraph_get())
            match sp_type:
                case SP_obj_type.BEZIER_SURFACE:
                    u_count = int(ob.data.ge.attributes["CP_count"].data[0].value)
                    v_count = int(ob.data.ge.attributes["CP_count"].data[1].value)
                    cp = read_attribute_by_name(
                        ob, "CP_any_order_surf", u_count * v_count
                    )
                    if spline_index == -1:
                        bpy.ops.surface.primitive_nurbs_surface_surface_add(
                            enter_editmode=True,
                            align="WORLD",
                            location=(0, 0, 0),
                            scale=(1, 1, 1),
                        )
                        bpy.ops.curve.delete(type="VERT")
                    spline_index += 1
                    splines = context.active_object.data.splines
                    for v in range(v_count):
                        spline = splines.new("NURBS")
                        spline.points.add(u_count - 1)
                        spline.use_endpoint_u = True
                        spline.use_endpoint_v = True
                        spline.use_bezier_u = True
                        spline.use_bezier_v = True
                        # set CP of spline
                        for j, p in enumerate(spline.points):
                            p.co = (
                                cp[j + v * u_count][0],
                                cp[j + v * u_count][1],
                                cp[j + v * u_count][2],
                                1,
                            )

                    for s in splines[spline_index : spline_index + v_count]:
                        for p in s.points:
                            p.select = True
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.curve.make_segment()
                    splines[spline_index].order_u = min(u_count, 6)
                    splines[spline_index].order_v = min(v_count, 6)

                case SP_obj_type.BSPLINE_SURFACE:
                    u_count = int(ob.data.ge.attributes["CP_count"].data[0].value)
                    v_count = int(ob.data.ge.attributes["CP_count"].data[1].value)
                    cp = read_attribute_by_name(ob, "CP_nurbs_surf", u_count * v_count)
                    if spline_index == -1:
                        bpy.ops.surface.primitive_nurbs_surface_surface_add(
                            enter_editmode=True,
                            align="WORLD",
                            location=(0, 0, 0),
                            scale=(1, 1, 1),
                        )
                        bpy.ops.curve.delete(type="VERT")
                    spline_index += 1
                    splines = context.active_object.data.splines
                    for v in range(v_count):
                        spline = splines.new("NURBS")
                        spline.points.add(u_count - 1)
                        spline.use_endpoint_u = True
                        spline.use_endpoint_v = True
                        spline.use_bezier_u = False
                        spline.use_bezier_v = False
                        # set CP of spline
                        for j, p in enumerate(spline.points):
                            p.co = (
                                cp[j + v * u_count][0],
                                cp[j + v * u_count][1],
                                cp[j + v * u_count][2],
                                1,
                            )

                    for s in splines[spline_index : spline_index + v_count]:
                        for p in s.points:
                            p.select = True
                    bpy.ops.object.mode_set(mode="EDIT")
                    bpy.ops.curve.make_segment()
                    splines[spline_index].order_u = min(u_count, 6)
                    splines[spline_index].order_v = min(v_count, 6)

                case SP_obj_type.CURVE:
                    cp_count = int(ob.data.ge.attributes["CP_count"].data[0].value)
                    cp = read_attribute_by_name(ob, "CP_any_order_curve", cp_count)
                    if spline_index == -1:
                        bpy.ops.surface.primitive_nurbs_surface_surface_add(
                            enter_editmode=True,
                            align="WORLD",
                            location=(0, 0, 0),
                            scale=(1, 1, 1),
                        )
                        bpy.ops.curve.delete(type="VERT")
                    spline_index += 1
                    spline = context.active_object.data.splines.new("NURBS")
                    spline.points.add(cp_count - 1)
                    spline.use_endpoint_u = True
                    spline.use_endpoint_v = True
                    spline.use_bezier_u = True
                    spline.use_bezier_v = True
                    spline.order_u = min(cp_count, 6)
                    spline.order_v = min(cp_count, 6)

                    # set CP of spline
                    for j, p in enumerate(spline.points):
                        p.co = (cp[j][0], cp[j][1], cp[j][2], 1)

                case _:
                    self.report({"WARNING"}, "Conversion unsupported")

        bpy.ops.object.editmode_toggle()
        return {"FINISHED"}


class SP_OT_bl_nurbs_to_psychopatch(Operator):
    bl_idname = "object.sp_bl_nurbs_to_psychopatch"
    bl_label = "SP - Convert internal NURBS to Psychopatches"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        obj_to_convert = list(context.selected_objects)

        append_multiple_node_groups(
            [
                SP_obj_type.BEZIER_SURFACE.mesher_name,
                SP_obj_type.BSPLINE_SURFACE.mesher_name,
            ]
        )

        new_objects = []
        for o in obj_to_convert:
            if o.type != "SURFACE":
                continue
            for s in o.data.splines:
                u_count = s.point_count_u
                v_count = s.point_count_v

                if s.use_bezier_u and s.use_bezier_v:
                    name = "Bezier Patch"
                    sp_type = SP_obj_type.BEZIER_SURFACE
                    settings = {}
                else:
                    name = "Nurbs Patch"
                    sp_type = SP_obj_type.BSPLINE_SURFACE
                    settings = {
                        "Degree U": s.order_u - 1,
                        "Degree V": s.order_v - 1,
                        "Clamp U": s.use_endpoint_u,
                        "Clamp V": s.use_endpoint_v,
                    }

                # Control grid, SP expects the index to be u_count * v + u
                faces = [
                    (
                        v * u_count + u,
                        (v + 1) * u_count + u,
                        (v + 1) * u_count + 1 + u,
                        v * u_count + 1 + u,
                    )
                    for v in range(v_count - 1)
                    for u in range(u_count - 1)
                ]
                mesh = bpy.data.meshes.new("Grid")
                mesh.from_pydata([Vector(p.co[0:3]) for p in s.points], [], faces)
                mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
                mesh.update()

                # Build the patch the same way SP_OT_add_NURBS_patch does
                obj = bpy.data.objects.new(name, mesh)
                context.collection.objects.link(obj)
                obj.matrix_world = o.matrix_world
                add_modifier_asset(
                    obj,
                    sp_type.mesher_name,
                    {"Control Polygon": False, **settings},
                    pin=True,
                )
                new_objects.append(obj)

        if new_objects:
            bpy.ops.object.select_all(action="DESELECT")
            for obj in new_objects:
                obj.select_set(True)
            context.view_layer.objects.active = new_objects[0]
        return {"FINISHED"}


class SP_OT_toggle_endpoints(Operator):
    """Mark or unmark selected vertices as endpoint depending on the active vertex"""

    bl_idname = "mesh.sp_toggle_endpoints"
    bl_label = "SP - Toggle Endpoints"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        att_name = "Endpoints"
        objs = context.objects_in_mode
        bpy.ops.object.mode_set(mode="OBJECT")
        for o in objs:
            if att_name in o.data.attributes:
                if not toggle_bool_attribute(o, att_name):
                    o.data.attributes.new(name=att_name, type="BOOLEAN", domain="POINT")
                    o.data.update()
                    toggle_bool_attribute(o, att_name)
            else:
                o.data.attributes.new(name=att_name, type="BOOLEAN", domain="POINT")
                o.data.update()
                toggle_bool_attribute(o, att_name)

        bpy.ops.object.mode_set(mode="EDIT")
        return {"FINISHED"}


class SP_OT_select_endpoints(Operator):
    """Select vertices marked as segment ends"""

    bl_idname = "mesh.sp_select_endpoints"
    bl_label = "SP - Select Endpoints"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objects = context.objects_in_mode
        bpy.ops.object.mode_set(mode="OBJECT")
        select_by_attriute("Endpoints", objects)
        bpy.ops.object.mode_set(mode="EDIT")

        return {"FINISHED"}


class SP_OT_set_segment_type(Operator):
    """Mark segment type for selection"""

    bl_idname = "mesh.sp_set_segment_type"
    bl_label = "SP - Set Segment Type"
    bl_options = {"REGISTER", "UNDO"}

    type: bpy.props.EnumProperty(
        name="Type",
        default=0,
        items=[
            ("spline", "Spline", ""),
            ("circle_arc", "Circle Arc", ""),
            ("circle", "Circle", ""),
            ("ellipse_arc", "Ellipse Arc", ""),
            ("ellipse", "Ellipse", ""),
        ],
    )

    def execute(self, context):
        type_index = 0
        match self.type:
            case "spline":
                type_index = 0
            case "circle_arc":
                type_index = 2
            case "circle":
                type_index = 3
            case "ellipse_arc":
                type_index = 4
            case "ellipse":
                type_index = 5

        if not set_segment_type(context, type_index):
            self.report(
                {"WARNING"}, "Select vertices in edit mode to set a segment type"
            )
            return {"CANCELLED"}
        return {"FINISHED"}


class SP_OT_add_trim_contour(Operator):
    bl_idname = "mesh.sp_add_trim_contour"
    bl_label = "SP - Add Trim Contour"
    bl_description = "Add a trim contour to selected patch"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        # set mode
        original_mode = context.mode
        if original_mode == "EDIT_MESH":
            selected_objects = context.objects_in_mode
        else:
            selected_objects = context.selected_objects

        # loop through selection
        for o in selected_objects:
            # check if supported object
            is_patch = False
            if original_mode == "EDIT_MESH":
                bpy.ops.object.mode_set(mode="OBJECT")

            for m in o.modifiers:
                if (
                    m.type == "NODES"
                    and m.node_group
                    and m.node_group.name[:5] == "SP - "
                ):
                    is_patch = True
                    break

            # add contour
            if o.type == "MESH" and is_patch:
                self.add_square_inside_mesh(context, o)

        # Restore the original mode
        if original_mode == "EDIT_MESH":
            original_mode = "EDIT"
        bpy.ops.object.mode_set(mode=original_mode)

        return {"FINISHED"}

    def add_square_inside_mesh(self, context, obj):

        # Ensure the object is active and enter Edit mode
        context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode="EDIT")

        # Create bmesh from the object
        bm = bmesh.from_edit_mesh(obj.data)

        # Create vertices of the square
        verts = [
            bm.verts.new(Vector((0, 0, 0))),
            bm.verts.new(Vector((1, 0, 0))),
            bm.verts.new(Vector((1, 1, 0))),
            bm.verts.new(Vector((0, 1, 0))),
        ]

        # Create edges
        bm.edges.new(verts[0:2])
        bm.edges.new(verts[1:3])
        bm.edges.new(verts[2:])
        bm.edges.new([verts[3], verts[0]])

        # Update the mesh
        bmesh.update_edit_mesh(obj.data)

        # Ensure the new vertices are selected
        for vert in verts:
            vert.select = True

        # Assign to Trim contour groups

        # Switch to object mode to modify vertex groups
        bpy.ops.object.mode_set(mode="OBJECT")

        # Add attributes
        or_bool_attribute(
            obj.data,
            "Trim Contour",
            np.array([None] * (len(obj.data.vertices) - 4) + [True] * 4, dtype=bool),
        )
        or_bool_attribute(
            obj.data,
            "Endpoints",
            np.array([None] * (len(obj.data.vertices) - 4) + [True] * 4, dtype=bool),
        )


class SP_OT_toggle_trim_contour_belonging(Operator):
    bl_idname = "mesh.sp_toggle_trim_contour_belonging"
    bl_label = "SP - Toggle Trim Contour Belonging"
    bl_description = "Toggle selection as part of the patch trim contour"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        att_name = "Trim Contour"
        objs = context.objects_in_mode
        bpy.ops.object.mode_set(mode="OBJECT")
        for o in objs:
            if att_name in o.data.attributes:
                if not toggle_bool_attribute(o, att_name):
                    o.data.attributes.new(name=att_name, type="BOOLEAN", domain="POINT")
                    o.data.update()
            else:
                o.data.attributes.new(name=att_name, type="BOOLEAN", domain="POINT")
                o.data.update()
        bpy.ops.object.mode_set(mode="EDIT")

        return {"FINISHED"}


class SP_OT_select_trim_contour(Operator):
    """Select vertices marked as segment ends"""

    bl_idname = "mesh.sp_select_trim_contour"
    bl_label = "SP - Select Trim Contour"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        objects = context.objects_in_mode
        bpy.ops.object.mode_set(mode="OBJECT")
        select_by_attriute("Trim Contour", objects)
        bpy.ops.object.mode_set(mode="EDIT")

        return {"FINISHED"}


def show_combs(self, context):
    objects = [ob for ob in context.selected_objects]
    for o in objects:
        for m in o.modifiers:
            if (
                m.type == "NODES"
                and m.node_group
                and m.node_group.name[:5] == "SP - "
                and "Combs" in m.node_group.interface.items_tree
            ):
                for it in m.node_group.interface.items_tree["Combs"].interface_items:
                    if (
                        it.name in ["Combs", "U", "V"]
                        and it.socket_type == "NodeSocketBool"
                    ):
                        input_id = it.identifier
                        getattr(m.properties.inputs, input_id).value = self.combs_on
                m.node_group.interface_update(context)
                break


def scale_combs(self, context):
    objects = [ob for ob in context.selected_objects]
    for o in objects:
        for m in o.modifiers:
            if (
                m.type == "NODES"
                and m.node_group
                and m.node_group.name[:5] == "SP - "
                and "Combs" in m.node_group.interface.items_tree
            ):
                for it in m.node_group.interface.items_tree["Combs"].interface_items:
                    if it.name == "Scale" and it.socket_type == "NodeSocketFloat":
                        input_id = it.identifier
                        getattr(m.properties.inputs, input_id).value = self.combs_scale
                m.node_group.interface_update(context)
                break


def set_seg_degree_from_active_prop(self, context):
    set_seg_degree(min(self.active_segment_degree, 20), context)


def set_seg_degree(degree: int, context):
    objs = context.objects_in_mode
    for o in objs:
        # Switch to object mode to modify vertex groups
        bpy.ops.object.mode_set(mode="OBJECT")

        # Ensure "Degree" exists
        if "Degree" not in o.data.attributes:
            o.data.attributes.new(name="Degree", type="INT", domain="POINT")

        # Get existing values
        att = o.data.attributes["Degree"]
        values = [0] * len(o.data.vertices)
        att.data.foreach_get("value", values)

        # Update values
        for i, v in enumerate(o.data.vertices):
            if v.select:
                values[i] = max(degree, 0)
                # To improve one day to change all verts between endpoints

        # Set new
        att.data.foreach_set("value", values)
        bpy.ops.object.mode_set(mode="EDIT")


def set_seg_resolution_from_active_prop(self, context):
    set_seg_resolution(max(self.active_segment_resolution, 1), context)


def set_seg_resolution(resolution: int, context):
    objs = context.objects_in_mode
    for o in objs:
        # Switch to object mode to modify vertex groups
        bpy.ops.object.mode_set(mode="OBJECT")

        # Get global resolution
        o_resolution = 16
        for m in reversed(o.modifiers):
            if m.type == "NODES" and m.node_group and m.node_group.name in MesherName:
                try:
                    u_res = get_modifier_value(m, "Resolution U")
                    v_res = get_modifier_value(m, "Resolution V")
                    o_resolution = math.ceil(math.sqrt(u_res**2 + v_res**2))
                except ValueError:
                    try:
                        o_resolution = get_modifier_value(m, "Resolution")
                    except ValueError:
                        print("Resolution not found")
                break

        # Ensure "Resolution" exists
        if "segment_resolution" not in o.data.attributes:
            att = o.data.attributes.new(
                name="segment_resolution", type="INT", domain="POINT"
            )
            att.data.foreach_set("value", [o_resolution] * len(att.data))
        else:
            att = o.data.attributes["segment_resolution"]

        # Get existing values
        values = [0] * len(o.data.vertices)
        att.data.foreach_get("value", values)

        # Update values
        for i, v in enumerate(o.data.vertices):
            if v.select:
                values[i] = max(resolution, 1)

        # Set new
        att.data.foreach_set("value", values)
        bpy.ops.object.mode_set(mode="EDIT")


def set_vert_weight_from_active_prop(self, context):
    set_vert_weight(self.active_vert_weight, context)


def set_vert_weight(weight: float, context):
    objs = context.objects_in_mode
    for o in objs:
        bpy.ops.object.mode_set(mode="OBJECT")
        p_count = len(o.data.vertices)

        val = [1.0] * p_count
        if "Weight" not in o.data.attributes:
            o.data.attributes.new(name="Weight", type="FLOAT", domain="POINT")
        else:
            o.data.attributes["Weight"].data.foreach_get("value", val)

        for i, v in enumerate(o.data.vertices):
            if v.select:
                val[i] = weight

        o.data.attributes["Weight"].data.foreach_set("value", val)
        bpy.ops.object.mode_set(mode="EDIT")


def scale_analysis(self, context):
    for o in reversed(context.visible_objects):
        if o.type == "MESH":
            for m in o.modifiers:
                if (
                    m.type == "NODES"
                    and m.node_group
                    and m.node_group.name == "SP - Curvature Analysis"
                ):
                    set_modifier_values(m, {"Scale": self.analysis_scale})
                    break
            o.update_tag()


class SP_Selected_Segment(bpy.types.PropertyGroup):

    obj_name: bpy.props.StringProperty(
        name="Object",
        description="Name of the object owning the selected segment",
    )

    segment_id: bpy.props.IntProperty(
        name="Segment",
        description="ID of the selected segment in its object",
    )

    position: bpy.props.FloatVectorProperty(
        name="Position",
        description="World position of the selected segment median point",
        size=3,
    )


class SP_Props_Group(bpy.types.PropertyGroup):

    selected_segments: bpy.props.CollectionProperty(
        name="Selected Segments",
        description="Segments selected with the segment selection tool",
        type=SP_Selected_Segment,
    )

    combs_scale: bpy.props.FloatProperty(
        name="Combs Scale",
        description="Curvature Combs Scale",
        default=0.1,
        min=0,
        update=scale_combs,
        precision=7,
    )

    combs_on: bpy.props.BoolProperty(
        name="Combs on",
        description="Curvature Combs Scale",
        default=False,
        update=show_combs,
    )

    active_segment_degree: bpy.props.IntProperty(
        name="Degree",
        description="Segment Degree. Change it by selecting the first point of the segment (try both ends to know which one is the first)",
        default=3,
        min=0,
        max=10,
        update=set_seg_degree_from_active_prop,
    )

    active_segment_resolution: bpy.props.IntProperty(
        name="Resolution",
        description="Segment Resolution",
        default=16,
        min=1,
        max=2048,
        update=set_seg_resolution_from_active_prop,
    )

    active_vert_weight: bpy.props.FloatProperty(
        name="Weight",
        description="Control point weight of rational spline",
        default=1.0,
        min=0,
        update=set_vert_weight_from_active_prop,
    )

    analysis_scale: bpy.props.FloatProperty(
        name="Scale",
        description="Scale of curvature analysis color range",
        default=1.0,
        min=0,
        update=scale_analysis,
    )

    # Options of the last run, restored when the operator is triggered again
    last_connect_invert: bpy.props.BoolProperty(
        name="Connect Invert",
        description="Invert option of the last Connect",
        default=False,
    )

    last_connect_continuity: bpy.props.EnumProperty(
        name="Connect Continuity",
        description="Continuity option of the last Connect",
        items=CONTINUITY_ITEMS,
        default="G3",
    )

    last_connect_tension: bpy.props.FloatProperty(
        name="Connect Tension",
        description="Tension option of the last Connect",
        default=1.0,
    )

    last_blend_invert: bpy.props.BoolProperty(
        name="Blend Invert",
        description="Invert option of the last Blend Surfaces",
        default=False,
    )

    last_blend_continuity1: bpy.props.EnumProperty(
        name="Blend Continuity 1",
        description="First continuity option of the last Blend Surfaces",
        items=CONTINUITY_ITEMS,
        default="G3",
    )

    last_blend_continuity2: bpy.props.EnumProperty(
        name="Blend Continuity 2",
        description="Second continuity option of the last Blend Surfaces",
        items=CONTINUITY_ITEMS,
        default="G3",
    )

    last_blend_tension1: bpy.props.FloatProperty(
        name="Blend Tension 1",
        description="First tension option of the last Blend Surfaces",
        default=1.0,
    )

    last_blend_tension2: bpy.props.FloatProperty(
        name="Blend Tension 2",
        description="Second tension option of the last Blend Surfaces",
        default=1.0,
    )


class SP_OT_set_segment_degree(Operator):
    bl_idname = "object.sp_set_segment_degree"
    bl_label = "SP - Set Segment Degree"
    bl_options = {"REGISTER", "UNDO"}

    # Properties to store the current value
    degree: bpy.props.IntProperty(
        name="Degree", default=2, description="Degree attribute assigned to selection"
    )

    def modal(self, context, event):
        # Handle scroll wheel events
        if event.type == "WHEELDOWNMOUSE":
            self.degree += 1
            set_seg_degree(self.degree, context)
            context.area.header_text_set(f"Degree: {self.degree}")
            context.view_layer.update()
            return {"RUNNING_MODAL"}

        elif event.type == "WHEELUPMOUSE":
            if self.degree > 0:
                self.degree -= 1
                set_seg_degree(self.degree, context)
                context.area.header_text_set(f"Degree: {self.degree}")
                context.view_layer.update()
                return {"RUNNING_MODAL"}

        # Exit conditions
        elif event.type in {"RIGHTMOUSE", "ESC"}:
            return {"CANCELLED"}

        elif event.type == "LEFTMOUSE":
            return {"FINISHED"}

        # Pass through other events
        return {"PASS_THROUGH"}

    def invoke(self, context, event):
        if context.object is None or context.object.type != "MESH":
            return {"CANCELLED"}

        # Add modal handler
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}


class SP_OT_set_spline(Operator):
    bl_idname = "mesh.sp_set_spline"
    bl_label = "SP - Set Spline"
    bl_options = {"REGISTER", "UNDO"}

    degree: bpy.props.IntProperty(
        name="Degree",
        default=2,
        min=0,
        description="Degree attribute assigned to selection",
    )
    weight: bpy.props.FloatProperty(
        name="Weight",
        default=1.0,
        min=0.0,
        description="Weight attribute assigned to selection",
    )

    def modal(self, context, event):
        # Handle scroll wheel events
        if event.type == "WHEELUPMOUSE":
            self.degree += 1
            set_seg_degree(self.degree, context)
            context.area.header_text_set(f"Degree: {self.degree}")
            context.view_layer.update()
            return {"RUNNING_MODAL"}
        elif event.type == "WHEELDOWNMOUSE":
            if self.degree > 0:
                self.degree -= 1
                set_seg_degree(self.degree, context)
                context.area.header_text_set(f"Degree: {self.degree}")
                context.view_layer.update()
                return {"RUNNING_MODAL"}

        # Exit conditions
        elif event.type in {"RIGHTMOUSE", "ESC"}:
            return {"CANCELLED"}

        elif event.type == "LEFTMOUSE":
            return {"FINISHED"}

        # Pass through other events
        return {"PASS_THROUGH"}

    def invoke(self, context, event):
        if context.object is None or context.object.type != "MESH":
            return {"CANCELLED"}

        set_segment_type(context, 0)
        self.initial_mouse_x = event.mouse_x
        self.initial_mouse_y = event.mouse_y

        # Add modal handler
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        set_seg_degree(self.degree, context)
        set_vert_weight(self.weight, context)
        return {"FINISHED"}


class SP_OT_add_oriented_empty(Operator):
    bl_idname = "object.sp_add_oriented_empty"
    bl_label = "SP - Add Oriented Empty"
    bl_description = "Add oriented empty from 3 vertices"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        if context.mode == "EDIT_MESH":
            obj = context.objects_in_mode[0]
            bm = bmesh.from_edit_mesh(obj.data)

            # Get selected vertices
            selected_verts = [v for v in bm.verts if v.select]

            if len(selected_verts) < 3:
                self.report({"INFO"}, "Select 3 vertices")
                return {"CANCELLED"}

            # Get the first three selected vertices
            v1, v2, v3 = selected_verts[:3]

            # For display later
            longest_length = (
                max(
                    max((v1.co - v2.co).length, (v2.co - v3.co).length),
                    (v3.co - v1.co).length,
                )
            ) / 1.9

            # Calculate the centroid of the triangle
            centroid = (v1.co + v2.co + v3.co) / 3

            # Calculate the normal of the triangle
            normal = (v2.co - v1.co).cross(v3.co - v1.co).normalized()

            # Calculate the rotation matrix to align the empty's Z-axis with the normal
            z_axis = normal
            x_axis = (v2.co - v1.co).normalized()
            y_axis = z_axis.cross(x_axis).normalized()

            rotation_matrix = Matrix((x_axis, y_axis, z_axis)).transposed()

            # Create the empty
            bpy.ops.object.mode_set(mode="OBJECT")
            empty = bpy.data.objects.new("OrientedEmpty", None)
            context.collection.objects.link(empty)

            # Set the empty's location and rotation
            empty.location = centroid
            empty.rotation_mode = "QUATERNION"
            empty.rotation_quaternion = rotation_matrix.to_quaternion()

            # Force update the object's transformation matrices
            context.view_layer.update()
            empty.matrix_world = obj.matrix_world @ empty.matrix_world

            # Empty display
            empty.empty_display_type = "CUBE"
            empty.empty_display_size = longest_length
            empty.scale = Vector((1.0, 1.0, 0.01))

        return {"FINISHED"}


class SP_OT_blend_surfaces(Operator):
    bl_idname = "object.sp_blend_surfaces"
    bl_label = "SP - Blend Surfaces"
    bl_description = "Add a blend surface between the selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    invert: bpy.props.BoolProperty(
        name="Invert",
        default=False,
    )

    continuity1: bpy.props.EnumProperty(
        name="Continuity 1",
        default="G3",
        items=CONTINUITY_ITEMS,
    )

    continuity2: bpy.props.EnumProperty(
        name="Continuity 2",
        default="G3",
        items=CONTINUITY_ITEMS,
    )

    tension1: bpy.props.FloatProperty(
        name="Tension 1",
        default=1.0,
        soft_min=0.0,
        soft_max=10.0,
    )
    tension2: bpy.props.FloatProperty(
        name="Tension 2",
        default=1.0,
        soft_min=0.0,
        soft_max=10.0,
    )

    def execute(self, context):
        restore_last_options(self, context, "last_blend_", BLEND_OPTIONS)

        auto = True
        segment_1 = 0
        segment_2 = 0

        selection = get_selected_segments(context)
        if len(selection) >= 2:
            auto = False
            surf1 = context.scene.objects[selection[0][0]]
            surf2 = context.scene.objects[selection[1][0]]
            segment_1 = selection[0][1]
            segment_2 = selection[1][1]
        elif len(context.selected_objects) >= 2:
            surf1 = context.selected_objects[0]
            surf2 = context.selected_objects[1]
        else:
            return {"CANCELLED"}
        loc = surf1.location / 2 + surf2.location / 2

        mesh = bpy.data.meshes.new("Blend Patch")
        mesh.from_pydata([Vector((0, 0, 0))], [], [])
        blend_surf = bpy.data.objects.new("Blend Patch", mesh)
        blend_surf.location = loc
        context.collection.objects.link(blend_surf)

        blend_ng, meshing_ng = append_multiple_node_groups(
            ["SP - Blend Surfaces", "SP - Bezier Patch Meshing"]
        )

        # Add blend modifier
        add_modifier_asset_from_node_group(
            blend_surf,
            blend_ng,
            {
                "Target 1": surf1,
                "Target 2": surf2,
                "Segment 1": segment_1,
                "Segment 2": segment_2,
                "Auto": auto,
                "Invert": self.invert,
                "Continuity 1": self.continuity1,
                "Continuity 2": self.continuity2,
                "Tension 1": self.tension1,
                "Tension 2": self.tension2,
            },
        )

        # Add meshing modifier
        add_modifier_asset_from_node_group(blend_surf, meshing_ng, {})

        # Save the options for the next shortcut trigger
        save_last_options(self, context, "last_blend_", BLEND_OPTIONS)

        # Clearing the selection here would break the last operator panel
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        col = layout.column()
        col.prop(self, "invert")
        row = col.row()
        row.prop(self, "continuity1", expand=True)
        row = col.row()
        row.prop(self, "continuity2", expand=True)
        col.prop(self, "tension1")
        col.prop(self, "tension2")


class SP_OT_Connect(Operator):
    bl_idname = "object.sp_connect"
    bl_label = "SP - Connect"
    bl_description = "Connects first selected shape to second one"
    bl_options = {"REGISTER", "UNDO"}

    invert: bpy.props.BoolProperty(
        name="Invert",
        default=False,
    )

    continuity: bpy.props.EnumProperty(
        name="Continuity 1",
        default="G3",
        items=CONTINUITY_ITEMS,
    )

    tension: bpy.props.FloatProperty(
        name="Tension 1",
        default=1.0,
        soft_min=0.0,
        soft_max=10.0,
    )

    def execute(self, context):
        restore_last_options(self, context, "last_connect_", CONNECT_OPTIONS)

        # Common
        selection = get_selected_segments(context)

        self_side = 0
        target_segment = 0
        auto = False

        if len(selection) >= 2:
            self_obj = context.scene.objects[selection[0][0]]
            target_obj = context.scene.objects[selection[1][0]]

            self_side = selection[0][1]
            target_segment = selection[1][1]
        elif len(context.selected_objects) >= 2:
            auto = True
            self_obj = context.selected_objects[0]
            target_obj = context.selected_objects[1]
        else:
            return {"CANCELLED"}

        # TODO : Warning at cyclic dependency : do you want to link-duplicate the target and hide the original ?

        # Shape type
        self_type = sp_type_of_object(self_obj)
        target_type = sp_type_of_object(target_obj)

        match self_type:
            case SP_obj_type.BEZIER_SURFACE:
                connect_ng = append_node_group("SP - Connect Bezier Patch")
                add_modifier_asset_from_node_group(
                    self_obj,
                    connect_ng,
                    {
                        "Target": target_obj,
                        "Target Segment": target_segment,
                        "Self Side": self_side,
                        "Auto": auto,
                        "Invert": self.invert,
                        "Continuity": self.continuity,
                        "Tension": self.tension,
                    },
                )
            case SP_obj_type.CURVE:
                if target_type == SP_obj_type.CURVE:
                    connect_ng = append_node_group("SP - Connect Curve")
                    mod = add_modifier_asset_from_node_group(
                        self_obj,
                        connect_ng,
                        {
                            "Target": target_obj,
                            "Target Segment": target_segment,
                            "Auto": auto,
                            "Switch End Target Segment": self.invert,
                            "Switch End": bool(self_side % 2),
                            "Continuity": self.continuity,
                            "Tension": self.tension,
                        },
                    )
                    move_modifier_above_mesher(self_obj, mod)
            case SP_obj_type.PLANE:
                if target_type == SP_obj_type.PLANE:
                    connect_ng = append_node_group("SP - Connect Flat Patch")
                    mod = add_modifier_asset_from_node_group(
                        self_obj,
                        connect_ng,
                        {
                            "Target": target_obj,
                            "Target Segment": target_segment,
                            "Self Segment": self_side,
                            "Auto": auto,
                            "Switch": self.invert,
                        },
                    )
                    move_modifier_above_mesher(self_obj, mod)

                    # Make sure orient is enabled on both patches
                    plane_mesher = SP_obj_type.PLANE.mesher_name
                    change_mod_settings_from_object(
                        self_obj, plane_mesher, {"Orient": True}
                    )
                    change_mod_settings_from_object(
                        target_obj, plane_mesher, {"Orient": True}
                    )

            ## TODO add all cases

        # Save the options for the next shortcut trigger
        save_last_options(self, context, "last_connect_", CONNECT_OPTIONS)

        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        col = layout.column()
        col.prop(self, "invert")
        row = col.row()
        row.prop(self, "continuity", expand=True)
        col.prop(self, "tension")


class SP_OT_flip_normals(Operator):
    bl_idname = "object.sp_flip_normals"
    bl_label = "SP - Flip Normals"
    bl_description = "Flip normals of selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        for o in context.selected_objects:
            flip_node_socket_bool(o, ["Flip Normal", "Flip Normals"], context)
        return {"FINISHED"}


class SP_OT_enable_exact_normals(Operator):
    bl_idname = "object.sp_enable_exact_normals"
    bl_label = "SP - Enable Exact Normals"
    bl_description = "Enable exact normals on selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        for o in reversed(context.selected_objects):
            change_node_socket_value(
                o, True, ["Exact Normals", "Exact Normal"], "NodeSocketBool", context
            )
        return {"FINISHED"}


class SP_OT_toggle_exact_normals(Operator):
    bl_idname = "object.sp_toggle_exact_normals"
    bl_label = "SP - Toggle Exact Normals"
    bl_description = "Toggle exact normals on selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        val = False
        if context.object is not None:
            for m in context.object.modifiers:
                if m.type == "NODES" and m.node_group and m.node_group.name in MESHERS:
                    for socket_name in ("Exact Normals", "Exact Normal"):
                        try:
                            val = get_modifier_value(m, socket_name)
                        except ValueError:
                            continue
                        break
                    else:  # this mesher has neither socket, try the next one
                        continue
                    break
        for o in reversed(context.selected_objects):
            change_node_socket_value(
                o, not val, ["Exact Normals", "Exact Normal"], "NodeSocketBool", context
            )
        return {"FINISHED"}


class SP_OT_disable_exact_normals(Operator):
    bl_idname = "object.sp_disable_exact_normals"
    bl_label = "SP - Disable Exact Normals"
    bl_description = "Disable exact normals on selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        for o in reversed(context.selected_objects):
            change_node_socket_value(
                o, False, ["Exact Normals", "Exact Normal"], "NodeSocketBool", context
            )
        return {"FINISHED"}


class SP_OT_explode_compound(Operator):
    bl_idname = "object.sp_explode_compound"
    bl_label = "SP - Explode Compound"
    bl_description = "Convert selected compounds to individual patches"
    bl_options = {"REGISTER", "UNDO"}

    keep_original: bpy.props.BoolProperty(name="Keep Original", default=True)

    def execute(self, context):
        initial_depsgraph = context.evaluated_depsgraph_get()

        compounds = [
            o
            for o in context.selected_objects
            if sp_type_of_object(o) == SP_obj_type.COMPOUND
        ]

        for o in compounds:
            new_objects = convert_compound_to_patches(
                o, context, initial_depsgraph, resolution=16
            )

            # Create collection
            collection = bpy.data.collections.new(f"{o.name} Exploded")
            context.scene.collection.children.link(collection)

            # Create objects from extracted data
            for o_new in new_objects:
                collection.objects.link(o_new)

            new_objects.clear()

        if not self.keep_original and compounds:
            bpy.ops.object.select_all(action="DESELECT")
            for o in compounds:
                o.select_set(True)
            bpy.ops.object.delete(use_global=False)

        return {"FINISHED"}


class SP_OT_mesh_to_compound(Operator):
    bl_idname = "object.sp_mesh_to_compound"
    bl_label = "SP - Mesh to Compound"
    bl_description = (
        "Convert selected mesh objects to SP compounds. Each polygon becomes a patch."
    )
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        for o in context.selected_objects:
            if o.type == "MESH" and sp_type_of_object(o) is SP_obj_type.INVALID:
                add_modifier_asset(o, "SP - Poly to Compound", {}, append=True)
                add_modifier_asset(
                    o, "SP - Compound Meshing", {}, pin=True, append=True
                )
        return {"FINISHED"}

    def invoke(self, context, event):
        for o in context.selected_objects:
            if o.type == "MESH" and sp_type_of_object(o) is SP_obj_type.INVALID:
                ob = o.evaluated_get(context.evaluated_depsgraph_get())
                if len(ob.data.polygons) > 5000:
                    return context.window_manager.invoke_props_dialog(self)
        return self.execute(context)

    def draw(self, context):
        layout = self.layout
        layout.label(text="More than 5000 polygons will each become an SP patch.")
        layout.label(text="Proceed anyway ?")


class SP_OT_add_curvature_analysis(Operator):
    bl_idname = "object.sp_add_curvature_analysis"
    bl_label = "SP - Add Curvature Analysis"
    bl_description = "Add curvature analysis modifier to selected surfaces"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        for o in context.selected_objects:
            if o.type == "MESH":

                # Check if SP surface
                sp_surf = False
                for m in o.modifiers:
                    if m.node_group.name in [
                        SP_obj_type.BSPLINE_SURFACE.mesher_name,
                        SP_obj_type.BEZIER_SURFACE.mesher_name,
                    ]:
                        sp_surf = True
                        break
                if not sp_surf:
                    continue

                # Add modifier
                add_modifier_asset(
                    o,
                    "SP - Curvature Analysis",
                    {"Scale": context.scene.sp_properties.analysis_scale},
                    append=True,
                    pin=True,
                    render=False,
                    force_last=True,
                )

                # Add color attribute
                if "Color" not in o.data.color_attributes:
                    o.data.color_attributes.new(
                        name="Color",
                        type="BYTE_COLOR",  # or 'FLOAT_COLOR'
                        domain="POINT",  # or 'CORNER'
                    )

        bpy.context.space_data.shading.color_type = "VERTEX"

        return {"FINISHED"}


class SP_OT_scale_analysis(Operator):
    bl_idname = "object.sp_scale_analysis"
    bl_label = "SP - Scale Curvature Analysis"
    bl_description = "Scale curvature analysis color range of visible surfaces"
    bl_options = {"REGISTER", "UNDO"}

    scale: bpy.props.FloatProperty(name="Scale", default=1.0)

    def execute(self, context):
        sp_properties = context.scene.sp_properties
        sp_properties.analysis_scale = self.scale
        scale_analysis(sp_properties, context)
        return {"FINISHED"}


class SP_OT_add_matcaps(Operator):
    bl_idname = "wm.sp_add_matcaps"
    bl_label = "SP - Add Matcaps"
    bl_description = "Add Psycho Matcaps"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        try:
            return not context.preferences.addons[ADDON_PREF_KEY].preferences.matcaps
        except KeyError:
            return False

    def execute(self, context):
        # Call the operator with proper parameters
        bpy.ops.preferences.studiolight_install(
            files=[
                {"name": "SP matcap horizontal pixel-perfect-lines-3.png"},
                {"name": "SP matcap horizontal shinny3.png"},
            ],
            directory=str(resources.get_assets_path()),
            type="MATCAP",
        )
        try:
            context.preferences.addons[ADDON_PREF_KEY].preferences.matcaps = True
        except KeyError:
            pass
        return {"FINISHED"}


class SP_OT_remove_matcaps(Operator):
    bl_idname = "wm.sp_remove_matcaps"
    bl_label = "SP - Remove Matcaps"
    bl_description = "Remove Psycho Matcaps"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        try:
            return context.preferences.addons[ADDON_PREF_KEY].preferences.matcaps
        except KeyError:
            return False

    def execute(self, context):
        matcap_names = [
            "SP matcap horizontal pixel-perfect-lines-3.png",
            "SP matcap horizontal shinny3.png",
        ]

        # indices to remove
        indices_to_remove = [
            i
            for i, m in enumerate(context.preferences.studio_lights)
            if m.name in matcap_names
        ]

        # Remove from the end, so remaining indices stay valid
        for index in sorted(indices_to_remove, reverse=True):
            bpy.ops.preferences.studiolight_uninstall(index=index)

        try:
            context.preferences.addons[ADDON_PREF_KEY].preferences.matcaps = False
        except KeyError:
            pass
        return {"FINISHED"}


class SP_OT_extract_segment(Operator):
    bl_idname = "object.sp_extract_segment"
    bl_label = "SP - Extract Segment"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        selection = get_selected_segments(context)
        if len(selection) == 0:
            return {"CANCELLED"}

        bpy.ops.object.select_all(action="DESELECT")

        copy_ng, meshing_ng = append_multiple_node_groups(
            ["SP - Copy Geometry", SP_obj_type.CURVE.mesher_name]
        )

        for segment in selection:
            # Get target info
            target_obj = context.scene.objects[segment[0]]
            seg_id = segment[1]

            # Create the object
            mesh = bpy.data.meshes.new("Blend Patch")
            mesh.from_pydata([Vector((0, 0, 0))], [], [])
            extracted_segment_object = bpy.data.objects.new("Extracted Segment", mesh)
            extracted_segment_object.location = Vector(segment[2])
            context.collection.objects.link(extracted_segment_object)

            add_modifier_asset_from_node_group(
                extracted_segment_object,
                copy_ng,
                {
                    "Target": target_obj,
                    "Target Shape": "Segment",
                    "Auto": False,
                    "Target Segment": seg_id,
                },
            )
            add_modifier_asset_from_node_group(
                extracted_segment_object,
                meshing_ng,
                {"Combs": True, "Resolution": 32},
                pin=True,
            )
            extracted_segment_object.select_set(True)

        context.view_layer.objects.active = extracted_segment_object
        return {"FINISHED"}


class SP_OT_add_isoparam(Operator):
    bl_idname = "object.sp_add_isoparam"
    bl_label = "SP - Add Isoparametric Curve"
    bl_options = {"REGISTER", "UNDO"}

    direction: bpy.props.EnumProperty(
        name="Direction",
        default="U",
        items=[
            ("U", "U", "U Direction"),
            ("V", "V", "V Direction"),
        ],
    )

    parameter: bpy.props.FloatProperty(
        name="Parameter",
        default=0.5,
        soft_min=0.0,
        soft_max=1.0,
        precision=5,
    )

    iso_obj: None
    iso_obj_name: None

    x: None
    iso_mod: None

    def invoke(self, context, event):
        if len(context.selected_objects) == 0:
            return {"CANCELLED"}

        patch_obj = context.object
        if sp_type_of_object(patch_obj) not in [
            SP_obj_type.BEZIER_SURFACE,
            SP_obj_type.BSPLINE_SURFACE,
        ]:
            return {"CANCELLED"}

        self.x = event.mouse_x

        iso_ng, meshing_ng = append_multiple_node_groups(
            ["SP - Isoparametric Curve", SP_obj_type.CURVE.mesher_name]
        )

        # Create the object
        mesh = bpy.data.meshes.new("Isoparametric Curve")
        mesh.from_pydata([Vector((0, 0, 0))], [], [])
        iso_obj = bpy.data.objects.new("Isoparametric Curve", mesh)
        iso_obj.location = patch_obj.location
        context.collection.objects.link(iso_obj)

        self.iso_mod = add_modifier_asset_from_node_group(
            iso_obj,
            iso_ng,
            {
                "Target Patch": patch_obj,
                "Direction": self.direction,
                "Parameter": self.parameter,
            },
        )
        add_modifier_asset_from_node_group(
            iso_obj,
            meshing_ng,
            {"Combs": True, "Resolution": 32},
            pin=True,
        )

        self.iso_obj = iso_obj
        self.iso_obj_name = iso_obj.name
        context.window_manager.modal_handler_add(self)
        return {"RUNNING_MODAL"}

    def modal(self, context, event):
        if self.iso_obj_name not in bpy.data.objects:
            return {"CANCELLED"}

        if event.type == "MOUSEMOVE":
            val = 0.5 + (event.mouse_x - self.x) / 500
            if event.ctrl:
                self.parameter = int(val * 10) / 10
            else:
                self.parameter = val
            set_modifier_values(self.iso_mod, {"Parameter": self.parameter})
            if context.area:
                context.area.header_text_set(f"Parameter: {self.parameter:10.4f}")
            self.iso_obj.update_tag()
            context.view_layer.update()

        if event.type == "MIDDLEMOUSE" and event.value == "PRESS":
            if self.direction == "U":
                self.direction = "V"
            else:
                self.direction = "U"

            set_modifier_values(self.iso_mod, {"Direction": self.direction})
            if context.area:
                context.area.header_text_set(f"Direction: {self.direction}")
                self.iso_obj.update_tag()
                context.view_layer.update()
            return {"RUNNING_MODAL"}

        # Exit conditions
        elif event.type in {"RIGHTMOUSE", "ESC"}:
            if context.area:
                context.area.header_text_set(None)
            bpy.data.objects.remove(self.iso_obj, do_unlink=True)
            return {"CANCELLED"}

        elif event.type == "LEFTMOUSE":
            if context.area:
                context.area.header_text_set(None)
            return {"FINISHED"}

        return {"PASS_THROUGH"}


def get_available_fill_methods(self, context):
    select_len = len(get_selected_segments(context))
    items = [
        ("flat", "Flat", "", 1),
        ("fit", "Fit", "Fit and trim a Bezier patch to selected segments", 2),
    ]
    if select_len == 4:
        items.insert(0, ("square", "Square", "Fill with a non-trimmed Coon patch", 0))
    return items


class SP_OT_fill(Operator):
    bl_idname = "object.sp_fill"
    bl_label = "SP - Fill"
    bl_options = {"REGISTER", "UNDO"}

    method: bpy.props.EnumProperty(
        name="Method",
        items=get_available_fill_methods,
        default=0,
    )

    def execute(self, context):
        self.selection = get_selected_segments(context)
        fill_object = None
        match len(self.selection):
            case 4:
                match self.method:
                    case "square":
                        fill_object = square_fill(context, self.selection)
                    case "flat":
                        fill_object = segments_to_wire(
                            context, self.selection, SP_obj_type.PLANE.mesher_name
                        )
                    case "fit":
                        fill_object = fit_fill(context, self.selection)
            case 0:
                self.report({"INFO"}, "Select segments")
                return {"CANCELLED"}
            case _:
                match self.method:
                    case "flat":
                        fill_object = segments_to_wire(
                            context, self.selection, SP_obj_type.PLANE.mesher_name
                        )
                    case "fit":
                        fill_object = fit_fill(context, self.selection)

        if fill_object is None:
            return {"CANCELLED"}

        context.view_layer.objects.active = fill_object
        return {"FINISHED"}

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        col = layout.column()
        row = col.row()
        row.prop(self, "method", expand=True)


class SP_OT_loft(Operator):
    bl_idname = "object.sp_loft"
    bl_label = "SP - Loft"
    bl_options = {"REGISTER", "UNDO"}

    method: bpy.props.EnumProperty(
        name="Method",
        default="Chordal",
        items=[
            ("Even", "Even", "Segments are placed evenly in parametric space"),
            ("Chordal", "Chordal", "Parametrization adapts to edges distance"),
        ],
    )

    def draw(self, context):
        layout = self.layout
        layout.use_property_split = True
        layout.use_property_decorate = False

        col = layout.column()
        row = col.row()
        row.prop(self, "method", expand=True)

    def invoke(self, context, event):
        selection = get_selected_segments(context)
        self.obj_loc = selection_mean_point(selection).copy()
        self.s_list = selection[:8]

        if len(self.s_list) < 2:
            self.report({"INFO"}, "Select at least 2 segments")
            return {"CANCELLED"}
        if len(self.s_list) > 8:
            self.report({"WARNING"}, "Maximum 8 segments supported. Rest is ignored")

        return self.execute(context)

    def execute(self, context):

        loft_ng, meshing_ng = append_multiple_node_groups(
            ["SP - Loft", SP_obj_type.BEZIER_SURFACE.mesher_name]
        )

        # Create the patch
        mesh = bpy.data.meshes.new("Loft Patch")
        mesh.from_pydata([], [], [])
        loft_object = bpy.data.objects.new("Loft Patch", mesh)
        loft_object.location = self.obj_loc
        context.collection.objects.link(loft_object)

        add_modifier_asset_from_node_group(
            loft_object,
            loft_ng,
            {"Method": self.method}
            | {
                "Target " + str(i + 1): context.scene.objects[s[0]]
                for i, s in enumerate(self.s_list)
            }
            | {"Segment " + str(i + 1): s[1] for i, s in enumerate(self.s_list)},
        )
        add_modifier_asset_from_node_group(
            loft_object,
            meshing_ng,
            {},
            pin=True,
        )
        loft_object.select_set(True)
        context.view_layer.objects.active = loft_object
        clear_selected_segments(context)
        return {"FINISHED"}


class SP_OT_SegmentsToWire(Operator):
    bl_idname = "object.sp_segments_to_wire"
    bl_label = "SP - Segments to Wire"
    bl_options = {"REGISTER", "UNDO"}

    mesher: bpy.props.EnumProperty(
        name="Shape Type",
        items=[
            (SP_obj_type.CURVE.mesher_name, "Curve", "", 1),
            (SP_obj_type.PLANE.mesher_name, "Flat Patch", "", 2),
        ],
    )

    def execute(self, context):
        selection = get_selected_segments(context)
        if len(selection) == 0:
            return {"CANCELLED"}
        segments_to_wire(context, selection, self.mesher)
        return {"FINISHED"}

    # TODO class SP_OT_CopyGeometry():
    # - Options with letters là


classes = [
    SP_OT_add_curvature_analysis,
    SP_OT_add_isoparam,
    SP_OT_add_matcaps,
    SP_OT_add_oriented_empty,
    SP_OT_add_trim_contour,
    SP_OT_bl_nurbs_to_psychopatch,
    SP_OT_blend_surfaces,
    SP_OT_Connect,
    SP_OT_copy_resources,
    SP_OT_explode_compound,
    SP_OT_extract_segment,
    SP_OT_fill,
    SP_OT_flip_normals,
    SP_OT_loft,
    SP_OT_open_resource_directory,
    SP_OT_psychopatch_to_bl_nurbs,
    SP_OT_remove_matcaps,
    SP_OT_scale_analysis,
    SP_OT_select_all,
    SP_OT_select_endpoints,
    SP_OT_select_trim_contour,
    SP_OT_select_visible_curves,
    SP_OT_select_visible_surfaces,
    SP_OT_set_segment_degree,
    SP_OT_set_segment_type,
    SP_OT_set_spline,
    SP_OT_toggle_control_geom,
    SP_OT_toggle_exact_normals,
    SP_OT_toggle_endpoints,
    SP_OT_toggle_trim_contour_belonging,
    # SP_OT_update_modifiers,
    SP_Selected_Segment,
    SP_Props_Group,
    SP_OT_disable_exact_normals,
    SP_OT_enable_exact_normals,
    SP_OT_mesh_to_compound,
    SP_OT_SegmentsToWire,
]


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.sp_properties = bpy.props.PointerProperty(type=SP_Props_Group)


def unregister():
    del bpy.types.Scene.sp_properties
    for c in classes[::-1]:
        bpy.utils.unregister_class(c)
