from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBlendCurveIntern import SPBlendCurveIntern
from nodebpy_lib.SPBlendSurfaceIntern import SPBlendSurfaceIntern
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType


class PROTOInterpolateFlatPatches(CustomGeometryGroup):
    _name = "PROTO Interpolate flat patches"
    _tree_properties = {"default_group_node_width": 210, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        index = g.Index()
        mesh_to_curve = g.MeshToCurve.faces(geometry)
        set_position = g.SetPosition(geometry=g.FillCurve(curve=mesh_to_curve, mode="N-gons"), position=g.SampleIndex.point.vector(mesh_to_curve, g.Position(), g.Index()))
        extrude_mesh = g.ExtrudeMesh.vertices(set_position)
        split_to_instances = (
            extrude_mesh
            >> g.SeparateGeometry.edge(selection=extrude_mesh.o.side)
            >> g.SplitToInstances.edge(group_id=g.Index().o.index % 4)
        )
        for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        for_each_1 = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        integer_math = (for_each_1.index + 1) % g.DomainSize(geometry=split_to_instances, component="INSTANCES").o.instance_count
        separate_geometry = g.SeparateGeometry.edge(g.RealizeInstances(for_each.input.o.element), g.Compare.integer.equal(g.Index(), 0))
        sp_blend_curve_intern = SPBlendCurveIntern(_named_links=[("Target Segment", separate_geometry.o.selection), ("Tension", 2.0), ("Target Segment", separate_geometry.o.inverted), ("Tension", -2.0)])
        g.GeometryToInstance(sp_blend_curve_intern) >> geometry_2.input
        reroute = g.Reroute(input=geometry_2.output).props(width=19.0)
        realize_instances = g.RealizeInstances(g.SeparateGeometry.instance(reroute, g.Compare.integer.equal(for_each_1.index, index)).o.selection)
        realize_instances_1 = g.RealizeInstances(g.SeparateGeometry.instance(reroute, g.Compare.integer.equal(integer_math, index)).o.selection)
        set_shade_smooth = (
            SPBlendSurfaceIntern(Geometry=SPCurveMeshing(Geometry=realize_instances, Resolution=27).props(width=200.0), _named_links=[("Output", g.BooleanMath.l_not(for_each_1.index % 2)), ("Output", SPCurveMeshing(Geometry=realize_instances_1).props(width=200.0))]).props(width=200.0)
            >> g.SetShadeSmooth.face()
        )
        sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(set_shade_smooth), Menu="Bezier Surface").props(width=200.0)
        sp_set_patch_instance_type >> geometry_3.input
        store_named_attribute = (
            g.Reroute(input=set_position.o.geometry).props(width=19.0)
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)
        )
        sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(store_named_attribute)).props(width=200.0)
        join_geometry = g.JoinGeometry((geometry_3.output, sp_set_patch_instance_type_1)).props(hide=True)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (3108.61, 342.35), None, (("Boolean", "Integer Math.005", "Value"), )),
            "Compare": ("FunctionNodeCompare", (552.85, -84.82), None, (("A", "Index.001", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (2313.03, -88.71), None, (("A", "Integer Math.004", "Value"), ("B", "Index.004", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (2315.38, 172.75), None, (("A", "For Each Geometry Element Input.001", "Index"), ("B", "Index.004", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1110.79, 481.79), None, (("Geometry", "Split to Instances", "Instances"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (-829.33, 342.4), None, (("Mesh", "Set Position", "Geometry"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (-1389.31, 6.08), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (148.91, 81.55), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (1466.48, 693.2), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1316.91, 66.89), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (4240.7, 447.63), None, (("Geometry", "Group.006", "Geometry"), )),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1116.12, 5.67), None, (("Geometry", "Group.002", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (3805.9, 478.42), None, (("Geometry", "Set Shade Smooth", "Mesh"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (4059.66, -289.64), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1846.87, -136.89), None, ()),
            "Group Output": ("NodeGroupOutput", (4873.58, 138.86), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (3359.81, 510.03), None, (("Geometry", "Group.004", "Geometry"), ("Output#1", "Boolean Math", "Boolean"), ("Output#3", "Group.005", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (942.58, 101.17), None, (("Target Segment", "Separate Geometry.001", "Selection"), ("Target Segment#1", "Separate Geometry.001", "Inverted"), )),
            "Group.004": ("GeometryNodeGroup", (3010.51, 695.77), None, (("Geometry", "Realize Instances.001", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (3103.13, 130.15), None, (("Geometry", "Realize Instances.002", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (4004.49, 490.13), None, (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "Group.008": ("GeometryNodeGroup", (4239.98, -253.53), None, (("Geometry", "Geometry to Instance.002", "Instances"), )),
            "Index": ("GeometryNodeInputIndex", (-512.66, 198.21), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (350.86, -108.61), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (2042.33, -242.89), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (-1625.35, -302.47), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-351.49, 225.32), None, (("Value", "Index", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1905.14, -83.33), None, (("Value", "For Each Geometry Element Input.001", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (2086.14, -93.68), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Domain Size", "Instance Count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (2892.32, 392.59), None, (("Value", "For Each Geometry Element Input.001", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4713.41, 115.66), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Geometry", "Group.008", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-1622.41, -105.44), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-1625.35, -241.38), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (310.86, 70.99), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (2805.81, 550.19), None, (("Geometry", "Separate Geometry.004", "Selection"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (2685.24, -27.98), None, (("Geometry", "Separate Geometry.005", "Selection"), )),
            "Reroute": ("NodeReroute", (532.7, -418.07), None, (("Input", "Set Position", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (2487.94, -49.65), None, (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1412.45, -158.77), None, (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index.005", "Index"), ("Value", "Position", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-614.08, 367.08), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Selection", "Extrude Mesh", "Side"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (629.91, 126.11), None, (("Geometry", "Realize Instances", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (2539.45, 149.39), None, (("Geometry", "Reroute.004", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.005": ("GeometryNodeSeparateGeometry", (2532.36, -16.64), None, (("Geometry", "Reroute.004", "Output"), ("Selection", "Compare.003", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (-1192.67, -19.91), None, (("Geometry", "Fill Curve", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (3630.03, 483.08), None, (("Mesh", "Group.001", "Output"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-167.76, 396.01), None, (("Geometry", "Separate Geometry", "Selection"), ("Group ID", "Integer Math", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3879.99, -286.67), None, (("Geometry", "Reroute", "Output"), )),
        }