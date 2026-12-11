from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentLengthSimpson import SPSegmentLengthSimpson


class SPSegmentLengthSimpsonRichardson(CustomGeometryGroup):
    _name = "SP - Segment Length [Simpson + Richardson]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 270, "node_tool_idname": "geometry.sp_segment_length_simpson_richardson_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        interval_count = tree.inputs.integer("Interval Count", 0)
        segment = tree.inputs.geometry("Segment")
        segment_info = tree.inputs.bundle("Segment Info")
        length = tree.outputs.float("Length")
        sample_count = tree.outputs.integer("Sample Count")
        error = tree.outputs.float("Error")

        with g.Frame("Sm"):
            sp_segment_length_simpson = SPSegmentLengthSimpson(**{"Interval Count": interval_count, "Control Geom": segment, "Segment Info": segment_info}).props(width=220.0)
        integer_math = interval_count * 2
        with g.Frame("2sm"):
            sp_segment_length_simpson_1 = SPSegmentLengthSimpson(**{"Interval Count": integer_math, "Control Geom": segment, "Segment Info": segment_info}).props(width=220.0)
        (
            (sp_segment_length_simpson_1.o.length * 16.0 - sp_segment_length_simpson.o.length) / 15.0
            >> length
        )
        (
            (sp_segment_length_simpson.o.length - sp_segment_length_simpson_1.o.length) / 15.0
            >> error
        )

        sp_segment_length_simpson_1.o.sample_count >> sample_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (121.76, 299.98), None, ()),
            "Frame.001": ("NodeFrame", (119.65, 23.62), None, ()),
            "Group": ("GeometryNodeGroup", (30.14, -75.92), "Frame.001", (("Control Geom", "Group Input", "Segment"), ("Interval Count", "Group Input", "Interval Count"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-409.25, 102.95), None, ()),
            "Group Output": ("NodeGroupOutput", (1062.61, 125.33), None, (("Error", "Math.004", "Value"), ("Length", "Math.002", "Value"), ("Sample Count", "Group.001", "Sample Count"), )),
            "Group.001": ("GeometryNodeGroup", (30.13, -76.23), "Frame", (("Control Geom", "Group Input", "Segment"), ("Interval Count", "Integer Math", "Value"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-106.86, 240.79), None, (("Value", "Group Input", "Interval Count"), )),
            "Math": ("ShaderNodeMath", (493.34, 331.28), None, (("Value", "Group.001", "Length"), )),
            "Math.001": ("ShaderNodeMath", (651.09, 329.71), None, (("Value", "Math", "Value"), ("Value#1", "Group", "Length"), )),
            "Math.002": ("ShaderNodeMath", (811.31, 331.68), None, (("Value", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (536.56, 34.52), None, (("Value", "Group", "Length"), ("Value#1", "Group.001", "Length"), )),
            "Math.004": ("ShaderNodeMath", (698.17, 39.59), None, (("Value", "Math.003", "Value"), )),
        }