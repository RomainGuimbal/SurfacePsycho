from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchMeshing import SPBezierPatchMeshing
from nodebpy_lib.SPFlatPatchMeshing import SPFlatPatchMeshing
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex


class PROTOCompound(CustomGeometryGroup):
    _name = "PROTO Compound"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.sp_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        meshing_resolution = tree.inputs.integer("Meshing Resolution", 16, min_value=1)
        auto_knot_method = tree.inputs.menu("Auto Knot Method", "Centripetal", optional_label=True, structure_type="SINGLE", force_non_field=True)
        flattness_sensitivity = tree.inputs.float("Flattness Sensitivity", 0.01, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=meshing_resolution).props(width=19.0)
        split_to_instances = (
            geometry
            >> g.SplitEdges(selection=g.NamedAttribute.boolean("sharp_edge").o.attribute)
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        flat_patches = for_each.generated_items.geometry(name="Flat Patches")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
        sp_bezier_patch_meshing = SPBezierPatchMeshing(Geometry=SPReorderGridIndex(Geometry=realize_instances).props(width=272.18), **{"Resolution U": reroute, "Resolution V": reroute}).props(width=200.0)
        sp_flatpatch_meshing = SPFlatPatchMeshing(Geometry=g.DeleteGeometry.edge(realize_instances, g.EdgeNeighbors() > 1), Resolution=reroute, Orient=True, Scale=0.001, **{"Auto Knot Method": g.Reroute(input=auto_knot_method).props(width=19.0)}).props(width=180.0)
        vector_math = g.AttributeStatistic.face.vector(realize_instances, attribute=g.Normal().o.normal).o.standard_deviation.length()
        switch = (vector_math > flattness_sensitivity).switch.geometry(sp_flatpatch_meshing, sp_bezier_patch_meshing)
        g.GeometryToInstance(switch) >> flat_patches.input

        flat_patches.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1344.17, -741.44), None, (("Attribute", "Normal", "Normal"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (1344.79, -43.97), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.001": ("FunctionNodeCompare", (1718.91, -886.76), None, (("A", "Vector Math", "Value"), ("B", "Group Input", "Flattness Sensitivity"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1553.33, -35.26), None, (("Geometry", "Realize Instances", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1160.79, -111.5), None, ()),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (835.55, -404.44), None, (("Geometry", "Split to Instances.002", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (2848.2, -431.01), None, (("Flat Patches", "Geometry to Instance", "Instances"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (2623.35, -516.5), None, (("Geometry", "Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (-47.73, -268.34), None, ()),
            "Group Output": ("NodeGroupOutput", (3204.0, -492.12), None, (("Geometry", "For Each Geometry Element Output.001", "Flat Patches"), )),
            "Group.001": ("GeometryNodeGroup", (1363.18, -538.53), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (2032.66, -594.16), None, (("Geometry", "Group.001", "Geometry"), ("Resolution U", "Reroute.001", "Output"), ("Resolution V", "Reroute.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (2048.44, -260.46), None, (("Auto Knot Method", "Reroute", "Output"), ("Geometry", "Delete Geometry", "Geometry"), ("Resolution", "Reroute.001", "Output"), )),
            "Mesh Island.002": ("GeometryNodeInputMeshIsland", (377.84, -406.66), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (96.74, -392.77), None, ()),
            "Normal": ("GeometryNodeInputNormal", (1160.74, -970.07), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1026.92, -392.84), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (1755.9, -362.46), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.001": ("NodeReroute", (1758.84, -343.01), None, (("Input", "Group Input", "Meshing Resolution"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (360.28, -194.13), None, (("Mesh", "Group Input", "Geometry"), ("Selection", "Named Attribute.002", "Attribute"), )),
            "Split to Instances.002": ("GeometryNodeSplitToInstances", (555.81, -341.81), None, (("Geometry", "Split Edges", "Mesh"), ("Group ID", "Mesh Island.002", "Island Index"), )),
            "Switch": ("GeometryNodeSwitch", (2397.43, -506.04), None, (("False", "Group.003", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Group.002", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1533.78, -904.98), None, (("Vector", "Attribute Statistic", "Standard Deviation"), )),
        }