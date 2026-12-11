from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchMeshing import SPBezierPatchMeshing
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex


class ToReplaceByMeshCompound(CustomGeometryGroup):
    _name = "to replace by mesh compound"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.to_replace_by_mesh_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        resolution_u = tree.inputs.integer("Resolution U", 10, min_value=1)
        resolution_v = tree.inputs.integer("Resolution V", 10, min_value=1)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_island = g.MeshIsland()
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count)))
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index))
        sp_bezier_patch_meshing = SPBezierPatchMeshing(Geometry=SPReorderGridIndex(Geometry=separate_geometry.o.selection).props(width=258.36), **{"Resolution U": resolution_u, "Resolution V": resolution_v}).props(width=324.01)
        g.GeometryToInstance(sp_bezier_patch_meshing) >> geometry_2.input

        geometry_2.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (286.21, 171.51), None, (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-30.07, 206.0), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1610.42, 181.05), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1425.18, 153.06), None, (("Geometry", "Group", "Geometry"), )),
            "Group": ("GeometryNodeGroup", (1060.55, 193.22), None, (("Geometry", "Group.001", "Geometry"), ("Resolution U", "Group Input", "Resolution U"), ("Resolution V", "Group Input", "Resolution V"), )),
            "Group Input": ("NodeGroupInput", (-705.36, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1844.11, 128.52), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.001": ("GeometryNodeGroup", (731.91, 134.56), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-679.83, -89.4), None, ()),
            "Points": ("GeometryNodePoints", (-267.39, 226.78), None, (("Count", "Sample Index", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-472.78, 204.36), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (531.45, 170.29), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
        }