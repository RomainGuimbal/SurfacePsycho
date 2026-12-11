from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPUniformParametrizationALT2(CustomGeometryGroup):
    _name = "SP - Uniform Parametrization ALT 2"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_uniform_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        degree = tree.inputs.integer("Degree", 1)
        value = tree.outputs.float("Value")

        domain_size = g.DomainSize(input).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        index = g.Index()
        index_1 = g.Index()
        reroute = g.Reroute(input=g.Reroute(input=degree).props(width=19.0).o.output).props(width=19.0)
        integer_math = g.IntegerMath(value=index_1 > (domain_size.o.point_count - reroute).props(hide=True), value_001=index_1 > reroute)
        reroute_1 = g.Reroute(input=g.Reroute(input=domain_size.o.point_count).props(width=19.0).o.output).props(width=19.0)
        integer_math_1 = (reroute_1.o.output - ((degree + degree).props(hide=True) + 1).props(hide=True)).props(hide=True)
        index_switch = g.IndexSwitch.float(integer_math, (0.0, (index.o.index / integer_math_1).props(hide=True), 1.0))
        reroute_2 = g.Reroute(input=g.Reroute(input=input).props(width=19.0).o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute_2, index_switch, g.Reroute(input=index.o.index).props(width=19.0)).props(hide=True)
        viewer = g.Viewer()
        viewer.items.geometry(g.Reroute(input=reroute_2.o.output).props(width=19.0), "Input")
        viewer.items.float(sample_index.o.value.point.at(g.Index().o.index + 1) - sample_index, "Value")

        sample_index >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (338.44, -108.48), None, (("A", "Index.001", "Index"), ("B", "Reroute.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (338.44, 87.11), None, (("A", "Index.001", "Index"), ("B", "Integer Math.001", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-66.56, 26.81), None, (("Geometry", "Group Input", "Input"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1160.94, 136.09), None, (("Index", "Integer Math.005", "Value"), ("Value", "Sample Index", "Value"), )),
            "Group Input": ("NodeGroupInput", (-294.06, -56.7), None, ()),
            "Group Output": ("NodeGroupOutput", (1585.76, -298.98), None, (("Value", "Sample Index", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (338.44, -426.19), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (730.94, -38.42), None, (("1", "Math", "Value"), ("Index", "Integer Math.004", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (148.44, -84.66), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (730.94, 332.09), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (338.44, -347.37), None, (("Value", "Reroute.003", "Output"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (148.44, 26.81), None, (("Value", "Domain Size", "Point Count"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-66.56, -380.89), None, (("Value", "Group Input", "Degree"), ("Value#1", "Group Input", "Degree"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (148.44, -380.89), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (528.44, 4.1), None, (("Value", "Compare.001", "Result"), ("Value#1", "Compare", "Result"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (958.44, 136.09), None, (("Value", "Index.002", "Index"), )),
            "Math": ("ShaderNodeMath", (528.44, -347.37), None, (("Value", "Index", "Index"), ("Value#1", "Integer Math", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1350.94, 55.6), None, (("Value", "Evaluate at Index", "Value"), ("Value#1", "Sample Index", "Value"), )),
            "Reroute": ("NodeReroute", (-66.56, -239.37), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.001": ("NodeReroute", (73.44, -239.37), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (148.44, -318.81), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.003": ("NodeReroute", (288.44, -318.81), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (870.94, -460.91), None, (("Input", "Index", "Index"), )),
            "Reroute.007": ("NodeReroute", (-66.56, 232.32), None, (("Input", "Group Input", "Input"), )),
            "Reroute.008": ("NodeReroute", (870.94, 232.32), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.009": ("NodeReroute", (1490.94, 232.32), None, (("Input", "Reroute.008", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (958.44, -102.43), None, (("Geometry", "Reroute.008", "Output"), ("Index", "Reroute.004", "Output"), ("Value", "Index Switch", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1553.44, 114.4), None, (("Input", "Reroute.009", "Output"), ("Value", "Math.001", "Value"), )),
        }