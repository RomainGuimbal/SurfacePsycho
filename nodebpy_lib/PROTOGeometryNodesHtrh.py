from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitPatch import SPFitPatch
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class PROTOGeometryNodesHtrh(CustomGeometryGroup):
    _name = "PROTO Geometry Nodes htrh"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.proto_geometry_nodes_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Filetering"):
            edge_angle = g.EdgeAngle()
            with g.Frame("Adjust this function for filter improvement"):
                math_1 = edge_angle.o.unsigned_angle ** 2.19
            edges_to_face_groups = g.EdgesToFaceGroups(math_1.blur(3) > 0.001).props(width=140.0)
            compare = g.FaceArea().o.area.face.total(edges_to_face_groups) > 1.0
            integer_math = g.IntegerMath.multiply(edges_to_face_groups, compare)
            _random_value = g.RandomValue.vector((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), integer_math, 13).props(hide=True)
            reroute = g.Reroute(input=geometry).props(width=19.0)
            separate_geometry = g.SeparateGeometry.edge(reroute, g.FaceGroupBoundaries(integer_math).props(width=154.71))
            separate_geometry_1 = g.SeparateGeometry.edge(g.DeleteGeometry.face(reroute, g.Compare.integer.equal(integer_math, 0)), g.Compare.integer.equal(g.EdgeNeighbors(), 1))
            switch = g.Switch.geometry(True, separate_geometry_1.o.selection, separate_geometry.o.selection)
        with g.Frame("Face making"):
            mesh_island = g.MeshIsland()
            reroute_1 = g.Reroute(input=switch.o.output).props(width=19.0)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(g.SampleIndex.point.integer(reroute_1, mesh_island.o.island_count)))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            curve_to_mesh = (
                g.SeparateGeometry.edge(reroute_1, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index))
                >> g.MeshToCurve()
                >> g.CurveToMesh()
            )
            sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=curve_to_mesh).props(width=335.46)
            set_position = (
                SPFlatten(Geometry=g.CurveToMesh(g.MeshToCurve(curve_to_mesh).props(hide=True)).props(hide=True), Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal).props(width=171.69)
                >> g.MeshToCurve()
                >> g.SetPosition(position=g.Position().o.position.blur(5, 0.5501828))
            )
            fill_curve = g.FillCurve(set_position)
            sp_orient_back = SPOrientBack(Input=set_position, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal)
            sp_orient_back >> geometry_2.input
        split_to_instances = g.SplitToInstances.point(g.SeparateGeometry.face(reroute, compare).o.selection, group_id=g.MeshIsland().o.island_index)
        for_each_1 = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        realize_instances = g.RealizeInstances(geometry=for_each_1.input.o.element, realize_to_point_domain=True)
        sp_fit_patch = SPFitPatch(Geometry=realize_instances, **{"CP Count V": 3}).props(width=570.79)
        with g.Frame():
            bounding_box = g.BoundingBox(realize_instances)
            reroute_2 = g.Reroute(input=sp_fit_patch.o.geometry).props(width=19.0)
            bounding_box_1 = g.BoundingBox(reroute_2)
            compare_1 = bounding_box_1.o.max - bounding_box_1.o.min > (bounding_box.o.max - bounding_box.o.min) * (2.0, 2.0, 2.0)
            switch_1 = compare_1.switch.geometry(reroute_2)
            _warning = g.Warning(show=compare_1, message="Some patches did not converged and have been skipped").props(width=353.16)
        g.GeometryToInstance(switch_1) >> geometry_3.input
        viewer = g.Viewer()
        viewer.items.geometry(fill_curve, "Mesh")

        geometry_2.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1031.69, -501.68), "Frame.002", (("Group ID", "Edges to Face Groups", "Face Group ID"), ("Value", "Face Area", "Area"), )),
            "Blur Attribute": ("GeometryNodeBlurAttribute", (2091.34, -415.72), "Frame", (("Value", "Position", "Position"), )),
            "Blur Attribute.001": ("GeometryNodeBlurAttribute", (460.87, -493.17), "Frame.002", (("Value", "Math", "Value"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.0, -306.96), "Frame.003", (("Geometry", "Realize Instances", "Geometry"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (216.38, -149.18), "Frame.003", (("Geometry", "Reroute.003", "Output"), )),
            "Compare": ("FunctionNodeCompare", (627.45, -431.26), "Frame.002", (("A", "Blur Attribute.001", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (725.68, -367.25), "Frame", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "Compare.002": ("FunctionNodeCompare", (1229.44, -539.95), "Frame.002", (("A", "Accumulate Field", "Total"), )),
            "Compare.003": ("FunctionNodeCompare", (1697.96, -182.16), "Frame.002", (("A", "Integer Math", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (1885.04, -35.87), "Frame.002", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.005": ("FunctionNodeCompare", (583.45, -158.53), "Frame.003", (("A", "Vector Math.002", "Vector"), ("B", "Vector Math.001", "Vector"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1240.55, -248.08), "Frame", (("Curve", "Mesh to Curve.004", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (1620.34, -322.67), "Frame", (("Curve", "Mesh to Curve", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1878.67, -199.85), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare.003", "Result"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (30.12, -568.18), "Frame.002", ()),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1722.32, -101.38), "Frame.002", ()),
            "Edges to Face Groups": ("GeometryNodeEdgesToFaceGroups", (822.83, -438.3), "Frame.002", (("Boundary Edges", "Compare", "Result"), )),
            "Face Area": ("GeometryNodeInputMeshFaceArea", (794.44, -583.39), "Frame.002", ()),
            "Face Group Boundaries": ("GeometryNodeMeshFaceSetBoundaries", (1650.53, -499.86), "Frame.002", (("Face Group ID", "Integer Math", "Value"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (2457.75, -241.14), "Frame", (("Curve", "Set Position", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (556.15, -320.11), "Frame", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (963.15, -840.16), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2826.88, -66.72), "Frame", (("Geometry", "Group.006", "Output"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (3462.44, -831.28), None, (("Geometry", "Geometry to Instance", "Instances"), )),
            "Frame": ("NodeFrame", (1093.24, 16.86), None, ()),
            "Frame.001": ("NodeFrame", (219.18, -472.24), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-1465.41, 63.04), None, ()),
            "Frame.003": ("NodeFrame", (2014.41, -830.73), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (3260.53, -842.58), None, (("Geometry", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1694.61, -273.2), None, ()),
            "Group Output": ("NodeGroupOutput", (4344.6, -632.72), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.001": ("GeometryNodeGroup", (1424.25, -142.11), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (1863.72, -222.05), "Frame", (("Geometry", "Curve to Mesh.001", "Mesh"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Group.006": ("GeometryNodeGroup", (2644.67, -55.87), "Frame", (("Input", "Set Position", "Geometry"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1412.66, -409.08), "Frame.002", (("Value", "Edges to Face Groups", "Face Group ID"), ("Value#1", "Compare.002", "Result"), )),
            "Math": ("ShaderNodeMath", (30.26, -35.93), "Frame.001", (("Value", "Edge Angle", "Unsigned Angle"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.13, -454.52), "Frame", ()),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (526.42, -1008.28), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1464.8, -317.31), "Frame", (("Mesh", "Curve to Mesh", "Mesh"), )),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (1072.76, -260.7), "Frame", (("Mesh", "Separate Geometry", "Selection"), )),
            "Mesh to Curve.005": ("GeometryNodeMeshToCurve", (2090.52, -263.89), "Frame", (("Mesh", "Group.003", "Geometry"), )),
            "Points": ("GeometryNodePoints", (385.72, -370.15), "Frame", (("Count", "Sample Index", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (1941.66, -446.96), "Frame", ()),
            "Random Value": ("FunctionNodeRandomValue", (1639.87, -445.68), "Frame.002", (("ID", "Integer Math", "Value"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (1192.91, -879.2), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (123.25, -301.56), "Frame", (("Input", "Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (1812.16, -366.77), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (142.71, -35.21), "Frame.003", (("Input", "SP - Fit Patch", "Geometry"), )),
            "SP - Fit Patch": ("GeometryNodeGroup", (1406.62, -831.63), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (230.22, -366.34), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (884.44, -203.21), "Frame", (("Geometry", "Reroute", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1867.74, -374.1), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Face Group Boundaries", "Boundary Edges"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (519.99, -827.89), None, (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare.002", "Result"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (2102.24, -63.06), "Frame.002", (("Geometry", "Delete Geometry", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (2287.37, -321.95), "Frame", (("Geometry", "Mesh to Curve.005", "Curve"), ("Position", "Blur Attribute", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (735.77, -836.86), None, (("Geometry", "Separate Geometry.002", "Selection"), ("Group ID", "Mesh Island.001", "Island Index"), )),
            "Switch": ("GeometryNodeSwitch", (2311.83, -309.46), "Frame.002", (("False", "Separate Geometry.003", "Selection"), ("True", "Separate Geometry.001", "Selection"), )),
            "Switch.001": ("GeometryNodeSwitch", (819.6, -40.71), "Frame.003", (("False", "Reroute.003", "Output"), ("Switch", "Compare.005", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (195.41, -316.23), "Frame.003", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (382.52, -315.39), "Frame.003", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (381.79, -158.46), "Frame.003", (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Viewer": ("GeometryNodeViewer", (3808.36, -207.28), None, (("Mesh", "Fill Curve", "Mesh"), )),
            "Warning.001": ("GeometryNodeWarning", (820.87, -283.65), "Frame.003", (("Show", "Compare.005", "Result"), )),
        }