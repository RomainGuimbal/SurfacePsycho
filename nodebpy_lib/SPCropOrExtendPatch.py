from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropNURBSPatch import SPCropNURBSPatch
from nodebpy_lib.SPCropOrExtendBezierPatchIntern import SPCropOrExtendBezierPatchIntern


class SPCropOrExtendPatch(CustomGeometryGroup):
    _name = "SP - Crop or Extend Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_crop_or_extend_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        patch_type = tree.inputs.menu("Patch Type", "Bezier", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=20, structure_type="SINGLE", force_non_field=True)
        u_start = tree.inputs.float("U Start", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        u_end = tree.inputs.float("U End", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v_start = tree.inputs.float("V Start", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v_end = tree.inputs.float("V End", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.boolean(patch_type, {"Bezier": False, "NURBS": True})
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").o.attribute)
        reroute = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        sp_crop_or_extend_bezier_patch_intern = SPCropOrExtendBezierPatchIntern(Grid=reroute, **{"U Start": u_end, "U End": u_start, "V Start": v_start, "V End": v_end}).props(width=262.76)
        sp_crop_nurbs_patch = SPCropNURBSPatch(Geometry=reroute, **{"Degree U": menu_switch.o.bezier.switch.integer(degree_u).props(hide=True), "Degree V": menu_switch.o.bezier.switch.integer(degree_v).props(hide=True), "U Start": u_start, "U End": u_end, "V Start": v_start, "V End": v_end, "Auto Knot Method": menu_switch.o.bezier.switch.menu(auto_knot_method, "Uniform").props(hide=True)}).props(width=300.81)
        switch = menu_switch.o.output.switch.geometry(sp_crop_or_extend_bezier_patch_intern, sp_crop_nurbs_patch)
        join_geometry = g.JoinGeometry((switch, separate_geometry.o.selection))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1362.38, 21.11), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1136.95, -64.51), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Switch", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-7.91, 271.09), None, (("Menu", "Group Input", "Patch Type"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-122.05, -41.23), None, ()),
            "Reroute": ("NodeReroute", (315.46, -232.45), None, (("Input", "Separate Geometry", "Inverted"), )),
            "SP - Reorder Curve Index": ("GeometryNodeGroup", (439.64, -201.98), None, (("Auto Knot Method", "Switch.003", "Output"), ("Degree U", "Switch.001", "Output"), ("Degree V", "Switch.002", "Output"), ("Geometry", "Reroute", "Output"), ("U End", "Group Input", "U End"), ("U Start", "Group Input", "U Start"), ("V End", "Group Input", "V End"), ("V Start", "Group Input", "V Start"), )),
            "SP - Reorder Curve Index.001": ("GeometryNodeGroup", (458.47, 36.57), None, (("Grid", "Reroute", "Output"), ("U End", "Group Input", "U Start"), ("U Start", "Group Input", "U End"), ("V End", "Group Input", "V End"), ("V Start", "Group Input", "V Start"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (75.03, -67.45), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (934.19, 78.9), None, (("False", "SP - Reorder Curve Index.001", "Grid"), ("Switch", "Menu Switch", "Output"), ("True", "SP - Reorder Curve Index", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (226.28, 63.81), None, (("False", "Group Input", "Degree U"), ("Switch", "Menu Switch", "Bezier"), )),
            "Switch.002": ("GeometryNodeSwitch", (219.75, 19.94), None, (("False", "Group Input", "Degree V"), ("Switch", "Menu Switch", "Bezier"), )),
            "Switch.003": ("GeometryNodeSwitch", (145.84, -404.29), None, (("False", "Group Input", "Auto Knot Method"), ("Switch", "Menu Switch", "Bezier"), )),
        }