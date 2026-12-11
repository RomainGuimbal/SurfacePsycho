from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern


class SPSplitBezierSegmentIntern(CustomGeometryGroup):
    _name = "SP - Split Bezier Segment [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_split_bezier_segment_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        bezier_segement_cp = tree.inputs.geometry("Bezier Segement CP")
        split_parameter = tree.inputs.float("Split Parameter", 0.0)
        fragment_1 = tree.outputs.geometry("Fragment 1")
        fragment_2 = tree.outputs.geometry("Fragment 2")

        boolean_math = g.Compare.float.equal(split_parameter, 0.0, 0.0).o.result | g.Compare.float.equal(split_parameter, 1.0, 0.0)
        reroute = g.Reroute(input=bezier_segement_cp).props(width=19.0)
        (
            SPTrimRangeBezierSegmentIntern(Geometry=reroute, **{"End 2": split_parameter}).props(width=289.35)
            >> fragment_1
        )
        sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=reroute, **{"End 1": (1.0 - split_parameter).props(hide=True)}).props(width=289.35)
        boolean_math.switch.geometry(sp_trim_range_bezier_segment_intern) >> fragment_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-85.37, -286.42), None, (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (-255.93, -157.17), None, (("A", "Group Input", "Split Parameter"), )),
            "Compare.002": ("FunctionNodeCompare", (-254.42, -338.55), None, (("A", "Group Input", "Split Parameter"), )),
            "Group Input": ("NodeGroupInput", (-739.11, 77.1), None, ()),
            "Group Output": ("NodeGroupOutput", (559.69, 49.86), None, (("Fragment 1", "Group.006", "Geometry"), ("Fragment 2", "Switch", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (-235.63, 206.26), None, (("End 2", "Group Input", "Split Parameter"), ("Geometry", "Reroute.003", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (-237.29, 17.27), None, (("End 1", "Math", "Value"), ("Geometry", "Reroute.003", "Output"), )),
            "Math": ("ShaderNodeMath", (-430.38, 5.68), None, (("Value#1", "Group Input", "Split Parameter"), )),
            "Reroute.003": ("NodeReroute", (-290.82, 32.95), None, (("Input", "Group Input", "Bezier Segement CP"), )),
            "Switch": ("GeometryNodeSwitch", (121.89, 21.11), None, (("False", "Group.008", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), )),
        }