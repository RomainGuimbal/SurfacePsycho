from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPLineLineIntersectionParameter import SPLineLineIntersectionParameter


class SPLineLineIntersection(CustomGeometryGroup):
    _name = "SP - Line-Line Intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_line_line_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        seg1 = tree.inputs.geometry("Seg1")
        seg2 = tree.inputs.geometry("Seg2")
        t1 = tree.outputs.float("t1")
        t2 = tree.outputs.float("t2")

        position = g.Position()
        position_1 = g.Position()
        reroute = g.Reroute(input=seg2).props(width=19.0)
        reroute_1 = g.Reroute(input=seg1).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute, position)
        sample_index_1 = g.SampleIndex.point.vector(reroute_1, position_1)
        sp_line_line_intersection_parameter = SPLineLineIntersectionParameter(_named_links=[("Origin", sample_index_1), ("Direction", g.SampleIndex.point.vector(reroute_1, position_1, 1).o.value - sample_index_1), ("Origin", sample_index), ("Direction", g.SampleIndex.point.vector(reroute, position, 1).o.value - sample_index)]).props(width=240.0)

        sp_line_line_intersection_parameter >> t1
        sp_line_line_intersection_parameter.o.t2 >> t2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (-269.95, 131.41), None, (("Direction", "Vector Math.001", "Vector"), ("Direction#1", "Vector Math", "Vector"), ("Origin", "Sample Index.002", "Value"), ("Origin#1", "Sample Index", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1309.12, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (198.49, -18.83), None, (("t1", "Group", "t1"), ("t2", "Group", "t2"), )),
            "Position": ("GeometryNodeInputPosition", (-1109.12, -314.21), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (-1067.64, 243.55), None, ()),
            "Reroute": ("NodeReroute", (-990.01, -248.26), None, (("Input", "Group Input", "Seg2"), )),
            "Reroute.001": ("NodeReroute", (-948.52, 309.51), None, (("Input", "Group Input", "Seg1"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-856.98, -103.21), None, (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-859.95, -312.48), None, (("Geometry", "Reroute", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-815.5, 454.56), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-818.46, 245.28), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position.001", "Position"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-604.93, -181.02), None, (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-567.84, 134.83), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
        }