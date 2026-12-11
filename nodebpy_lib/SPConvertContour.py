from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertContourToNURBS import SPConvertContourToNURBS
from nodebpy_lib.SPNormalizeNURBSPatchKnots import SPNormalizeNURBSPatchKnots
from nodebpy_lib.utils.SPFitContourToUVContour import SPFitContourToUVContour


class SPConvertContour(CustomGeometryGroup):
    _name = "SP - Convert Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_convert_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        conversion = tree.inputs.menu("Conversion", "Fit to UV", optional_label=True)
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", True, structure_type="SINGLE", force_non_field=True)
        clamped_v = tree.inputs.boolean("Clamped V", True, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(conversion, {"Fit to UV": 0, "To Normalized Knot": 1, "To NURBS": 2, "To Rational Beziers": 3}).props(width=172.35)
        _reroute = g.Reroute().props(label="To non rational bsplines", width=19.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=menu_switch.o.to_normalized_knot).props(width=19.0)
            sp_normalize_nurbs_patch_knots = SPNormalizeNURBSPatchKnots(Geometry=geometry, **{"Degree U": reroute_1.o.output.switch.integer(true=degree_u).props(hide=True), "Degree V": reroute_1.o.output.switch.integer(true=degree_v).props(hide=True), "Clamped U": reroute_1.o.output.switch.boolean(true=clamped_u).props(hide=True), "Clamped V": reroute_1.o.output.switch.boolean(true=clamped_v).props(hide=True), "Cyclic U": reroute_1.o.output.switch.boolean(true=cyclic_u).props(hide=True), "Cyclic V": reroute_1.o.output.switch.boolean(true=cyclic_v).props(hide=True)}).props(width=267.95)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        reroute_2 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        reroute_3 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        sp_convert_contour_to_nurbs = SPConvertContourToNURBS(Geometry=reroute_3, **{"As Beziers": menu_switch.o.to_rational_beziers}).props(width=284.77)
        join_geometry = g.JoinGeometry((reroute_2, SPFitContourToUVContour(Geometry=reroute_3).props(width=267.95)))
        join_geometry_1 = g.JoinGeometry((sp_convert_contour_to_nurbs, reroute_2))
        (
            g.IndexSwitch.geometry(menu_switch.o.output, (join_geometry, sp_normalize_nurbs_patch_knots, join_geometry_1, join_geometry_1))
            >> geometry_1
        )
        _warning = g.Warning.warning(menu_switch.o.fit_to_uv | menu_switch.o.to_normalized_knot, "Circles and Ellipses may not be well preserved").props(width=242.41)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (78.21, 206.03), None, (("Boolean", "Menu Switch", "Fit to UV"), ("Boolean#1", "Menu Switch", "To Normalized Knot"), )),
            "Frame": ("NodeFrame", (381.71, -23.29), None, ()),
            "Group": ("GeometryNodeGroup", (733.66, 341.22), None, (("Geometry", "Reroute.006", "Output"), )),
            "Group Input": ("NodeGroupInput", (29.99, -148.03), "Frame", ()),
            "Group Output": ("NodeGroupOutput", (1985.57, 64.51), None, (("Geometry", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (563.81, -30.18), "Frame", (("Clamped U", "Switch.002", "Output"), ("Clamped V", "Switch.003", "Output"), ("Cyclic U", "Switch.004", "Output"), ("Cyclic V", "Switch.005", "Output"), ("Degree U", "Switch", "Output"), ("Degree V", "Switch.001", "Output"), ("Geometry", "Group Input.001", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (413.74, -479.79), None, (("As Beziers", "Menu Switch", "To Rational Beziers"), ("Geometry", "Reroute.006", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1809.05, 96.09), None, (("0", "Join Geometry", "Geometry"), ("1", "Group.001", "Geometry"), ("2", "Join Geometry.001", "Geometry"), ("3", "Join Geometry.001", "Geometry"), ("Index", "Menu Switch", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1560.26, 336.91), None, (("Geometry", "Group", "Geometry"), ("Geometry", "Reroute", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1560.26, -284.3), None, (("Geometry", "Group.002", "Geometry"), ("Geometry", "Reroute", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-461.87, -14.25), None, (("Menu", "Group Input.001", "Conversion"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-737.86, 541.53), None, ()),
            "Reroute": ("NodeReroute", (1267.79, 462.2), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.002": ("NodeReroute", (-394.21, -243.56), None, ()),
            "Reroute.004": ("NodeReroute", (212.58, -116.83), "Frame", (("Input", "Menu Switch", "To Normalized Knot"), )),
            "Reroute.006": ("NodeReroute", (-185.64, 278.12), None, (("Input", "Separate Geometry", "Selection"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-546.01, 558.45), None, (("Geometry", "Group Input.001", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (309.11, -124.09), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Degree U"), )),
            "Switch.001": ("GeometryNodeSwitch", (309.11, -168.05), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Degree V"), )),
            "Switch.002": ("GeometryNodeSwitch", (309.11, -212.0), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Clamped U"), )),
            "Switch.003": ("GeometryNodeSwitch", (309.11, -255.96), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Clamped V"), )),
            "Switch.004": ("GeometryNodeSwitch", (309.11, -299.91), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Cyclic U"), )),
            "Switch.005": ("GeometryNodeSwitch", (309.11, -343.87), "Frame", (("Switch", "Reroute.004", "Output"), ("True", "Group Input", "Cyclic V"), )),
            "Warning": ("GeometryNodeWarning", (252.38, 201.39), None, (("Show", "Boolean Math", "Boolean"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-1118.11, 38.56),
                "parent": None,
                "links": [
                    ("Conversion", "Menu Switch", "Menu"),
                    ("Geometry", "Group.001", "Geometry"),
                    ("Geometry", "Separate Geometry", "Geometry"),
                ],
            },
        ]