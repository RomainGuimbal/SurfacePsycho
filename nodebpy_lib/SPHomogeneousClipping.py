from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder, muted
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.HomogeneousPosition import HomogeneousPosition


class SPHomogeneousClipping(CustomGeometryGroup):
    _name = "SP - Homogeneous Clipping"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_homogeneous_clipping", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        to_clip_cp = tree.inputs.geometry("To Clip CP")
        lmin_max = tree.inputs.vector("Lmin/max", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        vector = tree.outputs.vector("Vector")
        min = tree.outputs.float("Min")
        max = tree.outputs.float("Max")
        no_clip = tree.outputs.boolean("No Clip")
        viewer = tree.outputs.geometry("Viewer")

        reroute = g.Reroute(input=to_clip_cp).props(width=19.0)
        with g.Frame("last index"):
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (domain_size.o.point_count - 1).props(hide=True)
        with g.Frame("uniform param"):
            math_1 = (g.Index().o.index / integer_math).props(hide=True)
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        vector_math = lmin_max.dot(HomogeneousPosition().props(width=223.57).o.vector)
        with g.Frame("Are ends above"):
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            compare = vector_math > 0.0
            sample_index = g.SampleIndex.point.boolean(reroute_4, compare)
            sample_index_1 = g.SampleIndex.point.boolean(reroute_4, compare, reroute_1)
        combine_xyz = g.CombineXYZ(x=math_1, y=vector_math, z=1.0).props(label="Ei")
        reroute_5 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        with g.Frame("Clip left"):
            vector_math_1 = combine_xyz.o.vector.point.at().cross(combine_xyz).props(label="L_0,i").cross((0.0, 1.0, 0.0)).props(label="Vi")
            math_2 = (vector_math_1.x / vector_math_1.z).props(label="To cartesian")
            with g.Frame("Valid sol"):
                with g.Frame("in range"):
                    boolean_math = ((math_2 < 1.0).props(hide=True) & (math_2 > 0.0).props(hide=True)).props(hide=True)
                boolean_math_1 = (boolean_math & g.Compare.integer.not_equal(g.Index(), 0).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(reroute_3, boolean_math_1, math_2).props(hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])
            switch = reroute_5.o.output.switch.float(attribute_statistic.o.min)
        reroute_6 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        with g.Frame("Clip right"):
            reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            vector_math_2 = combine_xyz.o.vector.point.at(reroute_7).cross(combine_xyz).props(label="L_n,i").cross((0.0, 1.0, 0.0)).props(label="Vi")
            math_3 = (vector_math_2.x / vector_math_2.z).props(label="To cartesian")
            with g.Frame("Valid sol"):
                with g.Frame("in range"):
                    boolean_math_2 = ((math_3 < 1.0).props(hide=True) & (math_3 > 0.0).props(hide=True)).props(hide=True)
                boolean_math_3 = (boolean_math_2 & g.Compare.integer.not_equal(g.Index(), reroute_7).props(hide=True)).props(hide=True)
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_3, boolean_math_3, math_3).props(hide_outputs=["Mean", "Median", "Sum", "Min", "Range", "Standard Deviation", "Variance"])
            compare_1 = g.Compare.float.equal(0.0, attribute_statistic_1.o.max, 0.0).props(label="Accounts for no valid sol", width=166.51)
            switch_1 = (reroute_6.o.output | compare_1).props(hide=True).switch.float(attribute_statistic_1.o.max, 1.0)
        with g.Frame("viewer"):
            with g.Frame():
                join_geometry = g.JoinGeometry((g.MeshLine.end_points(2, (0.0, 0.0, 1.0), (1.0, 0.0, 1.0)), g.MeshLine.end_points(2, (0.0, -0.2, 1.0), (0.0, 0.2, 1.0))))
            reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame():
                domain_size_1 = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
                points = g.Points(count=domain_size_1.o.point_count, position=g.SampleIndex.point.vector(reroute_9, g.CombineXYZ(math_2), g.Index()), radius=0.001)
                points_1 = g.Points(count=domain_size_1.o.point_count, position=g.SampleIndex.point.vector(reroute_9, g.CombineXYZ(math_3), g.Index()), radius=0.001)
            string_to_curves = g.StringToCurves(string="M", size=0.1, align_x="Center", align_y="Bottom", pivot_point="Bottom Left").props(width=190.0, hide=True)
            string_to_curves_1 = g.StringToCurves(string="m", size=0.1, align_x="Center", align_y="Bottom", pivot_point="Bottom Left").props(width=190.0, hide=True)
            with g.Frame():
                delete_geometry = (
                    g.SetPosition(geometry=reroute_8, position=combine_xyz)
                    >> g.ConvexHull()
                    >> g.DeleteGeometry.only_faces(domain="FACE")
                )
                join_geometry_1 = g.JoinGeometry((g.MeshToPoints(mesh=delete_geometry, radius=0.0), delete_geometry))
            with g.Frame("Sol"):
                combine_xyz_1 = g.CombineXYZ(x=switch, z=1.0)
                points_2 = g.Points(position=combine_xyz_1, radius=0.01)
                combine_xyz_2 = g.CombineXYZ(x=switch_1, z=1.0)
                points_3 = g.Points(position=combine_xyz_2, radius=0.01)
            transform_geometry = g.TransformGeometry(geometry=string_to_curves_1, translation=combine_xyz_1).props(width=140.0)
            transform_geometry_1 = g.TransformGeometry(geometry=string_to_curves, translation=combine_xyz_2).props(width=140.0)
            join_geometry_2 = g.JoinGeometry((join_geometry, transform_geometry, points_3, muted(points), points_2, muted(points_1), join_geometry_1, transform_geometry_1))
        (reroute_5.o.output & reroute_6).props(hide=True) >> no_clip

        combine_xyz >> vector
        switch >> min
        switch_1 >> max
        join_geometry_2 >> viewer

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1298.7, -35.79), "Frame", (("Attribute", "Math.009", "Value"), ("Geometry", "Reroute.023", "Output"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (1384.63, -36.08), "Frame.001", (("Attribute", "Math.010", "Value"), ("Geometry", "Reroute.023", "Output"), ("Selection", "Boolean Math.008", "Boolean"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (1208.76, -36.69), None, (("Boolean", "Reroute.002", "Output"), ("Boolean#1", "Reroute.006", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (229.46, -205.2), "Frame.008", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1624.45, -49.55), "Frame.001", (("Boolean", "Reroute.006", "Output"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (30.1, -107.65), "Frame.006", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (30.1, -107.41), "Frame.009", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare.007", "Result"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (238.72, -211.34), "Frame.010", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Compare.003", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-766.35, -703.38), None, (("X", "Math", "Value"), ("Y", "Vector Math.009", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (86.44, -54.37), "Frame.011", (("X", "Math.009", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (54.03, -66.2), "Frame.003", (("X", "Switch.004", "Output"), )),
            "Combine XYZ.006": ("ShaderNodeCombineXYZ", (86.88, -366.73), "Frame.011", (("X", "Math.010", "Value"), )),
            "Combine XYZ.007": ("ShaderNodeCombineXYZ", (30.37, -234.84), "Frame.003", (("X", "Switch.003", "Output"), )),
            "Compare": ("FunctionNodeCompare", (30.23, -223.6), "Frame.004", (("A", "Vector Math.009", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (30.1, -73.86), "Frame.006", (("A", "Math.009", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (228.48, -241.61), "Frame.008", (("A", "Index.004", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (237.52, -249.53), "Frame.010", (("A", "Index.005", "Index"), ("B", "Reroute.008", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (1410.46, -230.71), "Frame.001", (("B", "Attribute Statistic.001", "Max"), )),
            "Compare.006": ("FunctionNodeCompare", (30.1, -40.06), "Frame.006", (("A", "Math.009", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (30.1, -73.61), "Frame.009", (("A", "Math.010", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (30.1, -39.82), "Frame.009", (("A", "Math.010", "Value"), )),
            "Convex Hull": ("GeometryNodeConvexHull", (199.61, -54.24), "Frame.007", (("Geometry", "Set Position", "Geometry"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (375.26, -30.04), "Frame.007", (("Geometry", "Convex Hull", "Convex Hull"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (31.79, -80.67), "Frame.013", (("Geometry", "Reroute.001", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (30.24, -323.9), "Frame.011", (("Geometry", "Reroute.001", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (30.39, -144.21), "Frame", (("Value", "Combine XYZ", "Vector"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (72.61, -141.32), "Frame.001", (("Index", "Reroute.008", "Output"), ("Value", "Combine XYZ", "Vector"), )),
            "Frame": ("NodeFrame", (-280.59, -347.79), None, ()),
            "Frame.001": ("NodeFrame", (-386.4, -947.08), None, ()),
            "Frame.002": ("NodeFrame", (1157.22, -938.74), "Frame.005", ()),
            "Frame.003": ("NodeFrame", (468.99, -104.88), "Frame.005", ()),
            "Frame.004": ("NodeFrame", (-493.41, 204.92), None, ()),
            "Frame.005": ("NodeFrame", (1006.48, -1430.91), None, ()),
            "Frame.006": ("NodeFrame", (30.18, -36.04), "Frame.008", ()),
            "Frame.007": ("NodeFrame", (214.87, -518.91), "Frame.005", ()),
            "Frame.008": ("NodeFrame", (870.35, -44.65), "Frame", ()),
            "Frame.009": ("NodeFrame", (30.18, -36.04), "Frame.010", ()),
            "Frame.010": ("NodeFrame", (941.22, -55.76), "Frame.001", ()),
            "Frame.011": ("NodeFrame", (143.93, -890.03), "Frame.005", ()),
            "Frame.012": ("NodeFrame", (-1132.41, -465.32), None, ()),
            "Frame.013": ("NodeFrame", (-1377.0, -1035.71), None, ()),
            "Group Input": ("NodeGroupInput", (-2234.9, -674.22), None, ()),
            "Group Output": ("NodeGroupOutput", (2933.23, -704.25), None, (("Max", "Switch.003", "Output"), ("Min", "Switch.004", "Output"), ("No Clip", "Boolean Math", "Boolean"), ("Vector", "Combine XYZ", "Vector"), ("Viewer", "Join Geometry.002", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (-1636.45, -800.8), None, ()),
            "Index": ("GeometryNodeInputIndex", (33.48, -36.13), "Frame.012", ()),
            "Index.001": ("GeometryNodeInputIndex", (86.19, -502.74), "Frame.011", ()),
            "Index.003": ("GeometryNodeInputIndex", (81.08, -193.46), "Frame.011", ()),
            "Index.004": ("GeometryNodeInputIndex", (61.11, -218.94), "Frame.008", ()),
            "Index.005": ("GeometryNodeInputIndex", (54.64, -205.52), "Frame.010", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.23, -40.2), "Frame.013", (("Value", "Domain Size.001", "Point Count"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1687.27, -645.02), "Frame.005", (("Geometry", "Join Geometry.003", "Geometry"), ("Geometry", "Join Geometry.004", "Geometry"), ("Geometry", "Points", "Points"), ("Geometry", "Points.001", "Points"), ("Geometry", "Points.002", "Points"), ("Geometry", "Points.003", "Points"), ("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (235.92, -229.62), "Frame.002", (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (737.77, -121.21), "Frame.007", (("Geometry", "Delete Geometry", "Geometry"), ("Geometry", "Mesh to Points", "Points"), )),
            "Math": ("ShaderNodeMath", (30.01, -101.53), "Frame.012", (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Math.009": ("ShaderNodeMath", (664.04, -144.21), "Frame", (("Value", "Separate XYZ.001", "X"), ("Value#1", "Separate XYZ.001", "Z"), )),
            "Math.010": ("ShaderNodeMath", (709.66, -141.32), "Frame.001", (("Value", "Separate XYZ.002", "X"), ("Value#1", "Separate XYZ.002", "Z"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (30.08, -30.43), "Frame.002", ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (33.75, -352.07), "Frame.002", ()),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (551.27, -50.45), "Frame.007", (("Mesh", "Delete Geometry", "Geometry"), )),
            "Points": ("GeometryNodePoints", (448.85, -31.47), "Frame.011", (("Count", "Domain Size.002", "Point Count"), ("Position", "Sample Index.004", "Value"), )),
            "Points.001": ("GeometryNodePoints", (451.78, -296.76), "Frame.011", (("Count", "Domain Size.002", "Point Count"), ("Position", "Sample Index.005", "Value"), )),
            "Points.002": ("GeometryNodePoints", (223.66, -36.1), "Frame.003", (("Position", "Combine XYZ.005", "Vector"), )),
            "Points.003": ("GeometryNodePoints", (199.99, -204.74), "Frame.003", (("Position", "Combine XYZ.007", "Vector"), )),
            "Reroute": ("NodeReroute", (197.77, -327.1), "Frame.004", (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (-1661.51, -1105.79), None, (("Input", "Group Input", "To Clip CP"), )),
            "Reroute.002": ("NodeReroute", (1156.52, -18.63), None, (("Input", "Sample Index", "Value"), )),
            "Reroute.003": ("NodeReroute", (-653.94, -1149.9), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.004": ("NodeReroute", (-936.47, -841.19), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -660.91), "Frame.005", (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (1146.21, -64.82), None, (("Input", "Sample Index.001", "Value"), )),
            "Reroute.007": ("NodeReroute", (111.81, -296.34), "Frame.011", (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -335.05), "Frame.001", (("Input", "Reroute.003", "Output"), )),
            "Reroute.023": ("NodeReroute", (739.61, -840.19), None, (("Input", "Reroute.004", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (214.36, -36.28), "Frame.004", (("Geometry", "Reroute", "Output"), ("Value", "Compare", "Result"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (218.99, -277.19), "Frame.004", (("Geometry", "Reroute", "Output"), ("Index", "Reroute.003", "Output"), ("Value", "Compare", "Result"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (263.18, -30.28), "Frame.011", (("Geometry", "Reroute.007", "Output"), ("Index", "Index.003", "Index"), ("Value", "Combine XYZ.004", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (273.18, -277.73), "Frame.011", (("Geometry", "Reroute.007", "Output"), ("Index", "Index.001", "Index"), ("Value", "Combine XYZ.006", "Vector"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (505.63, -144.21), "Frame", (("Vector", "Vector Math.001", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (550.39, -141.32), "Frame.001", (("Vector", "Vector Math.003", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (30.2, -88.89), "Frame.007", (("Geometry", "Reroute.005", "Output"), ("Position", "Combine XYZ", "Vector"), )),
            "String to Curves": ("GeometryNodeStringToCurves", (982.78, -197.22), "Frame.005", ()),
            "String to Curves.001": ("GeometryNodeStringToCurves", (982.5, -85.39), "Frame.005", ()),
            "Switch.003": ("GeometryNodeSwitch", (1633.79, -87.4), "Frame.001", (("False", "Attribute Statistic.001", "Max"), ("Switch", "Boolean Math.002", "Boolean"), )),
            "Switch.004": ("GeometryNodeSwitch", (1494.77, -66.62), "Frame", (("False", "Attribute Statistic", "Min"), ("Switch", "Reroute.002", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1225.83, -51.26), "Frame.005", (("Geometry", "String to Curves.001", "Curve Instances"), ("Translation", "Combine XYZ.005", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1231.96, -351.53), "Frame.005", (("Geometry", "String to Curves", "Curve Instances"), ("Translation", "Combine XYZ.007", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (188.8, -144.21), "Frame", (("Vector", "Evaluate at Index.002", "Value"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (347.21, -144.21), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (231.87, -141.32), "Frame.001", (("Vector", "Evaluate at Index.003", "Value"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (391.13, -141.32), "Frame.001", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (-1093.55, -643.62), None, (("Vector", "Group Input", "Lmin/max"), ("Vector#1", "Group.008", "Vector"), )),
        }