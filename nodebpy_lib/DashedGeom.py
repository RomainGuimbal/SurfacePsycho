from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class DashedGeom(CustomGeometryGroup):
    _name = "Dashed geom"
    _tree_properties = {"default_group_node_width": 120, "node_tool_idname": "geometry.dashed_geom", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        value = tree.inputs.float("Value", 4.0, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            geometry
            >> g.DeleteGeometry.point(selection=g.Compare.integer.equal(g.Index().o.index % value, 0))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-266.54, -174.65), None, (("A", "Math", "Value"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (-50.63, -50.35), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Group Input": ("NodeGroupInput", (-441.59, 8.37), None, ()),
            "Group Output": ("NodeGroupOutput", (200.0, 0.0), None, (("Geometry", "Delete Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-676.41, -210.05), None, ()),
            "Math": ("ShaderNodeMath", (-456.2, -149.88), None, (("Value", "Index", "Index"), ("Value#1", "Group Input", "Value"), )),
        }