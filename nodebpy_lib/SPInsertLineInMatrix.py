from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInsertLineInMatrix(CustomGeometryGroup):
    _name = "SP - Insert Line in matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_insert_line_in_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        matrix = tree.inputs.float("Matrix", 0.0)
        m = tree.inputs.integer("m", 0, min_value=1, structure_type="SINGLE", force_non_field=True)
        n = tree.inputs.integer("n", 0, min_value=1, structure_type="SINGLE", force_non_field=True)
        new_line = tree.inputs.float("New Line", 0.0)
        line_position = tree.inputs.integer("Line Position", 0, min_value=1)
        output = tree.outputs.float("Output")
        m_1 = tree.outputs.integer("m", min_value=1)
        n_1 = tree.outputs.integer("n", min_value=1)

        with g.Frame("Offset tail"):
            index = g.Index()
            integer_math = (n * line_position).props(hide=True)
            evaluate_at_index = matrix.point.at((g.Index() > integer_math).switch.integer(index, (index.o.index - n).props(hide=True)))
        m + 1 >> m_1
        evaluate_at_index_1 = new_line.point.at(g.Index().o.index - integer_math)
        with g.Frame("Insert"):
            (
                g.Compare.integer.equal((g.Index().o.index // n).props(hide=True), line_position).o.result.switch.float(evaluate_at_index, evaluate_at_index_1)
                >> output
            )

        n >> n_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (419.61, -36.01), "Frame.001", (("A", "Index.001", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (390.28, -36.26), "Frame", (("A", "Integer Math.003", "Value"), ("B", "Group Input", "Line Position"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (809.22, -176.19), "Frame.001", (("Index", "Switch", "Output"), ("Value", "Group Input", "Matrix"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (412.51, -227.37), None, (("Index", "Integer Math.004", "Value"), ("Value", "Group Input", "New Line"), )),
            "Frame": ("NodeFrame", (276.88, 585.04), None, ()),
            "Frame.001": ("NodeFrame", (-273.18, 334.62), None, ()),
            "Group Input": ("NodeGroupInput", (-440.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1295.19, -3.76), None, (("Output", "Switch.001", "Output"), ("m", "Integer Math.001", "Value"), ("n", "Group Input", "n"), )),
            "Index": ("GeometryNodeInputIndex", (250.44, -190.47), "Frame.001", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.17, -61.95), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.31, -85.81), "Frame", ()),
            "Index.003": ("GeometryNodeInputIndex", (-55.64, -304.93), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (254.02, -142.16), "Frame.001", (("Value", "Group Input", "n"), ("Value#1", "Group Input", "Line Position"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (0.68, -23.46), None, (("Value", "Group Input", "m"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (412.07, -241.69), "Frame.001", (("Value", "Index", "Index"), ("Value#1", "Group Input", "n"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (232.72, -128.61), "Frame", (("Value", "Index.002", "Index"), ("Value#1", "Group Input", "n"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (222.94, -283.51), None, (("Value", "Index.003", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (630.16, -110.39), "Frame.001", (("False", "Index", "Index"), ("Switch", "Compare", "Result"), ("True", "Integer Math.002", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (581.98, -61.63), "Frame", (("False", "Evaluate at Index", "Value"), ("Switch", "Compare.001", "Result"), ("True", "Evaluate at Index.001", "Value"), )),
        }