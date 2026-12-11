from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAreBoundingBoxIntersecting(CustomGeometryGroup):
    _name = "SP - Are Bounding Box Intersecting"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to compute the bounding box of. Instances have to be realized before the full bounding box can be computed")
        geometry_1 = tree.inputs.geometry("Geometry", description="Geometry to compute the bounding box of. Instances have to be realized before the full bounding box can be computed")
        intersects = tree.outputs.boolean("Intersects")

        bounding_box = g.BoundingBox(geometry=geometry, use_radius=False)
        bounding_box_1 = g.BoundingBox(geometry=geometry_1, use_radius=False)
        (
            ((bounding_box.o.min < bounding_box_1.o.max) & (bounding_box_1.o.min < bounding_box.o.max))
            >> intersects
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (185.63, -1.48), None, (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Bounding Box.002": ("GeometryNodeBoundBox", (-184.65, 53.44), None, (("Geometry", "Group Input", "Geometry"), )),
            "Bounding Box.003": ("GeometryNodeBoundBox", (-185.63, -104.07), None, (("Geometry", "Group Input", "Geometry#1"), )),
            "Compare.005": ("FunctionNodeCompare", (19.64, 104.07), None, (("A", "Bounding Box.002", "Min"), ("B", "Bounding Box.003", "Max"), )),
            "Compare.006": ("FunctionNodeCompare", (16.32, -78.24), None, (("A", "Bounding Box.003", "Min"), ("B", "Bounding Box.002", "Max"), )),
            "Group Input": ("NodeGroupInput", (-385.63, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (366.57, -18.12), None, (("Intersects", "Boolean Math.003", "Boolean"), )),
        }