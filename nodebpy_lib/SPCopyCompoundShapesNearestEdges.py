from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCopySegmentFromKnownType import SPCopySegmentFromKnownType


class SPCopyCompoundShapesNearestEdges(CustomGeometryGroup):
    _name = "SP - Copy Compound Shapes Nearest Edges"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        position_source = tree.inputs.geometry("Position Source", description="Geometry whose elements are iterated over")
        compound_shapes = tree.inputs.geometry("Compound Shapes")
        merge = tree.inputs.boolean("Merge", True, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        for_each = g.ForEachGeometryElementZone.instance(geometry=compound_shapes)
        value = for_each.items.vector(g.SampleIndex.point.vector(position_source, g.Position(), g.Index()), "Value")
        attribute = for_each.items.integer(g.NamedAttribute.integer("SP_type").o.attribute, "Attribute")
        geometry_1 = for_each.generated_items.geometry(name="Geometry")
        sp_copy_segment_from_known_type = SPCopySegmentFromKnownType(**{"Meshed Geom": g.RealizeInstances(for_each.input.o.element)}, Type=attribute.output, **{"Auto Sample Position": value.output}).props(width=257.06)
        sp_copy_segment_from_known_type >> geometry_1.input
        store_named_attribute = g.StoreNamedAttribute.point.boolean(g.RemoveNamedAttribute(geometry=geometry_1.output, name="Degree").props(width=170.0), name="Endpoints", value=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)).props(width=140.0)
        (
            g.Reroute(input=merge).props(width=19.0).o.output.switch.geometry(store_named_attribute, g.MergeByDistance(geometry=store_named_attribute, distance=0.0001))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (2784.63, -586.51), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (1858.89, -239.25), None, (("Attribute", "Named Attribute", "Attribute"), ("Geometry", "Group Input", "Compound Shapes"), ("Value", "Sample Index", "Value"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2652.34, -262.99), None, (("Geometry", "Group.013", "Segment CP"), )),
            "Group Input": ("NodeGroupInput", (1144.04, -250.46), None, ()),
            "Group Output": ("NodeGroupOutput", (3708.67, -398.39), None, (("Geometry", "Switch", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (2311.98, -250.8), None, (("Auto Sample Position", "For Each Geometry Element Input", "Value"), ("Meshed Geom", "Realize Instances", "Geometry"), ("Type", "For Each Geometry Element Input", "Attribute"), )),
            "Index": ("GeometryNodeInputIndex", (1206.64, -124.06), None, ()),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (3228.7, -616.89), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1637.65, -351.44), None, ()),
            "Position": ("GeometryNodeInputPosition", (1205.93, -58.68), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (2117.13, -237.65), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (2974.57, -341.52), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute": ("NodeReroute", (1569.65, -483.0), None, (("Input", "Group Input", "Merge"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1489.85, -65.82), None, (("Geometry", "Group Input", "Position Source"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2996.47, -526.53), None, (("Geometry", "Remove Named Attribute", "Geometry"), ("Value", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (3450.96, -401.95), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Reroute", "Output"), ("True", "Merge by Distance", "Geometry"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (2590.07, -623.74), None, ()),
        }