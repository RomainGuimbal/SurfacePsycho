from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.index_utils.SPSideIndexOfGridContour import SPSideIndexOfGridContour


class SPIsolateControlGridSide(CustomGeometryGroup):
    _name = "SP - Isolate Control Grid Side "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_isolate_control_grid_side_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_grid = tree.inputs.geometry("Control Grid", description="Geometry to split into two parts")
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        side = tree.inputs.integer("Side", 0, structure_type="SINGLE", force_non_field=True)
        selection = tree.outputs.geometry("Selection", description="The parts of the geometry in the selection")

        sp_side_index_of_grid_contour = SPSideIndexOfGridContour(**{"Vertices U": u_count, "Vertices V": v_count}).props(width=278.01)
        separate_geometry = g.SeparateGeometry.edge(control_grid, g.Compare.integer.equal(g.EdgeNeighbors(), 1).props(width=152.76))
        separate_geometry_1 = g.SeparateGeometry.edge(separate_geometry.o.selection, g.Compare.integer.equal(sp_side_index_of_grid_contour, (side % 4).props(hide=True)))
        viewer = g.Viewer(domain="EDGE")
        viewer.items.geometry(separate_geometry.o.selection, "Selection")

        separate_geometry_1 >> selection

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.005": ("FunctionNodeCompare", (167.68, 109.01), None, (("A", "Group.003", "Index (Edge Attribute)"), ("B", "Integer Math", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (-50.05, -194.27), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-213.85, -280.6), None, ()),
            "Group Input": ("NodeGroupInput", (-581.86, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (602.26, 0.0), None, (("Selection", "Separate Geometry.001", "Selection"), )),
            "Group.003": ("GeometryNodeGroup", (-146.62, 90.36), None, (("Vertices U", "Group Input", "U Count"), ("Vertices V", "Group Input", "V Count"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-47.32, -43.69), None, (("Value", "Group Input", "Side"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (381.86, -18.56), None, (("Geometry", "Separate Geometry.002", "Selection"), ("Selection", "Compare.005", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (166.45, -70.46), None, (("Geometry", "Group Input", "Control Grid"), ("Selection", "Compare.008", "Result"), )),
            "Viewer": ("GeometryNodeViewer", (371.24, 131.41), None, (("Selection", "Separate Geometry.002", "Selection"), )),
        }