from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPContinuousBezierAtPoint import SPContinuousBezierAtPoint
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern


class SPNormalizedContinuousBezier(CustomGeometryGroup):
    _name = "SP - Normalized Continuous Bezier"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_normalized_continuous_bezier", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        parameter = tree.inputs.float("Parameter", 0.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity level", 4, min_value=0, max_value=4, structure_type="SINGLE", force_non_field=True)
        tension = tree.inputs.float("Tension", 0.5, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        geometry = tree.outputs.geometry("Geometry")

        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": control_geom, "Parameter Support": control_geom}, Parameter=parameter, **{"Segment Info": segment_info}).props(width=258.68)
        math_1 = g.Reroute(input=tension).props(width=19.0).o.output / continuity_level * -0.1
        reroute = g.Reroute(input=control_geom).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, sp_segment_derivatives.o.acceleration).props(hide=True)
        sp_continuous_bezier_at_point = SPContinuousBezierAtPoint(**{"Continuity level": continuity_level}, Position=g.SampleIndex.point.vector(reroute, sp_segment_derivatives.o.position).props(hide=True), Velocity=g.SampleIndex.point.vector(reroute, sp_segment_derivatives.o.velocity).props(hide=True), Acceleration=sample_index, Jerk=g.SampleIndex.point.vector(reroute, sp_segment_derivatives.o.jerk).props(hide=True), Snap=g.SampleIndex.point.vector(reroute, sp_segment_derivatives.o.snap).props(hide=True)).props(width=328.3)
        with g.Frame("Normalize P1-P0"):
            position = g.Position()
            reroute_1 = g.Reroute(input=sp_continuous_bezier_at_point.o.geometry).props(width=19.0)
            vector_math = g.SampleIndex.point.vector(reroute_1, position, 1).o.value - g.SampleIndex.point.vector(reroute_1, position)
            math_2 = 1.0 - math_1 * (1.0 / vector_math.length())
        (
            SPTrimRangeBezierSegmentIntern(Geometry=sp_continuous_bezier_at_point, **{"End 1": math_2, "End 2": 0.0}).props(width=294.53)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-207.53, 0.04), None, ()),
            "Group Input": ("NodeGroupInput", (-1559.53, 304.28), None, ()),
            "Group Output": ("NodeGroupOutput", (1675.23, 181.17), None, (("Geometry", "Group.006", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-1266.58, 86.5), None, (("Control Geom", "Group Input", "Control Geom"), ("Parameter", "Group Input", "Parameter"), ("Parameter Support", "Group Input", "Control Geom"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group.006": ("GeometryNodeGroup", (1266.58, 236.72), None, (("End 1", "Math.001", "Value"), ("Geometry", "Group.025", "Geometry"), )),
            "Group.025": ("GeometryNodeGroup", (-673.99, 168.37), None, (("Acceleration", "Sample Index.002", "Value"), ("Continuity level", "Group Input", "Continuity level"), ("Jerk", "Sample Index.003", "Value"), ("Position", "Sample Index", "Value"), ("Snap", "Sample Index.004", "Value"), ("Velocity", "Sample Index.001", "Value"), )),
            "Math": ("ShaderNodeMath", (49.72, 382.59), None, (("Value", "Reroute", "Output"), ("Value#1", "Group Input", "Continuity level"), )),
            "Math.001": ("ShaderNodeMath", (1143.35, -87.44), "Frame", (("Value#1", "Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (778.41, -159.92), "Frame", (("Value#1", "Vector Math.002", "Value"), )),
            "Math.003": ("ShaderNodeMath", (973.69, -96.57), "Frame", (("Value", "Math.004", "Value"), ("Value#1", "Math.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (272.42, 377.65), None, (("Value", "Math", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.06, -265.01), "Frame", ()),
            "Reroute": ("NodeReroute", (-33.22, 215.71), None, (("Input", "Group Input", "Tension"), )),
            "Reroute.002": ("NodeReroute", (165.5, -71.84), "Frame", (("Input", "Group.025", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (-963.92, 170.6), None, (("Input", "Group Input", "Control Geom"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-929.19, 97.74), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Group.001", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-929.19, 55.08), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Group.001", "Velocity"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-929.19, 12.42), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Group.001", "Acceleration"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-929.19, -30.24), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Group.001", "Jerk"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-929.19, -72.91), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Group.001", "Snap"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (246.75, -35.84), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (242.08, -243.26), "Frame", (("Geometry", "Reroute.002", "Output"), ("Value", "Position", "Position"), )),
            "Vector Math": ("ShaderNodeVectorMath", (442.34, -199.14), "Frame", (("Vector", "Sample Index.007", "Value"), ("Vector#1", "Sample Index.006", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (607.29, -206.8), "Frame", (("Vector", "Vector Math", "Vector"), )),
        }