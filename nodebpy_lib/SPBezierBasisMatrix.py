from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPBinomialCoefficient import SPBinomialCoefficient
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPBezierBasisMatrix(CustomGeometryGroup):
    _name = "SP - Bezier Basis Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_bezier_basis_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        t_count = tree.inputs.integer("t Count", 0)
        cp_count = tree.inputs.integer("CP Count", 0)
        use_custom_parameter = tree.inputs.boolean("Use Custom Parameter", True)
        parameter = tree.inputs.float("Parameter", 0.0, hide_value=True)
        value = tree.outputs.float("Value")

        index = g.Index()
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": cp_count}, Index=index)
        reroute = g.Reroute(input=cp_count).props(width=19.0)
        integer_math = (reroute.o.output - 1).props(label="Degree", hide=True)
        reroute_1 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        sp_binomial_coefficient = SPBinomialCoefficient(n=integer_math, k=g.Reroute(input=reroute_1.o.output).props(width=19.0)).props(width=156.77)
        switch = use_custom_parameter.switch.float(SPGridUVMap(**{"U Count": cp_count, "V Count": t_count}, Index=index).o.uv_map.y, parameter.point.at(sp_grid_coordinates.o.index_v))
        reroute_2 = g.Reroute(input=switch).props(width=19.0)
        math_1 = ((1.0 - reroute_2).props(label="1-", hide=True) ** (integer_math - reroute_1).props(hide=True)).props(width=100.0, hide=True)
        math_2 = (sp_binomial_coefficient.o.output * (math_1 * (reroute_2.o.output ** reroute_1).props(hide=True)).props(hide=True)).props(hide=True)
        (
            g.Points(count=(g.Reroute(input=t_count).props(width=19.0).o.output * reroute).props(hide=True), radius=0.0).props(hide=True)
            >> g.SampleIndex.point.float(value=math_2, index=g.Index())
            >> value
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-328.54, -204.56), None, (("Index", "Group", "Index V"), ("Value", "Group Input", "Parameter"), )),
            "Group": ("GeometryNodeGroup", (-540.0, -326.88), None, (("Index", "Index.004", "Index"), ("U Count", "Group Input", "CP Count"), )),
            "Group Input": ("NodeGroupInput", (-990.52, 8.97), None, ()),
            "Group Output": ("NodeGroupOutput", (1138.53, 27.55), None, (("Value", "Sample Index", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (505.76, -0.49), None, (("k", "Reroute.016", "Output"), ("n", "Integer Math", "Value"), )),
            "Group.002": ("GeometryNodeGroup", (-558.17, -542.58), None, (("Index", "Index.004", "Index"), ("U Count", "Group Input", "CP Count"), ("V Count", "Group Input", "t Count"), )),
            "Index": ("GeometryNodeInputIndex", (932.04, -214.57), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (-860.27, -542.75), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-122.98, -56.97), None, (("Value", "Reroute.003", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (100.5, -221.84), None, (("Value", "Integer Math", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-485.74, -125.79), None, (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.003", "Output"), )),
            "Math.001": ("ShaderNodeMath", (103.65, -177.3), None, (("Value#1", "Reroute.004", "Output"), )),
            "Math.002": ("ShaderNodeMath", (264.2, -200.62), None, (("Value", "Math.001", "Value"), ("Value#1", "Integer Math.001", "Value"), )),
            "Math.004": ("ShaderNodeMath", (382.22, -325.12), None, (("Value", "Math.002", "Value"), ("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (146.93, -336.84), None, (("Value", "Reroute.004", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.006": ("ShaderNodeMath", (725.79, -206.1), None, (("Value", "Group.001", "Output"), ("Value#1", "Math.004", "Value"), )),
            "Points": ("GeometryNodePoints", (-317.04, -118.33), None, (("Count", "Integer Math.002", "Value"), )),
            "Reroute.002": ("NodeReroute", (-562.11, -29.01), None, (("Input", "Group Input", "t Count"), )),
            "Reroute.003": ("NodeReroute", (-555.75, -53.55), None, (("Input", "Group Input", "CP Count"), )),
            "Reroute.004": ("NodeReroute", (51.91, -273.71), None, (("Input", "Switch", "Output"), )),
            "Reroute.015": ("NodeReroute", (60.86, -295.94), None, (("Input", "Group", "Index U"), )),
            "Reroute.016": ("NodeReroute", (408.5, -294.81), None, (("Input", "Reroute.015", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (933.28, -10.27), None, (("Geometry", "Points", "Points"), ("Index", "Index", "Index"), ("Value", "Math.006", "Value"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-386.78, -555.94), None, (("Vector", "Group.002", "UV Map"), )),
            "Switch": ("GeometryNodeSwitch", (-126.82, -166.77), None, (("False", "Separate XYZ", "Y"), ("Switch", "Group Input", "Use Custom Parameter"), ("True", "Evaluate at Index", "Value"), )),
        }