from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPParameterOfNearestPointOnLine import SPParameterOfNearestPointOnLine


class SPNearestPointsOnLine(CustomGeometryGroup):
    _name = "SP - Nearest Points on Line"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        points = tree.inputs.geometry("Points", description="Geometry to sample a value on")
        line_segment = tree.inputs.geometry("Line Segment")
        clamp_range = tree.inputs.boolean("Clamp Range", False, structure_type="SINGLE", force_non_field=True)
        parameter = tree.outputs.float("Parameter")

        position = g.Position()
        reroute = g.Reroute(input=line_segment).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, position)
        sp_parameter_of_nearest_point_on_line = SPParameterOfNearestPointOnLine(Position=g.SampleIndex.point.vector(points, position, g.Index()), Origin=sample_index, Direction=g.SampleIndex.point.vector(reroute, position, 1).o.value - sample_index).props(width=240.0)
        (
            clamp_range.switch.float(sp_parameter_of_nearest_point_on_line, sp_parameter_of_nearest_point_on_line.o.value.clamp())
            >> parameter
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Clamp": ("ShaderNodeClamp", (397.13, -61.6), None, (("Value", "Group", "Value"), )),
            "Group": ("GeometryNodeGroup", (72.71, 159.85), None, (("Direction", "Vector Math.004", "Vector"), ("Origin", "Sample Index.001", "Value"), ("Position", "Sample Index.002", "Value"), )),
            "Group Input": ("NodeGroupInput", (-668.31, 31.45), None, ()),
            "Group Output": ("NodeGroupOutput", (828.66, 66.88), None, (("Parameter", "Switch", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-583.19, 206.05), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (-636.0, -121.62), None, ()),
            "Reroute.013": ("NodeReroute", (-428.8, -60.81), None, (("Input", "Group Input", "Line Segment"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-377.9, 112.09), None, (("Geometry", "Reroute.013", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-373.92, 325.7), None, (("Geometry", "Group Input", "Points"), ("Index", "Index", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-376.11, -97.04), None, (("Geometry", "Reroute.013", "Output"), ("Value", "Position.002", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (637.09, 66.25), None, (("False", "Group", "Value"), ("Switch", "Group Input", "Clamp Range"), ("True", "Clamp", "Result"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-160.31, -25.87), None, (("Vector", "Sample Index.005", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
        }