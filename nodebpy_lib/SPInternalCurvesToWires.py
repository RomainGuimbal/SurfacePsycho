from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInternalCatmullRomToWire import SPInternalCatmullRomToWire
from nodebpy_lib.SPInternalCubicBeziersToWire import SPInternalCubicBeziersToWire
from nodebpy_lib.SPInternalNURBSCurveToSegment import SPInternalNURBSCurveToSegment
from nodebpy_lib.utils.SPInternalPolylineToWire import SPInternalPolylineToWire


class SPInternalCurvesToWires(CustomGeometryGroup):
    _name = "SP - Internal Curves to Wires"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_internal_curves_to_wires", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        for_each = g.ForEachGeometryElementZone.curve(geometry=geometry)
        type = for_each.items.integer(g.NamedAttribute.integer("curve_type").o.attribute, "type")
        knot_mode = for_each.items.integer(g.NamedAttribute.integer("knots_mode").o.attribute, "Knot mode")
        degree = for_each.items.integer((g.NamedAttribute.integer("nurbs_order").o.attribute - 1).props(hide=True), "Degree")
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        sp_internal_nurbs_curve_to_segment = SPInternalNURBSCurveToSegment(Input=for_each.input.o.element, **{"Knot mode": knot_mode.output}, Degree=degree.output).props(width=280.0)
        index_switch = g.IndexSwitch.geometry(type.output, (SPInternalCatmullRomToWire(Curve=for_each.input.o.element).props(width=280.0), SPInternalPolylineToWire(Curve=for_each.input.o.element).props(width=270.32), SPInternalCubicBeziersToWire(Curve=for_each.input.o.element).props(width=280.0), sp_internal_nurbs_curve_to_segment))
        index_switch >> geometry_2.input

        geometry_2.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (709.45, 260.1), None, (("Degree", "Integer Math", "Value"), ("Geometry", "Group Input", "Geometry"), ("Knot mode", "Named Attribute", "Attribute"), ("type", "Named Attribute.002", "Attribute"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1626.25, 246.81), None, (("Geometry", "Index Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (271.77, 190.85), None, ()),
            "Group Output": ("NodeGroupOutput", (1941.75, 178.29), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.001": ("GeometryNodeGroup", (1021.84, -7.5), None, (("Curve", "For Each Geometry Element Input", "Element"), )),
            "Group.002": ("GeometryNodeGroup", (1021.84, -122.69), None, (("Degree", "For Each Geometry Element Input", "Degree"), ("Input", "For Each Geometry Element Input", "Element"), ("Knot mode", "For Each Geometry Element Input", "Knot mode"), )),
            "Group.003": ("GeometryNodeGroup", (1023.7, 101.64), None, (("Curve", "For Each Geometry Element Input", "Element"), )),
            "Group.004": ("GeometryNodeGroup", (1017.66, 215.94), None, (("Curve", "For Each Geometry Element Input", "Element"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1421.04, 188.29), None, (("0", "Group.004", "Wire"), ("1", "Group.003", "Geometry"), ("2", "Group.001", "Wire"), ("3", "Group.002", "Geometry"), ("Index", "For Each Geometry Element Input", "type"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (484.72, -197.06), None, (("Value", "Named Attribute.001", "Attribute"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (486.72, -54.05), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (479.96, -224.06), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (482.59, 108.7), None, ()),
        }