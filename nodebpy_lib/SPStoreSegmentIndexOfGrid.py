from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.index_utils.SPSideIndexOfGridContour import SPSideIndexOfGridContour


class SPStoreSegmentIndexOfGrid(CustomGeometryGroup):
    _name = "SP - Store Segment index of Grid"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_store_segment_index_of_grid", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid")
        vertices_u = tree.inputs.integer("Vertices U", 0)
        vertices_v = tree.inputs.integer("Vertices V", 0)
        grid_1 = tree.outputs.geometry("Grid")

        sp_side_index_of_grid_contour = SPSideIndexOfGridContour(**{"Vertices U": vertices_u, "Vertices V": vertices_v}).props(width=278.01)
        reroute = g.Reroute(input=grid).props(width=19.0)
        separate_geometry = g.SeparateGeometry.edge(reroute, g.Compare.integer.equal(g.EdgeNeighbors(), 1).props(width=152.76))
        sample_index = g.SampleIndex.edge.integer(separate_geometry.o.selection, sp_side_index_of_grid_contour, g.Index())
        store_named_attribute = g.StoreNamedAttribute.edge.integer(reroute, name="segment_id", value=sample_index.o.value.point.at(g.SampleNearest.edge(separate_geometry.o.selection))).props(width=140.0)

        store_named_attribute >> grid_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.008": ("FunctionNodeCompare", (-1.99, -175.12), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-198.75, -251.31), None, ()),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (563.42, -197.31), None, (("Index", "Sample Nearest.001", "Index"), ("Value", "Sample Index.006", "Value"), )),
            "Group": ("GeometryNodeGroup", (-172.27, -389.53), None, (("Vertices U", "Group Input", "Vertices U"), ("Vertices V", "Group Input", "Vertices V"), )),
            "Group Input": ("NodeGroupInput", (-555.91, -73.43), None, ()),
            "Group Output": ("NodeGroupOutput", (985.76, -73.98), None, (("Grid", "Store Named Attribute.002", "Geometry"), )),
            "Index.002": ("GeometryNodeInputIndex", (209.87, -341.56), None, ()),
            "Reroute.003": ("NodeReroute", (171.77, -114.12), None, (("Input", "Group Input", "Grid"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (377.95, -137.44), None, (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.002", "Index"), ("Value", "Group", "Index (Edge Attribute)"), )),
            "Sample Nearest.001": ("GeometryNodeSampleNearest", (376.18, -383.26), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (185.84, -183.18), None, (("Geometry", "Reroute.003", "Output"), ("Selection", "Compare.008", "Result"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (739.78, -38.03), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Evaluate at Index.002", "Value"), )),
        }