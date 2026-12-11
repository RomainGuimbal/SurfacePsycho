from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPUniformParametrizationALT(CustomGeometryGroup):
    _name = "SP - Uniform Parametrization ALT"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_uniform_parametrization", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        degree = tree.inputs.integer("Degree", 1, structure_type="SINGLE", force_non_field=True)
        normalize = tree.inputs.boolean("Normalize", True, structure_type="SINGLE", force_non_field=True)
        value = tree.outputs.float("Value")

        domain_size = g.DomainSize(input).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame("Range"):
            reroute = g.Reroute(input=degree).props(width=19.0)
            integer_math = (3 + domain_size.o.point_count - (reroute.o.output + reroute).props(hide=True)).props(hide=True)
        reroute_1 = g.Reroute(input=degree).props(width=19.0)
        with g.Frame("First part"):
            math_1 = g.Index().o.index / reroute_1
        with g.Frame("Mid part"):
            index = g.Index()
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            switch = (index >= reroute_2).switch.float(math_1, index.o.index - (reroute_2.o.output - 1).props(hide=True))
        with g.Frame("Last part"):
            switch_1 = (g.Index() >= (domain_size.o.point_count - degree).props(hide=True)).switch.float(switch, integer_math - ((domain_size.o.point_count - 1).props(hide=True) - g.Index()) / degree)
        with g.Frame("Normalize"):
            reroute_3 = g.Reroute(input=switch_1).props(width=19.0)
            normalize.switch.float(reroute_3, reroute_3.o.output / integer_math) >> value
        viewer = g.Viewer()
        viewer.items.geometry(input, "Input")
        viewer.items.float(reroute_3, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (283.1, -36.26), "Frame.002", (("A", "Index.002", "Index"), ("B", "Reroute.002", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (864.76, -38.1), "Frame.003", (("A", "Index.003", "Index"), ("B", "Integer Math.003", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-250.73, -207.6), None, (("Geometry", "Group Input", "Input"), )),
            "Frame": ("NodeFrame", (1730.63, -32.26), None, ()),
            "Frame.001": ("NodeFrame", (376.41, 1041.39), None, ()),
            "Frame.002": ("NodeFrame", (432.18, 758.68), None, ()),
            "Frame.003": ("NodeFrame", (160.94, 380.68), None, ()),
            "Frame.004": ("NodeFrame", (-1.43, -201.67), None, ()),
            "Group Input": ("NodeGroupInput", (-486.35, -63.25), None, ()),
            "Group Output": ("NodeGroupOutput", (2246.62, -41.45), None, (("Value", "Switch.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (33.64, -184.44), "Frame.003", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.14, -36.01), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (106.45, -216.51), "Frame.002", ()),
            "Index.003": ("GeometryNodeInputIndex", (683.24, -36.09), "Frame.003", ()),
            "Integer Math.003": ("FunctionNodeIntegerMath", (674.6, -111.75), "Frame.003", (("Value", "Domain Size", "Point Count"), ("Value#1", "Group Input", "Degree"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.0, -133.27), "Frame.003", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (209.88, -88.04), "Frame.003", (("Value", "Integer Math.004", "Value"), ("Value#1", "Index", "Index"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (60.33, -36.08), "Frame.004", (("Value#1", "Domain Size", "Point Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (254.18, -156.13), "Frame.004", (("Value", "Integer Math.006", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (64.15, -178.61), "Frame.004", (("Value", "Reroute.005", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (265.47, -199.94), "Frame.002", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.011", "Value"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (101.62, -292.98), "Frame.002", (("Value", "Reroute.002", "Output"), )),
            "Math": ("ShaderNodeMath", (706.23, -208.58), "Frame.003", (("Value", "Integer Math.007", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.002": ("ShaderNodeMath", (72.88, -116.63), "Frame", (("Value", "Reroute.001", "Output"), ("Value#1", "Integer Math.007", "Value"), )),
            "Math.003": ("ShaderNodeMath", (506.51, -190.26), "Frame.003", (("Value", "Integer Math.005", "Value"), ("Value#1", "Group Input", "Degree"), )),
            "Math.004": ("ShaderNodeMath", (230.68, -81.28), "Frame.001", (("Value", "Index.001", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Reroute": ("NodeReroute", (19.58, 580.37), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.001": ("NodeReroute", (35.21, -58.57), "Frame", (("Input", "Switch.001", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -178.76), "Frame.002", (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (35.21, -182.52), "Frame.004", (("Input", "Group Input", "Degree"), )),
            "Switch": ("GeometryNodeSwitch", (466.71, -82.22), "Frame.002", (("False", "Math.004", "Value"), ("Switch", "Compare", "Result"), ("True", "Integer Math.010", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (1080.23, -52.75), "Frame.003", (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Math", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (305.67, -35.84), "Frame", (("False", "Reroute.001", "Output"), ("Switch", "Group Input", "Normalize"), ("True", "Math.002", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (2197.29, 106.12), None, (("Input", "Group Input", "Input"), ("Output", "Reroute.001", "Output"), )),
        }