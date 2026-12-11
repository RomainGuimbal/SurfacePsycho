import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint
from nodebpy_lib.utils.math_utils.SPAngleBetween2DVectors import SPAngleBetween2DVectors


class SPArcInfo(CustomGeometryGroup):
    _name = "SP - Arc Info"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_arc_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        center = tree.outputs.vector("Center")
        normal = tree.outputs.vector("Normal")
        radius = tree.outputs.float("Radius")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        start_angle = tree.outputs.float("Start Angle")
        end_angle = tree.outputs.float("End Angle")
        angle_range = tree.outputs.float("Angle Range")
        arc_info = tree.outputs.bundle("Arc Info")

        position = g.Position()
        sample_index = g.SampleIndex.point.vector(geometry, position)
        sample_index_1 = g.SampleIndex.point.vector(geometry, position, 1)
        sample_index_2 = g.SampleIndex.point.vector(geometry, position, 2)
        arc = g.Arc.points(3, sample_index, sample_index_1, sample_index_2)
        _align_rotation_to_vector = g.AlignRotationToVector(vector=arc.o.normal)
        reroute = g.Reroute(input=arc.o.radius).props(width=19.0)
        reroute_1 = g.Reroute(input=arc.o.normal).props(width=19.0)
        reroute_2 = g.Reroute(input=arc.o.center).props(width=19.0)
        vector_math = (sample_index.o.value - arc.o.center).props(hide=True).normalize().props(hide=True)
        vector = arc.o.normal.cross(vector_math).props(hide=True)
        combine_matrix = g.CombineMatrix(column_1_row_1=vector_math.x, column_1_row_2=vector_math.y, column_1_row_3=vector_math.z, column_2_row_1=vector.x, column_2_row_2=vector.y, column_2_row_3=vector.z, column_3_row_1=arc.o.normal.x, column_3_row_2=arc.o.normal.y, column_3_row_3=arc.o.normal.z)
        combine_transform = g.CombineTransform(translation=arc.o.center, rotation=combine_matrix.o.matrix.rotation, scale=arc.o.radius)
        with g.Frame():
            sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": combine_transform}).props(width=271.13)
            sample_index_3 = g.SampleIndex.point.float(geometry, sp_ellipse_parameter_of_point).props(hide=True)
        with g.Frame("Range"):
            combine_transform_1 = g.CombineTransform(translation=arc.o.center, rotation=combine_matrix.o.matrix.rotation).props(hide_inputs=["Scale"])
            invert_matrix = combine_transform_1.o.transform.invert()
            with g.Frame("Central angle theorem"):
                project_point = sample_index_1.o.value.project_point(invert_matrix)
                sp_angle_between_2d_vectors = SPAngleBetween2DVectors(_named_links=[("Vector", sample_index.o.value.project_point(invert_matrix) - project_point), ("Vector", sample_index_2.o.value.project_point(invert_matrix) - project_point)]).props(width=213.48)
                math_1 = sp_angle_between_2d_vectors.o.angle + sp_angle_between_2d_vectors
            reroute_3 = g.Reroute(input=(math.tau + math_1).props(width=128.02)).props(label="Range", width=19.0)
        reroute_4 = g.Reroute(input=combine_transform.o.transform).props(width=19.0)
        reroute_5 = g.Reroute(input=sample_index_3.o.value).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        math_2 = reroute_3.o.output.wrap(math.tau, -math.tau)
        reroute_7 = g.Reroute(input=(reroute_5.o.output + math_2).props(width=100.0, hide=True)).props(width=19.0)
        reroute_8 = g.Reroute(input=math_2).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.vector(reroute_2, "Center")
        combine_bundle.items.vector(reroute_1, "Normal")
        combine_bundle.items.float(reroute, "Radius")
        combine_bundle.items.matrix(reroute_4, "Scaled Basis")
        combine_bundle.items.float(reroute_6, "Start Angle")
        combine_bundle.items.float(reroute_7, "End Angle")
        combine_bundle.items.float(reroute_8, "Angle Range")

        reroute_2 >> center
        reroute_1 >> normal
        reroute >> radius
        reroute_4 >> scaled_basis
        reroute_6 >> start_angle
        reroute_7 >> end_angle
        reroute_8 >> angle_range
        combine_bundle.o.bundle >> arc_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (870.38, -79.58), None, (("Vector", "Arc.002", "Normal"), )),
            "Arc.002": ("GeometryNodeCurveArc", (77.07, 118.66), None, (("End", "Sample Index.005", "Value"), ("Middle", "Sample Index.004", "Value"), ("Start", "Sample Index.003", "Value"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (3483.19, -31.24), None, (("Angle Range", "Reroute.002", "Output"), ("Center", "Reroute.007", "Output"), ("End Angle", "Reroute.001", "Output"), ("Normal", "Reroute.006", "Output"), ("Radius", "Reroute", "Output"), ("Scaled Basis", "Reroute.005", "Output"), ("Start Angle", "Reroute.004", "Output"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (925.33, 638.55), None, (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 3 Row 1", "Separate XYZ.002", "X"), ("Column 3 Row 2", "Separate XYZ.002", "Y"), ("Column 3 Row 3", "Separate XYZ.002", "Z"), )),
            "Combine Transform.001": ("FunctionNodeCombineTransform", (1827.96, 268.81), None, (("Rotation", "Separate Transform", "Rotation"), ("Scale", "Arc.002", "Radius"), ("Translation", "Arc.002", "Center"), )),
            "Combine Transform.002": ("FunctionNodeCombineTransform", (30.09, -143.38), "Frame.002", (("Rotation", "Separate Transform", "Rotation"), ("Translation", "Arc.002", "Center"), )),
            "Frame.001": ("NodeFrame", (1751.82, -500.24), None, ()),
            "Frame.002": ("NodeFrame", (1379.65, -33.28), None, ()),
            "Frame.003": ("NodeFrame", (373.76, -36.04), "Frame.002", ()),
            "Group Input": ("NodeGroupInput", (-628.98, -19.9), None, ()),
            "Group Output": ("NodeGroupOutput", (3667.29, 135.65), None, (("Angle Range", "Reroute.002", "Output"), ("Arc Info", "Combine Bundle.001", "Bundle"), ("Center", "Reroute.007", "Output"), ("End Angle", "Reroute.001", "Output"), ("Normal", "Reroute.006", "Output"), ("Radius", "Reroute", "Output"), ("Scaled Basis", "Reroute.005", "Output"), ("Start Angle", "Reroute.004", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (425.58, -97.7), "Frame.003", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Group.020": ("GeometryNodeGroup", (202.13, -47.46), "Frame.001", (("Scaled Basis", "Combine Transform.001", "Transform"), ("Vector", "Position.002", "Position"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (196.12, -186.83), "Frame.002", (("Matrix", "Combine Transform.002", "Transform"), )),
            "Math": ("ShaderNodeMath", (3186.96, -67.4), None, (("Value", "Reroute.003", "Output"), ("Value#1", "Math.006", "Value"), )),
            "Math.001": ("ShaderNodeMath", (675.8, -68.24), "Frame.003", (("Value", "Group.004", "Angle"), ("Value#1", "Group.004", "Angle"), )),
            "Math.006": ("ShaderNodeMath", (2969.52, -9.39), None, (("Value", "Reroute.010", "Output"), )),
            "Math.012": ("ShaderNodeMath", (1326.98, -120.49), "Frame.002", (("Value#1", "Math.001", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (-382.06, -31.84), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (30.39, -95.09), "Frame.001", ()),
            "Project Point.005": ("FunctionNodeProjectPoint", (41.48, -56.34), "Frame.003", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Sample Index.003", "Value"), )),
            "Project Point.006": ("FunctionNodeProjectPoint", (30.34, -226.86), "Frame.003", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Sample Index.005", "Value"), )),
            "Project Point.007": ("FunctionNodeProjectPoint", (37.17, -137.04), "Frame.003", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Sample Index.004", "Value"), )),
            "Reroute": ("NodeReroute", (3395.28, 61.92), None, (("Input", "Arc.002", "Radius"), )),
            "Reroute.001": ("NodeReroute", (3395.28, -11.58), None, (("Input", "Math", "Value"), )),
            "Reroute.002": ("NodeReroute", (3395.28, -36.08), None, (("Input", "Math.006", "Value"), )),
            "Reroute.003": ("NodeReroute", (3056.49, -548.86), None, (("Input", "Sample Index.009", "Value"), )),
            "Reroute.004": ("NodeReroute", (3395.28, 12.92), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.005": ("NodeReroute", (3395.28, 37.42), None, (("Input", "Combine Transform.001", "Transform"), )),
            "Reroute.006": ("NodeReroute", (3395.28, 86.42), None, (("Input", "Arc.002", "Normal"), )),
            "Reroute.007": ("NodeReroute", (3395.28, 110.92), None, (("Input", "Arc.002", "Center"), )),
            "Reroute.010": ("NodeReroute", (1489.03, -152.05), "Frame.002", (("Input", "Math.012", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-158.39, 171.95), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-161.83, -35.08), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Position.001", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-161.61, -244.77), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Position.001", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (548.81, -39.31), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Value", "Group.020", "Parameter Angle"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (1148.88, 461.87), None, (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (751.77, 601.46), None, (("Vector", "Vector Math.004", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (751.77, 470.23), None, (("Vector", "Vector Math.005", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (751.77, 339.0), None, (("Vector", "Arc.002", "Normal"), )),
            "Vector Math": ("ShaderNodeVectorMath", (244.22, -36.1), "Frame.003", (("Vector", "Project Point.005", "Vector"), ("Vector#1", "Project Point.007", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (249.46, -167.24), "Frame.003", (("Vector", "Project Point.006", "Vector"), ("Vector#1", "Project Point.007", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (364.15, 466.62), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Arc.002", "Center"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (532.58, 450.35), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (535.33, 404.67), None, (("Vector", "Arc.002", "Normal"), ("Vector#1", "Vector Math.004", "Vector"), )),
        }