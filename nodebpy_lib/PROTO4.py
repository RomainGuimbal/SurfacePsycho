from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTO4(CustomGeometryGroup):
    _name = "PROTO 4"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_004", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), hide_value=True, subtype="XYZ")
        u_count = tree.inputs.integer("U Count", 0, min_value=0)
        v = tree.inputs.integer("V", 0, min_value=0)
        n_0 = tree.outputs.vector("0")
        n_1 = tree.outputs.vector("1")
        n_2 = tree.outputs.vector("2")
        n_3 = tree.outputs.vector("3")
        n_4 = tree.outputs.vector("4")
        n_5 = tree.outputs.vector("5")
        n_6 = tree.outputs.vector("6")
        n_7 = tree.outputs.vector("7")
        n_8 = tree.outputs.vector("8")
        n_9 = tree.outputs.vector("9")
        n_10 = tree.outputs.vector("10")
        n_11 = tree.outputs.vector("11")
        n_12 = tree.outputs.vector("12")

        reroute = g.Reroute(input=vector).props(width=16.0)
        reroute_1 = g.Reroute(input=g.Math.multiply(u_count, v).o.value).props(width=16.0)
        reroute.o.output.point.at(0.0 + reroute_1) >> n_0
        reroute.o.output.point.at(1.0 + reroute_1) >> n_1
        reroute.o.output.point.at(2.0 + reroute_1) >> n_2
        reroute.o.output.point.at(3.0 + reroute_1) >> n_3
        reroute.o.output.point.at(4.0 + reroute_1) >> n_4
        reroute.o.output.point.at(5.0 + reroute_1) >> n_5
        reroute.o.output.point.at(6.0 + reroute_1) >> n_6
        reroute.o.output.point.at(7.0 + reroute_1) >> n_7
        reroute.o.output.point.at(8.0 + reroute_1) >> n_8
        reroute.o.output.point.at(9.0 + reroute_1) >> n_9
        reroute.o.output.point.at(10.0 + reroute_1) >> n_10
        reroute.o.output.point.at(11.0 + reroute_1) >> n_11
        reroute.o.output.point.at(12.0 + reroute_1) >> n_12

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (2.03, 859.84), None, (("Index", "Math", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (2.03, 718.61), None, (("Index", "Math.001", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (2.03, 577.37), None, (("Index", "Math.002", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (2.03, 436.14), None, (("Index", "Math.003", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (2.03, 294.9), None, (("Index", "Math.004", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (2.03, 153.67), None, (("Index", "Math.005", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (0.31, 3.42), None, (("Index", "Math.006", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (0.31, -137.82), None, (("Index", "Math.007", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.008": ("GeometryNodeFieldAtIndex", (0.31, -279.06), None, (("Index", "Math.008", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.009": ("GeometryNodeFieldAtIndex", (0.31, -420.29), None, (("Index", "Math.009", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.010": ("GeometryNodeFieldAtIndex", (0.31, -561.53), None, (("Index", "Math.010", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.011": ("GeometryNodeFieldAtIndex", (0.31, -702.76), None, (("Index", "Math.011", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.012": ("GeometryNodeFieldAtIndex", (-2.03, -859.84), None, (("Index", "Math.012", "Value"), ("Value", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-750.65, 13.32), None, ()),
            "Group Output": ("NodeGroupOutput", (331.98, 168.2), None, (("0", "Evaluate at Index", "Value"), ("1", "Evaluate at Index.001", "Value"), ("10", "Evaluate at Index.010", "Value"), ("11", "Evaluate at Index.011", "Value"), ("12", "Evaluate at Index.012", "Value"), ("2", "Evaluate at Index.002", "Value"), ("3", "Evaluate at Index.003", "Value"), ("4", "Evaluate at Index.004", "Value"), ("5", "Evaluate at Index.005", "Value"), ("6", "Evaluate at Index.006", "Value"), ("7", "Evaluate at Index.007", "Value"), ("8", "Evaluate at Index.008", "Value"), ("9", "Evaluate at Index.009", "Value"), )),
            "Math": ("ShaderNodeMath", (-174.31, 857.34), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.001": ("ShaderNodeMath", (-174.31, 713.53), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.002": ("ShaderNodeMath", (-174.31, 569.72), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.003": ("ShaderNodeMath", (-174.31, 425.91), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-174.31, 282.1), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.005": ("ShaderNodeMath", (-174.31, 138.29), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.006": ("ShaderNodeMath", (-174.31, -4.71), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.007": ("ShaderNodeMath", (-174.31, -146.89), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.008": ("ShaderNodeMath", (-174.31, -289.08), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.009": ("ShaderNodeMath", (-174.31, -431.26), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.010": ("ShaderNodeMath", (-174.31, -573.45), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.011": ("ShaderNodeMath", (-174.31, -715.63), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.012": ("ShaderNodeMath", (-174.31, -857.82), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.013": ("ShaderNodeMath", (-567.97, -45.42), None, (("Value", "Group Input", "U Count"), ("Value#1", "Group Input", "V"), )),
            "Reroute": ("NodeReroute", (-403.64, -23.25), None, (("Input", "Group Input", "Vector"), )),
            "Reroute.001": ("NodeReroute", (-304.7, -82.2), None, (("Input", "Math.013", "Value"), )),
        }