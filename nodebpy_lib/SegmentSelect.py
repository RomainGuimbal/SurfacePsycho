from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SegmentSelect(CustomGeometryGroup):
    _name = "Segment select"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.segment_select", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        spline = tree.inputs.geometry("Spline")
        index = tree.inputs.integer("Index", 0)
        segment = tree.outputs.geometry("Segment")

        curve_of_point = g.CurveOfPoint()
        compare = g.Compare.integer.equal(curve_of_point.o.index_in_curve, (index + 1.0).props(label="+1", width=100.0, hide=True)).props(hide=True)
        boolean_math = (g.Compare.integer.equal(curve_of_point.o.index_in_curve, index).props(hide=True).o.result | compare).props(hide=True)
        spline >> g.SeparateGeometry.point(selection=boolean_math) >> segment

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (153.19, 71.8), None, (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Compare.003": ("FunctionNodeCompare", (-10.64, 86.74), None, (("A", "Curve of Point", "Index in Curve"), ("B", "Group Input", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (-12.49, 53.01), None, (("A", "Curve of Point", "Index in Curve"), ("B", "Math", "Value"), )),
            "Curve of Point": ("GeometryNodeCurveOfPoint", (-200.7, 172.21), None, ()),
            "Group Input": ("NodeGroupInput", (-333.71, 49.04), None, ()),
            "Group Output": ("NodeGroupOutput", (471.29, 112.89), None, (("Segment", "Separate Geometry.002", "Selection"), )),
            "Math": ("ShaderNodeMath", (-146.5, -23.29), None, (("Value", "Group Input", "Index"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (314.05, 108.22), None, (("Geometry", "Group Input", "Spline"), ("Selection", "Boolean Math.001", "Boolean"), )),
        }