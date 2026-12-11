from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPTrimBezierSegment import SPTrimBezierSegment
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight
from nodebpy_lib.utils.knot_and_param.SPParamterForSequencialTrims import SPParamterForSequencialTrims


class SPTrimRangeBezierSegmentIntern(CustomGeometryGroup):
    _name = "SP - Trim Range Bezier Segment [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_trim_range_bezier_segment_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        rational = tree.inputs.boolean("Rational", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("skip condition"):
            boolean_math = (g.Compare.float.equal(end_1, 1.0, 0.0).o.result & g.Compare.float.equal(end_2, 1.0, 0.0)).props(hide=True)
        sp_paramter_for_sequencial_trims = SPParamterForSequencialTrims(**{"End 1": end_1, "End 2": end_2}).props(width=212.85)
        index = g.Index()
        reroute = g.Reroute(input=geometry).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = ((domain_size.o.point_count - 1).props(hide=True) - index).props(hide=True)
        reroute_1 = g.Reroute(input=rational).props(width=19.0)
        sp_trim_bezier_segment = SPTrimBezierSegment(Geometry=reroute, CP=g.Position(), Factor=sp_paramter_for_sequencial_trims.o.factor_1, Rational=reroute_1, Weight=SPGetWeight(Geometry=geometry).props(width=250.98).o.weights).props(width=250.98)
        reroute_2 = g.Reroute(input=g.Reroute(input=sp_paramter_for_sequencial_trims.o.null_curve).props(width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_trim_bezier_segment_1 = SPTrimBezierSegment(Geometry=sp_trim_bezier_segment, CP=sp_trim_bezier_segment.o.position.point.at(integer_math).props(hide=True), Factor=(1.0 - sp_paramter_for_sequencial_trims.o.factor_2).props(label="invert"), Rational=reroute_3, Weight=sp_trim_bezier_segment.o.weight.point.at(integer_math).props(hide=True)).props(width=249.11)
        switch = sp_paramter_for_sequencial_trims.o.boolean.switch.integer(index, integer_math)
        set_position = (
            sp_trim_bezier_segment_1
            >> g.SetPosition(position=sp_trim_bezier_segment_1.o.position.point.at(switch).props(hide=True))
        )
        store_named_attribute = g.StoreNamedAttribute.point.float(set_position, name="Weight", value=sp_trim_bezier_segment_1.o.weight.point.at(switch).props(hide=True)).props(width=140.0)
        switch_1 = boolean_math.switch.geometry(reroute_3.o.output.switch.geometry(set_position, store_named_attribute).props(hide=True), geometry)
        reroute_2.o.output.switch.geometry(switch_1) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (409.42, -177.96), "Frame.002", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare": ("FunctionNodeCompare", (214.86, -35.87), "Frame.002", (("A", "Group Input.001", "End 1"), )),
            "Compare.003": ("FunctionNodeCompare", (214.37, -215.97), "Frame.002", (("A", "Group Input.001", "End 2"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (805.94, -564.86), None, (("Geometry", "Reroute.001", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1387.56, -288.91), None, (("Index", "Integer Math", "Value"), ("Value", "Group", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (2001.58, -270.66), None, (("Index", "Switch.003", "Output"), ("Value", "Group.001", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1386.84, -328.82), None, (("Index", "Integer Math", "Value"), ("Value", "Group", "Weight"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (2001.59, -312.77), None, (("Index", "Switch.003", "Output"), ("Value", "Group.001", "Weight"), )),
            "Frame.002": ("NodeFrame", (1884.18, 325.09), None, ()),
            "Group": ("GeometryNodeGroup", (1052.42, -134.06), None, (("CP", "Position", "Position"), ("Factor", "Group.002", "Factor 1"), ("Geometry", "Reroute.001", "Output"), ("Rational", "Reroute.008", "Output"), ("Weight", "Group.003", "Weights"), )),
            "Group Input": ("NodeGroupInput", (-360.48, -204.22), None, ()),
            "Group Output": ("NodeGroupOutput", (3162.4, -107.79), None, (("Geometry", "Switch.004", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1613.33, -122.07), None, (("CP", "Evaluate at Index", "Value"), ("Factor", "Math.002", "Value"), ("Geometry", "Group", "Support Geometry"), ("Rational", "Reroute.010", "Output"), ("Weight", "Evaluate at Index.002", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (255.23, -20.97), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), )),
            "Group.003": ("GeometryNodeGroup", (29.72, -413.49), None, (("Geometry", "Group Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (993.58, -491.16), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1167.55, -567.81), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (986.42, -562.02), None, (("Value", "Domain Size", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (1142.19, 74.81), None, (("Value#1", "Group.002", "Factor 2"), )),
            "Position": ("GeometryNodeInputPosition", (837.67, -276.88), None, ()),
            "Reroute": ("NodeReroute", (919.72, -631.33), None, (("Input", "Group.002", "Null Curve"), )),
            "Reroute.001": ("NodeReroute", (552.42, -285.65), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.008": ("NodeReroute", (945.93, -380.03), None, (("Input", "Group Input", "Rational"), )),
            "Reroute.009": ("NodeReroute", (2559.3, -613.62), None, (("Input", "Reroute", "Output"), )),
            "Reroute.010": ("NodeReroute", (1575.42, -380.03), None, (("Input", "Reroute.008", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (2214.36, -134.42), None, (("Geometry", "Group.001", "Support Geometry"), ("Position", "Evaluate at Index.001", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2406.75, -396.41), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Evaluate at Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2767.41, -102.83), None, (("False", "Switch.006", "Output"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (1642.01, -447.34), None, (("False", "Index", "Index"), ("Switch", "Group.002", "Boolean"), ("True", "Integer Math", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (2974.65, -96.06), None, (("False", "Switch", "Output"), ("Switch", "Reroute.009", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (2585.87, -368.42), None, (("False", "Set Position", "Geometry"), ("Switch", "Reroute.010", "Output"), ("True", "Store Named Attribute.001", "Geometry"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (29.93, -203.71),
                "parent": "Frame.002",
                "links": [
                    ("End 1", "Compare", "A"),
                    ("End 2", "Compare.003", "A"),
                ],
            },
        ]