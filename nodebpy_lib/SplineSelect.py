from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SplineSelect(CustomGeometryGroup):
    _name = "Spline select"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.spline_select", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curves = tree.inputs.geometry("Curves")
        index = tree.inputs.integer("Index", 0)
        spline = tree.outputs.geometry("Spline")

        (
            curves
            >> g.SeparateGeometry.spline(selection=g.Compare.integer.equal(g.ID(), index))
            >> spline
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (2.06, -49.88), None, (("A", "ID", "ID"), ("B", "Group Input", "Index"), )),
            "Group Input": ("NodeGroupInput", (-387.45, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (377.45, 0.0), None, (("Spline", "Separate Geometry", "Selection"), )),
            "ID": ("GeometryNodeInputID", (-187.45, -96.32), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (187.45, 96.32), None, (("Geometry", "Group Input", "Curves"), ("Selection", "Compare", "Result"), )),
        }