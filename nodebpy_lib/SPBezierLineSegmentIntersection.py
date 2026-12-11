from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIntersectSegmentWithPlane import SPIntersectSegmentWithPlane
from nodebpy_lib.utils.SPIntersectsInRange import SPIntersectsInRange


class SPBezierLineSegmentIntersection(CustomGeometryGroup):
    _name = "SP - Bezier-Line Segment Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_bezier_bezier_segment_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_1 = tree.inputs.geometry("Segment 1")
        segment_2 = tree.inputs.geometry("Segment 2")
        bezier_segment_info = tree.inputs.bundle("Bezier Segment Info")
        iterations = tree.inputs.integer("Iterations", 10, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        best_guess_curve_1 = tree.outputs.float("Best Guess Curve 1")
        best_guess_curve_2 = tree.outputs.float("Best Guess Curve 2")
        intersects_in_range = tree.outputs.boolean("Intersects In Range")

        with g.Frame("Multiple guesses along the curve"):
            mesh_line = g.MeshLine(32)
            math_1 = (g.Index().o.index / (g.DomainSize(mesh_line).props(hide=True).o.point_count - 1).props(hide=True)).props(hide=True)
        with g.Frame("2D line As 3D plane"):
            position = g.Position()
            sample_index = g.SampleIndex.point.vector(segment_2, position)
            vector_math = g.SampleIndex.point.vector(segment_2, position, 1).o.value - sample_index
            vector_math_1 = vector_math.normalize().cross()
        sp_intersect_segment_with_plane = SPIntersectSegmentWithPlane(Points=mesh_line, Iterations=iterations, **{"Tolerence Exponent": tolerance_exponent, "Initial Guess": math_1}, Origin=sample_index, Normal=vector_math_1, CP=segment_1, **{"Segment Info": bezier_segment_info}).props(width=283.83, warning_propagation="ERRORS")
        with g.Frame("Filter solutions"):
            index = g.Index()
            capture = g.CaptureAttribute.point(geometry=sp_intersect_segment_with_plane)
            parameter = capture.items.float(sp_intersect_segment_with_plane.o.parameter, "Parameter")
            guess_3d_space = capture.items.vector(sp_intersect_segment_with_plane.o.guess_3d_space, "Guess 3D Space")
            with g.Frame("Clamped points"):
                reroute = g.Reroute(input=parameter.output).props(width=19.0)
                boolean_math = (g.Compare.float.equal(reroute, 0.0, 0.0).props(hide=True).o.result | g.Compare.float.equal(reroute, 1.0, 0.0).props(hide=True)).props(hide=True)
            separate_geometry = (
                capture.o.geometry
                >> g.SeparateGeometry.point(selection=sp_intersect_segment_with_plane.o.achieved_tolerance & (~boolean_math).props(hide=True))
            )
            with g.Frame("Sol count"):
                domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index_1 = g.SampleIndex.point.float(separate_geometry.o.selection, parameter.output, index)
            sample_index_2 = g.SampleIndex.point.vector(separate_geometry.o.selection, guess_3d_space.output, index)
        with g.Frame("Find line parameter"):
            reroute_1 = g.Reroute(input=vector_math).props(width=19.0)
            vector_math_2 = ((sample_index_2.o.value - sample_index) * (1.0, 1.0, 0.0)).dot(reroute_1.o.output / reroute_1.o.output.dot(reroute_1))
        reroute_2 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        reroute_3 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        reroute_4 = g.Reroute(input=vector_math_2).props(width=19.0)
        sp_intersects_in_range = SPIntersectsInRange(t1=reroute_3, t2=reroute_4).props(width=220.0)
        compare = g.Compare.integer.equal(g.AccumulateField.point.integer(sp_intersects_in_range).o.leading, 1)
        accumulate_field = g.IntegerMath.multiply(compare.o.result & sp_intersects_in_range, g.Index()).o.value.point.total()
        sample_index_3 = g.SampleIndex.point.integer(reroute_2, accumulate_field)
        with g.Frame("Multi intersection ready"):
            sample_index_4 = g.SampleIndex.point.float(reroute_2, reroute_3, sample_index_3)
            sample_index_5 = g.SampleIndex.point.float(reroute_2, reroute_4, sample_index_3)
        (
            (SPIntersectsInRange(t1=sample_index_4, t2=sample_index_5).props(width=220.0).o.boolean & (domain_size.o.point_count > 0).props(width=171.83))
            >> intersects_in_range
        )
        viewer = g.Viewer()
        viewer.items.geometry(g.Points(count=domain_size.o.point_count, position=sample_index_2), "Points")

        sample_index_4 >> best_guess_curve_1
        sample_index_5 >> best_guess_curve_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (4588.67, -394.78), None, (("Value", "Integer Math", "Value"), )),
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (3898.8, -283.36), None, (("Value", "Group.004", "Boolean"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (222.48, -61.43), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (814.75, -303.04), "Frame.002", (("Boolean", "Group.003", "Achieved Tolerance"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (631.14, -399.24), "Frame.002", (("Boolean", "Boolean Math", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (5555.99, -983.52), None, (("Boolean", "Group.002", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (4245.97, -393.08), None, (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Group.004", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (30.25, -220.97), "Frame.002", (("Geometry", "Group.003", "Points"), ("Guess 3D Space", "Group.003", "Guess 3D Space"), ("Parameter", "Group.003", "Parameter"), )),
            "Compare": ("FunctionNodeCompare", (63.13, -44.83), "Frame", (("A", "Reroute.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (66.72, -84.23), "Frame", (("A", "Reroute.001", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (5307.13, -1058.89), None, (("A", "Domain Size.004", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (4063.23, -325.63), None, (("A", "Accumulate Field.002", "Leading"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (214.97, -172.08), "Frame.001", (("Geometry", "Mesh Line.001", "Mesh"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (30.15, -35.79), "Frame.003", (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (187.98, -390.69), "Frame.002", ()),
            "Frame.001": ("NodeFrame", (-301.24, -1058.26), None, ()),
            "Frame.002": ("NodeFrame", (1021.24, -650.58), None, ()),
            "Frame.003": ("NodeFrame", (1197.0, -36.04), "Frame.002", ()),
            "Frame.004": ("NodeFrame", (-380.65, -260.44), None, ()),
            "Frame.006": ("NodeFrame", (4966.41, -563.79), None, ()),
            "Frame.007": ("NodeFrame", (2771.7, -202.73), None, ()),
            "Group Input": ("NodeGroupInput", (-910.49, -645.84), None, ()),
            "Group Output": ("NodeGroupOutput", (5782.56, -830.89), None, (("Best Guess Curve 1", "Sample Index.007", "Value"), ("Best Guess Curve 2", "Sample Index.008", "Value"), ("Intersects In Range", "Boolean Math.003", "Boolean"), )),
            "Group.002": ("GeometryNodeGroup", (5277.69, -914.53), None, (("t1", "Sample Index.007", "Value"), ("t2", "Sample Index.008", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (676.89, -894.96), None, (("CP", "Group Input", "Segment 1"), ("Initial Guess", "Math.001", "Value"), ("Iterations", "Group Input", "Iterations"), ("Normal", "Vector Math.004", "Vector"), ("Origin", "Sample Index", "Value"), ("Points", "Mesh Line.001", "Mesh"), ("Segment Info", "Group Input", "Bezier Segment Info"), ("Tolerence Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.004": ("GeometryNodeGroup", (3586.66, -450.64), None, (("t1", "Reroute.006", "Output"), ("t2", "Reroute.005", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (224.34, -95.62), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (4232.47, -537.62), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (1005.25, -496.63), "Frame.002", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (4412.77, -448.05), None, (("Value", "Boolean Math.005", "Boolean"), ("Value#1", "Index.002", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (214.03, -217.87), "Frame.001", (("Value", "Domain Size.002", "Point Count"), )),
            "Math.001": ("ShaderNodeMath", (388.1, -160.53), "Frame.001", (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (30.17, -36.26), "Frame.001", ()),
            "Points": ("GeometryNodePoints", (2821.43, -1168.58), None, (("Count", "Domain Size.004", "Point Count"), ("Position", "Sample Index.009", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.16, -230.22), "Frame.004", ()),
            "Reroute.001": ("NodeReroute", (35.21, -65.2), "Frame", (("Input", "Capture Attribute", "Parameter"), )),
            "Reroute.002": ("NodeReroute", (35.21, -308.39), "Frame.007", (("Input", "Vector Math", "Vector"), )),
            "Reroute.005": ("NodeReroute", (3486.02, -463.09), None, (("Input", "Vector Math.006", "Value"), )),
            "Reroute.006": ("NodeReroute", (3500.53, -923.75), None, (("Input", "Sample Index.006", "Value"), )),
            "Reroute.008": ("NodeReroute", (4582.9, -916.03), None, (("Input", "Separate Geometry", "Selection"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (230.83, -35.97), "Frame.004", (("Geometry", "Group Input", "Segment 2"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (228.28, -258.69), "Frame.004", (("Geometry", "Group Input", "Segment 2"), ("Value", "Position", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (1237.22, -257.05), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.005", "Index"), ("Value", "Capture Attribute", "Parameter"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (30.88, -240.29), "Frame.006", (("Geometry", "Reroute.008", "Output"), ("Index", "Sample Index.010", "Value"), ("Value", "Reroute.006", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (30.27, -36.23), "Frame.006", (("Geometry", "Reroute.008", "Output"), ("Index", "Sample Index.010", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (1240.94, -475.88), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.005", "Index"), ("Value", "Capture Attribute", "Guess 3D Space"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (4761.52, -406.49), None, (("Geometry", "Reroute.008", "Output"), ("Value", "Accumulate Field.001", "Total"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (984.91, -178.6), "Frame.002", (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (440.32, -188.33), "Frame.004", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (238.85, -228.8), "Frame.007", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Vector Math.003", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (74.57, -331.89), "Frame.007", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (784.42, -252.61), "Frame.004", (("Vector", "Vector Math.017", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (417.5, -127.53), "Frame.007", (("Vector", "Vector Math.012", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (74.62, -87.33), "Frame.007", (("Vector", "Sample Index.009", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (234.5, -35.8), "Frame.007", (("Vector", "Vector Math.011", "Vector"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (618.63, -251.4), "Frame.004", (("Vector", "Vector Math", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (2982.41, -1063.12), None, (("Points", "Points", "Points"), )),
        }