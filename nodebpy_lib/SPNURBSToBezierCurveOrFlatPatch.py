from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsClosure import SPNURBSSegmentToBezierSegmentsClosure
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class SPNURBSToBezierCurveOrFlatPatch(CustomGeometryGroup):
    _name = "SP - NURBS to Bezier Curve or FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_nurbs_to_bezier_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        merge_by_distance = (
            SPSegmentIterator(**{"Wire Control Geom": geometry}, Closure=SPNURBSSegmentToBezierSegmentsClosure().props(width=300.0)).props(width=160.0)
            >> g.MergeByDistance(distance=0.000001)
        )
        SPPassTrough(Geom=merge_by_distance, All=geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (1124.25, -74.4), None, (("All", "Group Input", "Geometry"), ("Geom", "Merge by Distance.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (279.39, -86.64), None, ()),
            "Group Output": ("NodeGroupOutput", (1309.25, -69.69), None, (("Geometry", "Group", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (254.3, -220.26), None, ()),
            "Group.003": ("GeometryNodeGroup", (675.47, 11.04), None, (("Closure", "Group.001", "Closure"), ("Wire Control Geom", "Group Input", "Geometry"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (869.98, -10.42), None, (("Geometry", "Group.003", "Geometry"), )),
        }