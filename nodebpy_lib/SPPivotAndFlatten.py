from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPPivotAndFlatten(CustomGeometryGroup):
    _name = "SP - Pivot and Flatten"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), default_input="POSITION")
        anchor_point_index = tree.inputs.integer("Anchor Point Index", 0, min_value=0)
        line_point_1 = tree.inputs.vector("Line Point 1", (0.0, 0.0, 0.0), hide_value=True)
        line_point_2 = tree.inputs.vector("Line Point 2", (0.0, 0.0, 0.0), hide_value=True)
        vector = tree.outputs.vector("Vector")

        with g.Frame("Pivot"):
            reroute = g.Reroute(input=position).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output.point.at(anchor_point_index)).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            vector_math = (g.Reroute(input=line_point_1).props(width=19.0).o.output - reroute_1).cross(g.Reroute(input=line_point_2).props(width=19.0).o.output - reroute_1)
            reroute_3 = g.Reroute(input=g.AlignRotationToVector(vector=vector_math).props(width=149.91).o.rotation).props(width=19.0)
            vector_math_1 = (reroute.o.output - reroute_2).props(hide=True).rotate(reroute_3.o.output.invert()) * (1.0, 1.0, 0.0)
            (
                (reroute_2.o.output + vector_math_1.rotate(reroute_3)).props(hide=True)
                >> vector
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (793.2, -154.58), "Frame.005", (("Vector", "Vector Math.003", "Vector"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (137.69, -61.29), "Frame.005", (("Index", "Group Input", "Anchor Point Index"), ("Value", "Reroute.008", "Output"), )),
            "Frame.005": ("NodeFrame", (-933.09, 143.76), None, ()),
            "Group Input": ("NodeGroupInput", (-1260.75, 36.81), None, ()),
            "Group Output": ("NodeGroupOutput", (1191.31, 0.0), None, (("Vector", "Vector Math.008", "Vector"), )),
            "Invert Rotation": ("FunctionNodeInvertRotation", (1101.69, -161.67), "Frame.005", (("Rotation", "Reroute.004", "Output"), )),
            "Reroute": ("NodeReroute", (377.94, -128.74), "Frame.005", (("Input", "Evaluate at Index", "Value"), )),
            "Reroute.004": ("NodeReroute", (1034.37, -231.02), "Frame.005", (("Input", "Align Rotation to Vector", "Rotation"), )),
            "Reroute.005": ("NodeReroute", (1012.1, -106.32), "Frame.005", (("Input", "Reroute", "Output"), )),
            "Reroute.006": ("NodeReroute", (270.66, -302.57), "Frame.005", (("Input", "Group Input", "Line Point 2"), )),
            "Reroute.007": ("NodeReroute", (265.06, -275.35), "Frame.005", (("Input", "Group Input", "Line Point 1"), )),
            "Reroute.008": ("NodeReroute", (35.21, -41.06), "Frame.005", (("Input", "Group Input", "Position"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (1319.34, -144.83), "Frame.005", (("Rotation", "Invert Rotation", "Rotation"), ("Vector", "Vector Math.007", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (1717.89, -173.19), "Frame.005", (("Rotation", "Reroute.004", "Output"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (624.25, -151.32), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (444.18, -118.98), "Frame.005", (("Vector", "Reroute.007", "Output"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (440.38, -263.45), "Frame.005", (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1506.87, -143.03), "Frame.005", (("Vector", "Rotate Vector", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1088.11, -48.27), "Frame.005", (("Vector", "Reroute.008", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1904.37, -114.73), "Frame.005", (("Vector", "Reroute.005", "Output"), ("Vector#1", "Rotate Vector.001", "Vector"), )),
        }