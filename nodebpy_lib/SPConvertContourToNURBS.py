from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertWireToNURBS import SPConvertWireToNURBS


class SPConvertContourToNURBS(CustomGeometryGroup):
    _name = "SP - Convert Contour to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into instances")
        as_beziers = tree.inputs.boolean("As Beziers", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry", description="Result of joining generated geometries from each iteration")

        for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index).o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        sp_convert_wire_to_nurbs = SPConvertWireToNURBS(Geometry=g.RealizeInstances(for_each.input.o.element), **{"As Beziers": as_beziers}).props(width=240.0)
        sp_convert_wire_to_nurbs >> geometry_2.input

        geometry_2.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-324.52, 156.57), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (400.62, 165.14), None, (("Geometry", "Group", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (123.27, 135.9), None, (("As Beziers", "Group Input", "As Beziers"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-911.86, 132.82), None, ()),
            "Group Output": ("NodeGroupOutput", (672.69, 192.94), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-722.01, 17.48), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-108.63, 98.93), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-529.44, 141.62), None, (("Geometry", "Group Input", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
        }