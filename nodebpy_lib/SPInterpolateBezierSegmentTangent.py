from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBasisMatrix import SPBezierBasisMatrix
from nodebpy_lib.SPEvaluateBezierFromBasis import SPEvaluateBezierFromBasis
from nodebpy_lib.SPInvertCentrosymmetricMatrix import SPInvertCentrosymmetricMatrix
from nodebpy_lib.SPInvertMatrixLUGaussianElimination import SPInvertMatrixLUGaussianElimination
from nodebpy_lib.utils.math_utils.SPReplaceLineInMatrix import SPReplaceLineInMatrix


class SPInterpolateBezierSegmentTangent(CustomGeometryGroup):
    _name = "SP - Interpolate Bezier Segment [Tangent]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_interpolate_bezier_segment_tangent_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        derivative_at_0 = tree.inputs.vector("Derivative at 0", (1.4142135, 1.41421, 0.0), min_value=-10_000.0, max_value=10_000.0, subtype="TRANSLATION")
        derivative_at_1 = tree.inputs.vector("Derivative at 1", (-1.41421, -1.41421, 0.0), min_value=-10_000.0, max_value=10_000.0, subtype="TRANSLATION")
        use_custom_parameter = tree.inputs.boolean("Use Custom Parameter", False)
        parameter = tree.inputs.float("Parameter", 0.0, hide_value=True)
        is_symmetric = tree.inputs.boolean("Is Symmetric", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame():
            extrude_mesh = g.ExtrudeMesh.vertices(geometry, g.Compare.integer.equal(g.Index(), (domain_size.o.point_count - 1).props(hide=True)))
            extrude_mesh_1 = (
                extrude_mesh
                >> g.ExtrudeMesh.vertices(selection=extrude_mesh.o.top)
            )
        with g.Frame():
            index = g.Index()
            index_1 = g.Index()
            math_1 = (1.0 / (domain_size.o.point_count - 1).props(hide=True)).props(label="1/p")
            reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            switch = (index > reroute).switch.integer((index > 1).switch.integer(index, index.o.index - 1), index.o.index - 2)
            switch_1 = g.Compare.integer.equal(index_1, 1).o.result.switch.vector(g.Position().o.position.point.at(switch), derivative_at_0 * math_1)
            switch_2 = g.Compare.integer.equal(index_1, reroute).o.result.switch.vector(switch_1, derivative_at_1 * math_1)
            set_position = (extrude_mesh_1 >> g.SetPosition(position=switch_2)).props(width=134.59)
        integer_math = domain_size.o.point_count + 2
        sp_bezier_basis_matrix = SPBezierBasisMatrix(**{"t Count": integer_math, "CP Count": integer_math, "Use Custom Parameter": use_custom_parameter}, Parameter=parameter).props(width=160.0)
        with g.Frame():
            index_2 = g.Index()
            index_switch = g.IndexSwitch.float(index_2, (-1.0, 1.0, 0.0))
            reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sp_replace_line_in_matrix = SPReplaceLineInMatrix(Matrix=sp_bezier_basis_matrix, n=reroute_2, **{"New Line": index_switch, "Line Position": 1}).props(width=231.75)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_replace_line_in_matrix_1 = SPReplaceLineInMatrix(Matrix=sp_replace_line_in_matrix, n=reroute_3, **{"New Line": index_switch.o.output.point.at((reroute_1.o.output - 1).props(hide=True) - index_2), "Line Position": (reroute_1.o.output - 2).props(hide=True)}).props(width=231.75)
            sp_invert_centrosymmetric_matrix = SPInvertCentrosymmetricMatrix(Size=reroute_4, Matrix=sp_replace_line_in_matrix_1).props(width=220.0, warning_propagation="NONE")
            sp_invert_matrix_lu_gaussian_elimination = SPInvertMatrixLUGaussianElimination(Size=reroute_4, Matrix=sp_replace_line_in_matrix_1).props(width=220.0, warning_propagation="NONE")
            switch_3 = is_symmetric.switch.float(sp_invert_matrix_lu_gaussian_elimination, sp_invert_centrosymmetric_matrix)
        (
            SPEvaluateBezierFromBasis(Geom=set_position, Size=integer_math, Basis=switch_3)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (210.28, -168.36), "Frame.001", (("A", "Index.001", "Index"), ("B", "Integer Math.014", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (246.11, -30.35), "Frame.006", (("A", "Index.005", "Index"), )),
            "Compare.006": ("FunctionNodeCompare", (1017.86, -704.73), "Frame.006", (("A", "Index.007", "Index"), ("B", "Reroute.017", "Output"), )),
            "Compare.007": ("FunctionNodeCompare", (1018.21, -531.7), "Frame.006", (("A", "Index.007", "Index"), )),
            "Compare.008": ("FunctionNodeCompare", (242.39, -314.95), "Frame.006", (("A", "Index.005", "Index"), ("B", "Reroute.017", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-178.32, 111.2), None, (("Geometry", "Group Input", "Geometry"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (1067.92, -164.62), "Frame.006", (("Index", "Switch.009", "Output"), ("Value", "Position.004", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (586.56, -369.77), "Frame.005", (("Index", "Integer Math.022", "Value"), ("Value", "Index Switch.001", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (407.22, -76.21), "Frame.001", (("Mesh", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (587.11, -50.15), "Frame.001", (("Mesh", "Extrude Mesh", "Mesh"), ("Selection", "Extrude Mesh", "Top"), )),
            "Frame.001": ("NodeFrame", (888.35, 708.24), None, ()),
            "Frame.005": ("NodeFrame", (1029.71, -826.53), None, ()),
            "Frame.006": ("NodeFrame", (1083.71, 95.82), None, ()),
            "Group Input": ("NodeGroupInput", (-829.03, 119.12), None, ()),
            "Group Output": ("NodeGroupOutput", (4846.26, -41.15), None, (("Geometry", "Group.005", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (3623.33, 417.96), None, (("Basis", "Switch", "Output"), ("Geom", "Set Position.002", "Geometry"), ("Size", "Integer Math.004", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (1460.68, -262.12), "Frame.005", (("Matrix", "Reroute.021", "Output"), ("Size", "Reroute", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1461.41, -129.51), "Frame.005", (("Matrix", "Reroute.021", "Output"), ("Size", "Reroute", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (650.58, -843.22), None, (("CP Count", "Integer Math.004", "Value"), ("Parameter", "Group Input", "Parameter"), ("Use Custom Parameter", "Group Input", "Use Custom Parameter"), ("t Count", "Integer Math.004", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (213.58, -314.21), "Frame.005", (("Index", "Index.008", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (44.26, -217.47), "Frame.001", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.23, -206.92), "Frame.006", ()),
            "Index.007": ("GeometryNodeInputIndex", (789.39, -743.27), "Frame.006", ()),
            "Index.008": ("GeometryNodeInputIndex", (30.25, -368.89), "Frame.005", ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (326.98, 58.18), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (30.34, -294.0), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (244.98, -474.13), "Frame.006", (("Value", "Index.005", "Index"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (100.35, -770.43), "Frame.006", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (244.09, -183.71), "Frame.006", (("Value", "Index.005", "Index"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (419.33, -440.86), "Frame.005", (("Value", "Integer Math.023", "Value"), ("Value#1", "Index.008", "Index"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (200.02, -254.2), "Frame.005", (("Value", "Reroute.028", "Output"), )),
            "Integer Math.024": ("FunctionNodeIntegerMath", (530.22, -254.94), "Frame.005", (("Value", "Reroute.028", "Output"), )),
            "Math.003": ("ShaderNodeMath", (282.16, -669.57), "Frame.006", (("Value#1", "Integer Math.020", "Value"), )),
            "Position.004": ("GeometryNodeInputPosition", (875.93, -136.06), "Frame.006", ()),
            "Reroute": ("NodeReroute", (1359.99, -247.24), "Frame.005", (("Input", "Reroute.029", "Output"), )),
            "Reroute.003": ("NodeReroute", (375.24, -187.79), "Frame.005", (("Input", "Reroute.028", "Output"), )),
            "Reroute.016": ("GeometryNodeGroup", (472.74, -50.18), "Frame.005", (("Matrix", "Group.010", "Value"), ("New Line", "Index Switch.001", "Output"), ("n", "Reroute.003", "Output"), )),
            "Reroute.017": ("NodeReroute", (44.22, -704.57), "Frame.006", (("Input", "Domain Size", "Point Count"), )),
            "Reroute.021": ("GeometryNodeGroup", (899.38, -75.4), "Frame.005", (("Line Position", "Integer Math.024", "Value"), ("Matrix", "Reroute.016", "Output"), ("New Line", "Evaluate at Index.003", "Value"), ("n", "Reroute.029", "Output"), )),
            "Reroute.028": ("NodeReroute", (78.19, -170.82), "Frame.005", (("Input", "Integer Math.004", "Value"), )),
            "Reroute.029": ("NodeReroute", (838.75, -198.94), "Frame.005", (("Input", "Reroute.003", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1596.45, -251.93), "Frame.006", (("Geometry", "Extrude Mesh.001", "Mesh"), ("Position", "Switch.008", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1744.56, -53.45), "Frame.005", (("False", "Group.009", "Inverted Matrix"), ("Switch", "Group Input", "Is Symmetric"), ("True", "Group.008", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (499.98, -55.96), "Frame.006", (("False", "Index.005", "Index"), ("Switch", "Compare.005", "Result"), ("True", "Integer Math.021", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (1250.35, -239.67), "Frame.006", (("False", "Evaluate at Index.002", "Value"), ("Switch", "Compare.007", "Result"), ("True", "Vector Math.009", "Vector"), )),
            "Switch.008": ("GeometryNodeSwitch", (1427.5, -360.37), "Frame.006", (("False", "Switch.007", "Output"), ("Switch", "Compare.006", "Result"), ("True", "Vector Math.010", "Vector"), )),
            "Switch.009": ("GeometryNodeSwitch", (787.09, -222.36), "Frame.006", (("False", "Switch.006", "Output"), ("Switch", "Compare.008", "Result"), ("True", "Integer Math.019", "Value"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (505.42, -555.32), "Frame.006", (("Scale", "Math.003", "Value"), ("Vector", "Group Input", "Derivative at 0"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (514.98, -689.0), "Frame.006", (("Scale", "Math.003", "Value"), ("Vector", "Group Input", "Derivative at 1"), )),
        }