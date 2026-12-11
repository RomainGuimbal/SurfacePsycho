from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseDegreeBezierPatchIntern import SPRaiseDegreeBezierPatchIntern


class SPBezierPatchPartialDerivativeCP(CustomGeometryGroup):
    _name = "SP - Bezier Patch Partial Derivative CP"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_bezier_patch_partial_derivative_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, default_input="POSITION")
        geometry = tree.outputs.geometry("Geometry")
        partial_derivative_u_cp = tree.outputs.vector("Partial Derivative U CP")
        geometry_1 = tree.outputs.geometry("Geometry")
        partial_derivative_v_cp = tree.outputs.vector("Partial Derivative V CP")

        index = g.Index()
        position_1 = g.Position()
        reroute = g.Reroute(input=v_count).props(label="V Count", width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(label="U count", width=19.0)
        reroute_2 = g.Reroute(input=position).props(width=19.0)
        _reroute_3 = g.Reroute().props(label="I don't know why but this isn't the same", width=19.0)
        reroute_4 = g.Reroute(input=control_geom).props(width=19.0)
        with g.Frame():
            _reroute_5 = g.Reroute().props(label="TODO Make elevation optionnal", width=19.0)
            reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("Partial Derivative V"):
                reroute_8 = g.Reroute(input=(reroute_6.o.output - 1).props(label="Degree")).props(label="V Degree", width=19.0)
                vector_math = (g.Position().o.position.point.at((g.Index().o.index + reroute_7).props(hide=True)) - reroute_2).props(label="P_i+1 - P_i")
                vector_math_1 = (vector_math * reroute_8).props(label="*n")
            reroute_9 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            grid = g.Grid(vertices_x=g.Reroute(input=reroute_10.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_9.o.output).props(width=19.0))
            sp_raise_degree_bezier_patch_intern = SPRaiseDegreeBezierPatchIntern(Geometry=grid, **{"U Count": reroute_9, "V Count": reroute_10, "U|V": True}, Position=g.SampleIndex.point.vector(reroute_4, vector_math_1, g.Index()).props(hide=True)).props(width=274.49)
        with g.Frame():
            reroute_11 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("Partial Derivative U"):
                index_1 = g.Index()
                reroute_13 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                reroute_14 = g.Reroute(input=(reroute_12.o.output - 1).props(label="Degree")).props(label="U Degree", width=19.0)
                integer_math = (index_1.o.index + (index_1.o.index // reroute_14).props(hide=True)).props(hide=True)
                reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
                vector_math_2 = (reroute_13.o.output.point.at((integer_math + 1).props(hide=True)) - reroute_13.o.output.point.at(integer_math)).props(label="P_i+1 - P_i")
                vector_math_3 = (vector_math_2 * reroute_15).props(label="*n")
            reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            grid_1 = g.Grid(vertices_x=g.Reroute(input=reroute_11.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_16.o.output).props(width=19.0))
            sp_raise_degree_bezier_patch_intern_1 = SPRaiseDegreeBezierPatchIntern(Geometry=grid_1, **{"U Count": reroute_16, "V Count": reroute_11}, Position=g.SampleIndex.point.vector(reroute_4, vector_math_3, g.Index()).props(hide=True)).props(width=274.49)
        with g.Frame():
            _warning = g.Warning.warning(g.SampleIndex.point.boolean(reroute_4, g.NamedAttribute.float("Weight").o.exists), "Weights NOT supported for Bezier patch exact normals").props(width=310.84)
        _reroute_17 = g.Reroute().props(label="as same length geom", width=19.0)
        reroute_18 = g.Reroute(input=sp_raise_degree_bezier_patch_intern.o.geometry).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_18, position_1, index)
        sample_index_1 = g.SampleIndex.point.vector(sp_raise_degree_bezier_patch_intern_1, position_1, index)

        sp_raise_degree_bezier_patch_intern_1 >> geometry
        sample_index_1 >> partial_derivative_u_cp
        reroute_18 >> geometry_1
        sample_index >> partial_derivative_v_cp

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (429.94, -140.08), "Frame.001", (("Index", "Integer Math.001", "Value"), ("Value", "Position.002", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (682.06, -207.8), "Frame.003", (("Index", "Integer Math.011", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (684.03, -364.98), "Frame.003", (("Index", "Integer Math.004", "Value"), ("Value", "Reroute", "Output"), )),
            "Frame": ("NodeFrame", (468.12, 926.51), None, ()),
            "Frame.001": ("NodeFrame", (43.88, -48.49), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (559.65, 163.94), None, ()),
            "Frame.003": ("NodeFrame", (69.76, -30.18), "Frame", ()),
            "Frame.004": ("NodeFrame", (1579.24, -297.53), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (1208.05, -50.04), "Frame.002", (("Vertices X", "Reroute.024", "Output"), ("Vertices Y", "Reroute.025", "Output"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (1519.77, -165.46), "Frame", (("Vertices X", "Reroute.031", "Output"), ("Vertices Y", "Reroute.032", "Output"), )),
            "Group": ("GeometryNodeGroup", (1694.63, -196.61), "Frame", (("Geometry", "Grid.001", "Mesh"), ("Position", "Sample Index.002", "Value"), ("U Count", "Reroute.030", "Output"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-54.04, 323.99), None, ()),
            "Group Output": ("NodeGroupOutput", (2991.48, 465.33), None, (("Geometry", "Group", "Geometry"), ("Geometry#1", "Reroute.005", "Output"), ("Partial Derivative U CP", "Sample Index.004", "Value"), ("Partial Derivative V CP", "Sample Index.005", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (1386.51, -46.29), "Frame.002", (("Geometry", "Grid", "Mesh"), ("Position", "Sample Index", "Value"), ("U Count", "Reroute.022", "Output"), ("V Count", "Reroute.021", "Output"), )),
            "Index.004": ("GeometryNodeInputIndex", (30.17, -191.39), "Frame.001", ()),
            "Index.007": ("GeometryNodeInputIndex", (56.68, -323.12), "Frame.003", ()),
            "Index.008": ("GeometryNodeInputIndex", (2414.04, 220.02), None, ()),
            "Index.010": ("GeometryNodeInputIndex", (1170.97, -308.77), "Frame.002", ()),
            "Index.011": ("GeometryNodeInputIndex", (1431.09, -457.9), "Frame", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.13, -255.61), "Frame.001", (("Value", "Index.004", "Index"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.09, -36.27), "Frame.003", (("Value", "Reroute.034", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (466.67, -363.88), "Frame.003", (("Value", "Index.007", "Index"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (279.1, -379.44), "Frame.003", (("Value", "Index.007", "Index"), ("Value#1", "Reroute.023", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (50.06, -36.2), "Frame.001", (("Value", "Reroute.011", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (468.51, -313.78), "Frame.003", (("Value", "Integer Math.004", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.07, -111.07), "Frame.004", ()),
            "Position": ("GeometryNodeInputPosition", (2415.41, 281.63), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (237.18, -169.32), "Frame.001", ()),
            "Reroute": ("NodeReroute", (619.43, -408.28), "Frame.003", (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (150.08, 244.48), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.002": ("NodeReroute", (149.53, 264.63), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.003": ("NodeReroute", (967.53, 213.84), None, (("Input", "Group Input", "Position"), )),
            "Reroute.004": ("NodeReroute", (1443.77, -223.14), "Frame", (("Input", "Reroute.033", "Output"), )),
            "Reroute.005": ("NodeReroute", (2630.58, 157.88), None, (("Input", "Group.002", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (2815.31, 646.58), None, ()),
            "Reroute.007": ("NodeReroute", (1506.0, 238.97), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.008": ("NodeReroute", (2976.83, 646.32), None, ()),
            "Reroute.009": ("NodeReroute", (1475.24, -380.11), "Frame.002", ()),
            "Reroute.011": ("NodeReroute", (35.21, -66.24), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.012": ("NodeReroute", (56.76, -35.21), "Frame.002", (("Input", "Reroute.002", "Output"), )),
            "Reroute.014": ("NodeReroute", (1028.79, -163.5), "Frame.003", (("Input", "Reroute.023", "Output"), )),
            "Reroute.021": ("NodeReroute", (1055.46, -66.27), "Frame.002", (("Input", "Reroute.035", "Output"), )),
            "Reroute.022": ("NodeReroute", (1054.99, -46.34), "Frame.002", (("Input", "Reroute.012", "Output"), )),
            "Reroute.023": ("NodeReroute", (211.8, -156.5), "Frame.003", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.024": ("NodeReroute", (1172.32, -178.9), "Frame.002", (("Input", "Reroute.021", "Output"), )),
            "Reroute.025": ("NodeReroute", (1177.64, -161.28), "Frame.002", (("Input", "Reroute.022", "Output"), )),
            "Reroute.030": ("NodeReroute", (1441.05, -196.45), "Frame", (("Input", "Reroute.014", "Output"), )),
            "Reroute.031": ("NodeReroute", (1484.89, -287.57), "Frame", (("Input", "Reroute.004", "Output"), )),
            "Reroute.032": ("NodeReroute", (1482.83, -256.82), "Frame", (("Input", "Reroute.030", "Output"), )),
            "Reroute.033": ("NodeReroute", (35.21, -201.53), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.034": ("NodeReroute", (43.69, -167.2), "Frame", (("Input", "Reroute.002", "Output"), )),
            "Reroute.035": ("NodeReroute", (777.96, -105.9), "Frame.001", (("Input", "Integer Math.006", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1173.09, -267.75), "Frame.002", (("Geometry", "Reroute.007", "Output"), ("Index", "Index.010", "Index"), ("Value", "Vector Math.003", "Vector"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (227.24, -30.07), "Frame.004", (("Geometry", "Reroute.007", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1434.73, -417.9), "Frame", (("Geometry", "Reroute.007", "Output"), ("Index", "Index.011", "Index"), ("Value", "Vector Math.005", "Vector"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2699.16, 406.42), None, (("Geometry", "Group", "Geometry"), ("Index", "Index.008", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2690.0, 180.19), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Index.008", "Index"), ("Value", "Position", "Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (607.54, -163.53), "Frame.001", (("Vector", "Evaluate at Index.002", "Value"), ("Vector#1", "Reroute.003", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (797.03, -115.01), "Frame.001", (("Scale", "Reroute.035", "Output"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (877.53, -288.81), "Frame.003", (("Vector", "Evaluate at Index.003", "Value"), ("Vector#1", "Evaluate at Index.004", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1053.25, -291.18), "Frame.003", (("Scale", "Reroute.014", "Output"), ("Vector", "Vector Math.004", "Vector"), )),
            "Warning": ("GeometryNodeWarning", (407.76, -43.64), "Frame.004", (("Show", "Sample Index.001", "Value"), )),
        }