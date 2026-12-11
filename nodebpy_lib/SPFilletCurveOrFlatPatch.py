from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFilletContourIntern import SPFilletContourIntern
from nodebpy_lib.SPPassTrough import SPPassTrough


class SPFilletCurveOrFlatPatch(CustomGeometryGroup):
    _name = "SP - Fillet Curve or FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_fillet_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        method = tree.inputs.menu("Method", "Distance (Fast)", optional_label=True)
        fillet = tree.inputs.float("Fillet", 0.1, min_value=0.0, max_value=2.0, subtype="FACTOR")
        continuity_level = tree.inputs.menu("Continuity Level", "G3", expanded=True, optional_label=True)
        tension_offset = tree.inputs.float("Tension Offset", 0.0, min_value=-10_000.0, max_value=10_000.0)
        with tree.inputs.panel("Influence"):
            method_1 = tree.inputs.menu("Method", "Bevel Weight", optional_label=True)
            custom_attribute = tree.inputs.float("Custom Attribute", 1.0, min_value=0.0, max_value=1.0, hide_value=True, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        _linear_gizmo = g.LinearGizmo(value=(fillet,), direction=(-1.0, 1.0, 0.0), draw_style="BOX")
        menu_switch = g.MenuSwitch.integer(continuity_level, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(hide=True)
        with g.Frame():
            named_attribute = g.NamedAttribute.float("bevel_weight_vert")
            attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=named_attribute.o.attribute).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            switch = (attribute_statistic.o.sum > 0.0).switch.float(custom_attribute, named_attribute.o.attribute)
        with g.Frame():
            reroute = g.Reroute(input=geometry).props(width=19.0)
            sample_index = g.SampleIndex.point.boolean(reroute, g.NamedAttribute.float("CP_planar").o.exists).props(hide=True)
            sample_index_1 = g.SampleIndex.point.boolean(reroute, g.NamedAttribute.float("CP_curve").o.exists).props(hide=True)
            boolean_math = sample_index.o.value | sample_index_1
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        switch_1 = g.MenuSwitch.boolean(method_1, {"Bevel Weight": True, "Custom Atrribute": False}).o.output.switch.float(custom_attribute, switch)
        sp_fillet_contour_intern = SPFilletContourIntern(Fillet=fillet, **{"Continuity level": menu_switch.o.output, "Tension Offset": tension_offset}, Influence=switch_1, _named_links=[("Input", geometry), ("Input", method)]).props(width=309.38)
        (
            boolean_math.switch.geometry(SPPassTrough(Geom=sp_fillet_contour_intern, All=reroute_1).props(width=236.83), reroute_1)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (204.46, -29.99), "Frame", (("Attribute", "Named Attribute", "Attribute"), ("Geometry", "Group Input", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (388.71, -132.93), "Frame.001", (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (374.51, -30.88), "Frame", (("A", "Attribute Statistic", "Sum"), )),
            "Frame": ("NodeFrame", (-514.59, -1066.76), None, ()),
            "Frame.001": ("NodeFrame", (754.94, -1.59), None, ()),
            "Group": ("GeometryNodeGroup", (465.33, -491.07), None, (("Continuity level", "Menu Switch.001", "Output"), ("Fillet", "Group Input", "Fillet"), ("Influence", "Switch.001", "Output"), ("Input", "Group Input", "Geometry"), ("Input#1", "Group Input", "Method"), ("Tension Offset", "Group Input", "Tension Offset"), )),
            "Group Input": ("NodeGroupInput", (-594.83, -677.81), None, ()),
            "Group Output": ("NodeGroupOutput", (1582.55, -610.93), None, (("Geometry", "Switch.002", "Output"), )),
            "Group.027": ("GeometryNodeGroup", (1032.25, -481.07), None, (("All", "Reroute.001", "Output"), ("Geom", "Group", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (-28.06, -141.11), None, (("Value", "Group Input", "Fillet"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-3.82, -837.02), None, (("Menu", "Group Input", "Method#1"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (210.95, -768.75), None, (("Menu", "Group Input", "Continuity Level"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.05, -51.89), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.22, -30.25), "Frame.001", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (33.95, -165.91), "Frame.001", ()),
            "Reroute": ("NodeReroute", (180.15, -148.03), "Frame.001", (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (923.96, -712.75), None, (("Input", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (226.16, -112.97), "Frame.001", (("Geometry", "Reroute", "Output"), ("Value", "Named Attribute.001", "Exists"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (214.35, -157.4), "Frame.001", (("Geometry", "Reroute", "Output"), ("Value", "Named Attribute.002", "Exists"), )),
            "Switch": ("GeometryNodeSwitch", (544.27, -38.46), "Frame", (("False", "Group Input", "Custom Attribute"), ("Switch", "Compare", "Result"), ("True", "Named Attribute", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (242.76, -897.06), None, (("False", "Group Input", "Custom Attribute"), ("Switch", "Menu Switch", "Output"), ("True", "Switch", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (1390.7, -598.64), None, (("False", "Group.027", "Geom"), ("Switch", "Boolean Math", "Boolean"), ("True", "Reroute.001", "Output"), )),
        }