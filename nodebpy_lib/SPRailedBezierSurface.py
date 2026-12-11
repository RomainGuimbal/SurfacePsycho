from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPIsolateAndEvaluateSegment2 import SPIsolateAndEvaluateSegment2
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough


class SPRailedBezierSurface(CustomGeometryGroup):
    _name = "SP - Railed Bezier Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_railed_bezier_surface", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        orientation = tree.inputs.menu("Orientation", "Original", expanded=True, optional_label=True)
        switch_roles = tree.inputs.boolean("Switch Roles", False, description="The rail becomes the profile and vice-versa")
        with tree.inputs.panel("Profile"):
            object = tree.inputs.object("Object", optional_label=True)
            segment = tree.inputs.integer("Segment", 5, structure_type="SINGLE", force_non_field=True)
            end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        with tree.inputs.panel("Rail"):
            object_1 = tree.inputs.object("Object", optional_label=True)
            segment_1 = tree.inputs.integer("Segment", 5, structure_type="SINGLE", force_non_field=True)
            end_1_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            end_2_1 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        combine_bundle = g.CombineBundle()
        combine_bundle.items.object(object, "Object")
        combine_bundle.items.integer(segment, "Segment")
        combine_bundle.items.float(end_1, "End 1")
        combine_bundle.items.float(end_2, "End 2")
        combine_bundle_1 = g.CombineBundle()
        combine_bundle_1.items.object(object_1, "Object")
        combine_bundle_1.items.integer(segment_1, "Segment")
        combine_bundle_1.items.float(end_1_1, "End 1")
        combine_bundle_1.items.float(end_2_1, "End 2")
        sp_isolate_and_evaluate_segment2 = SPIsolateAndEvaluateSegment2(Bundle=switch_roles.switch.bundle(combine_bundle.o.bundle, combine_bundle_1.o.bundle))
        evaluate_at_index = sp_isolate_and_evaluate_segment2.o.position.point.at(g.Index().o.index % sp_isolate_and_evaluate_segment2.o.point_count)
        integer_math = g.IntegerMath.divide(g.Index(), sp_isolate_and_evaluate_segment2.o.point_count).props(hide=True)
        reroute = g.Reroute(input=sp_isolate_and_evaluate_segment2.o.point_count).props(width=19.0)
        sp_isolate_and_evaluate_segment2_1 = SPIsolateAndEvaluateSegment2(Bundle=switch_roles.switch.bundle(combine_bundle_1.o.bundle, combine_bundle.o.bundle))
        with g.Frame("Common Point"):
            with g.Frame():
                position = g.Position()
                position_1 = g.Position()
                reroute_1 = g.Reroute(input=sp_isolate_and_evaluate_segment2.o.cp).props(width=19.0)
                sample_index = g.SampleIndex.point.vector(reroute_1, position)
                sample_index_1 = g.SampleIndex.point.vector(reroute_1, position, (sp_isolate_and_evaluate_segment2.o.point_count - 1).props(hide=True))
                integer_math_1 = (sp_isolate_and_evaluate_segment2_1.o.point_count - 1).props(hide=True)
                reroute_2 = g.Reroute(input=sp_isolate_and_evaluate_segment2_1.o.cp).props(width=19.0)
                sample_index_2 = g.SampleIndex.point.vector(reroute_2, position_1)
                sample_index_3 = g.SampleIndex.point.vector(reroute_2, position_1, integer_math_1)
                vector_math = sample_index.o.value.distance(sample_index_2)
                vector_math_1 = sample_index_1.o.value.distance(sample_index_2)
                vector_math_2 = sample_index.o.value.distance(sample_index_3)
                vector_math_3 = sample_index_1.o.value.distance(sample_index_3)
            math_1 = vector_math.min(vector_math_1)
            math_2 = vector_math_2.min(vector_math_3)
            switch = (math_1 > math_2).switch.integer(true=integer_math_1)
            _warning = g.Warning.warning(g.Compare.float.not_equal(math_1.min(math_2), 0.0, 0.0), "Segments NOT connected").props(width=245.62)
        with g.Frame():
            boolean_math = g.Compare.integer.equal(sp_isolate_and_evaluate_segment2.o.type, 0).o.result & g.Compare.integer.equal(sp_isolate_and_evaluate_segment2_1.o.type, 0)
            _warning_1 = g.Warning(show=~boolean_math, message="Only Bezier Segments are supported").props(width=245.62)
        reroute_3 = g.Reroute(input=sp_isolate_and_evaluate_segment2_1.o.point_count).props(width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=sp_isolate_and_evaluate_segment2_1.o.normal).props(width=19.0)
            reroute_5 = g.Reroute(input=sp_isolate_and_evaluate_segment2_1.o.tangent).props(width=19.0)
            vector = reroute_5.o.output.cross(reroute_4)
            combine_matrix = g.CombineMatrix(column_1_row_1=reroute_5.o.output.x, column_1_row_2=reroute_5.o.output.y, column_1_row_3=reroute_5.o.output.z, column_2_row_1=reroute_4.o.output.x, column_2_row_2=reroute_4.o.output.y, column_2_row_3=reroute_4.o.output.z, column_3_row_1=vector.x, column_3_row_2=vector.y, column_3_row_3=vector.z, column_4_row_1=sp_isolate_and_evaluate_segment2_1.o.position.x, column_4_row_2=sp_isolate_and_evaluate_segment2_1.o.position.y, column_4_row_3=sp_isolate_and_evaluate_segment2_1.o.position.z)
        with g.Frame():
            sp_smooth_shading_pass_through = SPSmoothShadingPassThrough(New=SPGridMesh(**{"U Count": reroute, "V Count": reroute_3}), Reference=geometry)
        _combine_transform = g.CombineTransform(translation=combine_matrix.o.matrix.translation, rotation=combine_matrix.o.matrix.rotation)
        reroute_6 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame():
            vector_math_4 = evaluate_at_index - sp_isolate_and_evaluate_segment2_1.o.position.point.at(reroute_6) + sp_isolate_and_evaluate_segment2_1.o.position.point.at(integer_math)
        with g.Frame():
            transform_point = evaluate_at_index.transform(combine_matrix.o.matrix.point.at(reroute_6).invert()).transform(combine_matrix.o.matrix.point.at(integer_math))
        set_position = (
            sp_smooth_shading_pass_through
            >> g.SetPosition(position=g.MenuSwitch.vector(orientation, {"Original": vector_math_4, "Normal": transform_point}).o.output)
        )
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=set_position, **{"U Count": reroute, "V Count": reroute_3}).props(width=390.09)
        SPPassTrough(Geom=sp_interpolate_bezier_patch_uniform, All=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (201.66, -55.34), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (356.72, -77.51), "Frame.001", (("Boolean", "Boolean Math", "Boolean"), )),
            "Combine Bundle": ("NodeCombineBundle", (-1942.62, -27.18), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), ("Object", "Group Input", "Object"), ("Segment", "Group Input", "Segment"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (-1940.77, -220.19), None, (("End 1", "Group Input", "End 1#1"), ("End 2", "Group Input", "End 2#1"), ("Object", "Group Input", "Object#1"), ("Segment", "Group Input", "Segment#1"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (557.31, -53.52), "Frame.005", (("Column 1 Row 1", "Separate XYZ.001", "X"), ("Column 1 Row 2", "Separate XYZ.001", "Y"), ("Column 1 Row 3", "Separate XYZ.001", "Z"), ("Column 2 Row 1", "Separate XYZ.002", "X"), ("Column 2 Row 2", "Separate XYZ.002", "Y"), ("Column 2 Row 3", "Separate XYZ.002", "Z"), ("Column 3 Row 1", "Separate XYZ.003", "X"), ("Column 3 Row 2", "Separate XYZ.003", "Y"), ("Column 3 Row 3", "Separate XYZ.003", "Z"), ("Column 4 Row 1", "Separate XYZ", "X"), ("Column 4 Row 2", "Separate XYZ", "Y"), ("Column 4 Row 3", "Separate XYZ", "Z"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (539.46, -658.48), None, (("Rotation", "Separate Transform", "Rotation"), ("Translation", "Separate Transform", "Translation"), )),
            "Compare": ("FunctionNodeCompare", (29.99, -29.96), "Frame.001", (("A", "Group", "Type"), )),
            "Compare.001": ("FunctionNodeCompare", (38.58, -187.04), "Frame.001", (("A", "Group.001", "Type"), )),
            "Compare.002": ("FunctionNodeCompare", (1249.67, -298.45), "Frame.004", (("A", "Math.002", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (1144.51, -72.98), "Frame.004", (("A", "Math", "Value"), ("B", "Math.001", "Value"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (236.56, 223.44), None, (("Index", "Integer Math.003", "Value"), ("Value", "Group", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (213.7, -172.47), "Frame.003", (("Index", "Integer Math.004", "Value"), ("Value", "Group.001", "Position"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (371.23, -139.9), "Frame.006", (("Index", "Integer Math.004", "Value"), ("Value", "Combine Matrix", "Matrix"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (30.13, -30.16), "Frame.006", (("Index", "Reroute", "Output"), ("Value", "Combine Matrix", "Matrix"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (30.12, -46.24), "Frame.003", (("Index", "Reroute", "Output"), ("Value", "Group.001", "Position"), )),
            "Frame": ("NodeFrame", (734.29, 589.65), None, ()),
            "Frame.001": ("NodeFrame", (-456.35, 868.24), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -36.04), "Frame.004", ()),
            "Frame.003": ("NodeFrame", (611.47, 165.71), None, ()),
            "Frame.004": ("NodeFrame", (-1553.29, -1151.02), None, ()),
            "Frame.005": ("NodeFrame", (-807.37, -428.29), None, ()),
            "Frame.006": ("NodeFrame", (526.24, -273.71), None, ()),
            "Group": ("GeometryNodeGroup", (-1549.89, 98.16), None, (("Bundle", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2125.88, -1.17), None, ()),
            "Group Output": ("NodeGroupOutput", (2669.68, 61.25), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (-1553.28, -192.98), None, (("Bundle", "Switch.002", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1902.93, 121.14), None, (("Geometry", "Set Position", "Geometry"), ("U Count", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (-135.07, 122.15), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-3.33, -36.38), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (270.1, -462.54), "Frame.002", (("Value", "Group", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (42.7, 123.97), None, (("Value", "Index.001", "Index"), ("Value#1", "Group", "Point Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-0.19, -105.32), None, (("Value", "Index.002", "Index"), ("Value#1", "Group", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (276.89, -929.98), "Frame.002", (("Value", "Group.001", "Point Count"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (199.21, -55.97), "Frame.006", (("Matrix", "Evaluate at Index.005", "Value"), )),
            "Math": ("ShaderNodeMath", (784.12, -276.19), "Frame.004", (("Value", "Vector Math.001", "Value"), ("Value#1", "Vector Math.003", "Value"), )),
            "Math.001": ("ShaderNodeMath", (778.02, -516.79), "Frame.004", (("Value", "Vector Math.005", "Value"), ("Value#1", "Vector Math.006", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1017.73, -359.05), "Frame.004", (("Value", "Math", "Value"), ("Value#1", "Math.001", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1400.9, -162.18), None, (("Menu", "Group Input", "Orientation"), ("Normal", "Transform Point", "Vector"), ("Original", "Vector Math", "Vector"), )),
            "Position": ("GeometryNodeInputPosition", (37.95, -215.08), "Frame.002", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.03, -680.26), "Frame.002", ()),
            "Reroute": ("NodeReroute", (173.89, -169.01), None, (("Input", "Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (147.92, -324.05), "Frame.002", (("Input", "Group", "CP"), )),
            "Reroute.002": ("NodeReroute", (168.76, -788.31), "Frame.002", (("Input", "Group.001", "CP"), )),
            "Reroute.003": ("NodeReroute", (571.61, 415.6), None, (("Input", "Group", "Point Count"), )),
            "Reroute.004": ("NodeReroute", (576.02, 371.27), None, (("Input", "Group.001", "Point Count"), )),
            "Reroute.005": ("NodeReroute", (35.21, -282.22), "Frame.005", (("Input", "Group.001", "Normal"), )),
            "Reroute.006": ("NodeReroute", (43.51, -274.19), "Frame.005", (("Input", "Group.001", "Tangent"), )),
            "SP - Grid Mesh": ("GeometryNodeGroup", (29.99, -49.93), "Frame", (("U Count", "Reroute.003", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "SP - Grid Mesh.001": ("GeometryNodeGroup", (278.22, -118.07), "Frame", (("New", "SP - Grid Mesh", "Mesh"), ("Reference", "Group Input", "Geometry"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (2396.3, 46.88), None, (("All", "Group Input", "Geometry"), ("Geom", "Group.002", "Geometry"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (279.86, -50.29), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (283.69, -254.17), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (271.94, -515.47), "Frame.002", (("Geometry", "Reroute.002", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (275.77, -719.35), "Frame.002", (("Geometry", "Reroute.002", "Output"), ("Index", "Integer Math.005", "Value"), ("Value", "Position.001", "Position"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (279.59, -620.73), None, (("Transform", "Combine Matrix", "Matrix"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (348.25, -476.24), "Frame.005", (("Vector", "Group.001", "Position"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (347.53, -30.33), "Frame.005", (("Vector", "Reroute.006", "Output"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (354.91, -163.11), "Frame.005", (("Vector", "Reroute.005", "Output"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (355.69, -298.31), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (1650.83, 9.91), None, (("Geometry", "SP - Grid Mesh.001", "New"), ("Position", "Menu Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1466.91, -88.12), "Frame.004", (("Switch", "Compare.005", "Result"), ("True", "Integer Math.005", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (-1727.41, -6.83), None, (("False", "Combine Bundle", "Bundle"), ("Switch", "Group Input", "Switch Roles"), ("True", "Combine Bundle.001", "Bundle"), )),
            "Switch.002": ("GeometryNodeSwitch", (-1736.66, -197.38), None, (("False", "Combine Bundle.001", "Bundle"), ("Switch", "Group Input", "Switch Roles"), ("True", "Combine Bundle", "Bundle"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (537.36, -55.97), "Frame.006", (("Transform", "Evaluate at Index.004", "Value"), ("Vector", "Transform Point.001", "Vector"), )),
            "Transform Point.001": ("FunctionNodeTransformPoint", (368.29, -55.97), "Frame.006", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Evaluate at Index", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (433.13, -30.3), "Frame.003", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Evaluate at Index.002", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (521.86, -267.72), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (164.69, -273.39), "Frame.005", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (517.05, -404.54), "Frame.002", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (208.34, -30.3), "Frame.003", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.006", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (513.39, -539.81), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (517.08, -673.09), "Frame.002", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
            "Warning": ("GeometryNodeWarning", (553.01, -88.64), "Frame.001", (("Show", "Boolean Math.001", "Boolean"), )),
            "Warning.001": ("GeometryNodeWarning", (1426.02, -317.32), "Frame.004", (("Show", "Compare.002", "Result"), )),
        }