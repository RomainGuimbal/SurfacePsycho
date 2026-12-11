from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDDerivativesAtSegmentParameters import OLDDerivativesAtSegmentParameters
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment


class OLDNearestPointsOnSegment1(CustomGeometryGroup):
    _name = "OLD Nearest Points on Segment 1"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_nearest_points_on_segment_001", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        cp = tree.inputs.geometry("CP")
        target = tree.inputs.vector("Target", (0.0, 0.0, 0.0))
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0, structure_type="SINGLE", force_non_field=True)
        point_count = tree.inputs.integer("Point Count", 1, min_value=0)
        initial_parameter_guess = tree.inputs.float("Initial Parameter Guess", 0.0)
        damping = tree.inputs.float("Damping", -0.2, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        _type = tree.inputs.integer("Type", 0)
        _degree = tree.inputs.integer("Degree", 0)
        _knot = tree.inputs.float("Knot", 0.0)
        _t_min = tree.inputs.float("t Min", 0.0)
        _t_max = tree.inputs.float("t Max", 0.0)
        _clamped = tree.inputs.boolean("Clamped", True)
        _closed_wire = tree.inputs.boolean("Closed Wire", False)
        factor = tree.outputs.float("Factor")
        position = tree.outputs.vector("Position")
        achieved_tolerance = tree.outputs.boolean("Achieved Tolerance")

        _integer_math = (point_count - 1).props(hide=True)
        reroute = g.Reroute(input=cp).props(width=19.0)
        sample_index = (
            SPEvaluateSegment(**{"Segment CP": cp, "Use Custom Evaluation Points": True, "Custom Evaluation Points": initial_parameter_guess}).props(width=253.7)
            >> g.SampleIndex.point.vector(value=g.Position())
        )
        repeat_zone = g.RepeatZone(iterations)
        factor_guess_1 = repeat_zone.items.float(initial_parameter_guess, "Factor Guess 1")
        n_3d_guess_1 = repeat_zone.items.vector(sample_index, "3D Guess 1")
        offset = repeat_zone.items.float(name="Offset")
        old_derivatives_at_segment_parameters = OLDDerivativesAtSegmentParameters(CP=reroute, Parameter=factor_guess_1.current).props(width=258.68)
        sample_index_1 = g.SampleIndex.point.vector(reroute, old_derivatives_at_segment_parameters.o.tangent, g.Index())
        math_1 = sample_index_1.o.value.normalize().dot(n_3d_guess_1.current - target) * damping + factor_guess_1.current
        sample_index_2 = (
            SPEvaluateSegment(**{"Segment CP": reroute, "Use Custom Evaluation Points": True, "Custom Evaluation Points": math_1}).props(width=253.7)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        math_1 >> factor_guess_1.next
        sample_index_2 >> n_3d_guess_1.next
        math_1 - factor_guess_1.current >> offset.next
        (
            g.Reroute(input=abs(offset.result) < 10.0 ** tolerence_exponent).props(label="Achieved Tolerance", width=19.0)
            >> achieved_tolerance
        )
        vector_math = g.SampleIndex.point.vector(reroute, old_derivatives_at_segment_parameters.o.tangent).o.value.normalize()
        mesh_line = g.MeshLine(start_location=g.SampleIndex.point.vector(reroute, old_derivatives_at_segment_parameters.o.position), offset=vector_math, count=2)
        viewer = g.Viewer()
        viewer.items.geometry(mesh_line, "Geometry")
        viewer.items.float(name="Value")

        factor_guess_1.result >> factor
        n_3d_guess_1.result >> position

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (1656.54, -104.0), None, (("A", "Math.005", "Value"), ("B", "Math.007", "Value"), )),
            "Group Input": ("NodeGroupInput", (-2531.92, 16.08), None, ()),
            "Group Output": ("NodeGroupOutput", (1943.46, -34.76), None, (("Achieved Tolerance", "Reroute.008", "Output"), ("Factor", "Repeat Output", "Factor Guess 1"), ("Position", "Repeat Output", "3D Guess 1"), )),
            "Group.001": ("GeometryNodeGroup", (-916.41, 327.96), None, (("CP", "Reroute", "Output"), ("Parameter", "Repeat Input", "Factor Guess 1"), )),
            "Group.011": ("GeometryNodeGroup", (-2124.49, -166.77), None, (("Custom Evaluation Points", "Group Input", "Initial Parameter Guess"), ("Segment CP", "Group Input", "CP"), )),
            "Group.012": ("GeometryNodeGroup", (456.2, 431.37), None, (("Custom Evaluation Points", "Math", "Value"), ("Segment CP", "Reroute", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (745.2, 129.39), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-804.62, 100.61), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-2306.55, -207.78), None, (("Value", "Group Input", "Point Count"), )),
            "Math": ("ShaderNodeMath", (80.27, -10.82), None, (("Value", "Math.002", "Value"), ("Value#1", "Repeat Input", "Factor Guess 1"), )),
            "Math.002": ("ShaderNodeMath", (-97.46, 39.94), None, (("Value", "Vector Math", "Value"), ("Value#1", "Group Input", "Damping"), )),
            "Math.004": ("ShaderNodeMath", (316.78, -72.19), None, (("Value", "Math", "Value"), ("Value#1", "Repeat Input", "Factor Guess 1"), )),
            "Math.005": ("ShaderNodeMath", (1420.92, -70.53), None, (("Value", "Repeat Output", "Offset"), )),
            "Math.007": ("ShaderNodeMath", (1420.98, -221.71), None, (("Value#1", "Group Input", "Tolerence Exponent"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-216.82, 654.24), None, (("Offset", "Vector Math.005", "Vector"), ("Start Location", "Sample Index.004", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-1845.63, -388.73), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (745.2, 187.15), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1406.24, 64.36), None, (("3D Guess 1", "Sample Index.001", "Value"), ("Factor Guess 1", "Group Input", "Initial Parameter Guess"), ("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1211.16, 38.31), None, (("3D Guess 1", "Sample Index.002", "Value"), ("Factor Guess 1", "Math", "Value"), ("Offset", "Math.004", "Value"), )),
            "Reroute": ("NodeReroute", (-1145.35, 259.52), None, (("Input", "Group Input", "CP"), )),
            "Reroute.008": ("NodeReroute", (1870.15, -123.95), None, (("Input", "Compare", "Result"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-534.29, 313.64), None, (("Geometry", "Reroute", "Output"), ("Index", "Index.002", "Index"), ("Value", "Group.001", "Tangent"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1675.05, -246.01), None, (("Geometry", "Group.011", "Meshed"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (915.78, 329.87), None, (("Geometry", "Group.012", "Meshed"), ("Index", "Index.001", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-597.12, 534.7), None, (("Geometry", "Reroute", "Output"), ("Value", "Group.001", "Tangent"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-599.38, 743.06), None, (("Geometry", "Reroute", "Output"), ("Value", "Group.001", "Position"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-271.66, 40.38), None, (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-445.12, 41.0), None, (("Vector", "Repeat Input", "3D Guess 1"), ("Vector#1", "Group Input", "Target"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-378.38, 312.29), None, (("Vector", "Sample Index", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-412.38, 526.21), None, (("Vector", "Sample Index.003", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (30.14, 762.07), None, (("Geometry", "Mesh Line", "Mesh"), )),
        }