from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPNURBSTBounds(CustomGeometryGroup):
    _name = "SP - NURBS t bounds"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_nurbs_t_bounds", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        degree = tree.inputs.integer("Degree", 0)
        unique_knot = tree.inputs.float("Unique knot", 0.0)
        multiplicity = tree.inputs.integer("Multiplicity", 0)
        multiplicity_length = tree.inputs.integer("Multiplicity Length", 0)
        min_t = tree.outputs.float("Min t")
        max_t = tree.outputs.float("Max t")

        reroute = g.Reroute(input=unique_knot).props(width=19.0)
        reroute_1 = g.Reroute(input=degree).props(width=19.0)
        reroute_2 = g.Reroute(input=multiplicity).props(width=19.0)
        integer_math = (reroute_1.o.output - (reroute_2.o.output.point.at() - 1).props(hide=True)).props(hide=True)
        reroute.o.output.point.at(integer_math) >> min_t
        integer_math_1 = (reroute_2.o.output.point.at((multiplicity_length - 1).props(hide=True)) - 1).props(hide=True)
        integer_math_2 = (reroute_2.o.output.point.total() - (reroute_1.o.output + integer_math_1).props(hide=True)).props(hide=True)
        reroute.o.output.point.at(integer_math_2) >> max_t

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (115.88, 224.67), None, (("Value", "Reroute.025", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-261.67, -7.79), None, (("Value", "Reroute.025", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (494.7, 117.96), None, (("Index", "Integer Math.003", "Value"), ("Value", "Reroute.015", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (496.14, -43.3), None, (("Index", "Integer Math.005", "Value"), ("Value", "Reroute.015", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (-265.53, -170.27), None, (("Index", "Integer Math.006", "Value"), ("Value", "Reroute.025", "Output"), )),
            "Group Input": ("NodeGroupInput", (-741.75, 182.76), None, ()),
            "Group Output": ("NodeGroupOutput", (716.33, 0.0), None, (("Max t", "Evaluate at Index.002", "Value"), ("Min t", "Evaluate at Index.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (105.71, 5.62), None, (("Value", "Reroute.024", "Output"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-86.33, -43.15), None, (("Value", "Evaluate at Index", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (289.23, -133.57), None, (("Value", "Accumulate Field", "Total"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-456.62, -258.96), None, (("Value", "Group Input", "Multiplicity Length"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (-87.04, -194.78), None, (("Value", "Evaluate at Index.003", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (114.44, -141.33), None, (("Value", "Reroute.024", "Output"), ("Value#1", "Integer Math.007", "Value"), )),
            "Reroute.015": ("NodeReroute", (398.07, 90.6), None, (("Input", "Group Input", "Unique knot"), )),
            "Reroute.024": ("NodeReroute", (-24.1, 133.34), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.025": ("NodeReroute", (-421.19, 92.31), None, (("Input", "Group Input", "Multiplicity"), )),
        }