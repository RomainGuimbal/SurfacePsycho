from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPRangeBias(CustomGeometryGroup):
    _name = "SP - Range Bias"
    _color_tag = "CONVERTER"

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        range = tree.inputs.vector("Range", (0.0, 0.0), dimensions=2, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        bias = tree.inputs.vector("Bias", (0.0, 0.0), dimensions=2, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        v_factor = tree.inputs.float("V Factor", 1.0, min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD")
        value = tree.outputs.float("Value")
        value_1 = tree.outputs.float("Value")

        map_range = v_factor.map_range(to_min=-1.0, clamp=False)
        reroute = g.Reroute(input=range.x).props(width=19.0)
        reroute_1 = g.Reroute(input=range.y).props(width=19.0)
        (
            reroute.o.output + (bias.x * map_range * (1.0 - reroute).props(hide=True)).props(hide=True)
            >> value
        )
        (
            reroute_1.o.output + (bias.y * map_range * (1.0 - reroute_1).props(hide=True)).props(hide=True)
            >> value_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-722.82, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (712.82, 0.0), None, (("Value", "Math", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Map Range": ("ShaderNodeMapRange", (-430.12, -236.77), None, (("Value", "Group Input", "V Factor"), )),
            "Math": ("ShaderNodeMath", (436.37, 243.77), None, (("Value", "Reroute", "Output"), ("Value#1", "Math.007", "Value"), )),
            "Math.001": ("ShaderNodeMath", (-207.32, 50.41), None, (("Value", "Separate XYZ.002", "X"), ("Value#1", "Map Range", "Result"), )),
            "Math.004": ("ShaderNodeMath", (51.61, 196.69), None, (("Value#1", "Reroute", "Output"), )),
            "Math.006": ("ShaderNodeMath", (-206.7, -128.1), None, (("Value", "Separate XYZ.002", "Y"), ("Value#1", "Map Range", "Result"), )),
            "Math.007": ("ShaderNodeMath", (240.09, 107.99), None, (("Value", "Math.001", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.008": ("ShaderNodeMath", (413.31, -32.41), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Math.010", "Value"), )),
            "Math.009": ("ShaderNodeMath", (-2.28, -43.86), None, (("Value#1", "Reroute.001", "Output"), )),
            "Math.010": ("ShaderNodeMath", (186.2, -132.56), None, (("Value", "Math.006", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Reroute": ("NodeReroute", (-199.98, 158.52), None, (("Input", "Separate XYZ", "X"), )),
            "Reroute.001": ("NodeReroute", (-199.98, 135.48), None, (("Input", "Separate XYZ", "Y"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-514.28, 176.56), None, (("Vector", "Group Input", "Range"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (-522.82, 7.28), None, (("Vector", "Group Input", "Bias"), )),
        }