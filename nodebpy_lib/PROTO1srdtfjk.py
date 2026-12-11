from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitPatch import SPFitPatch
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class PROTO1srdtfjk(CustomGeometryGroup):
    _name = "PROTO 1srdtfjk"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.proto_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Filetering"):
            compare = g.EdgeAngle().o.unsigned_angle.map_range(interpolation_type="SMOOTHERSTEP").blur(3) > 0.001
            edges_to_face_groups = g.EdgesToFaceGroups(compare).props(width=140.0)
            integer_math = g.IntegerMath.multiply(edges_to_face_groups, g.FaceArea().o.area.face.total(edges_to_face_groups) > 1.0)
            _random_value = g.RandomValue.vector((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), integer_math, 13).props(hide=True)
            reroute = g.Reroute(input=geometry).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            delete_geometry = g.DeleteGeometry.face(reroute_1, g.Compare.integer.equal(integer_math, 0))
            separate_geometry = g.SeparateGeometry.edge(reroute_1, g.FaceGroupBoundaries(integer_math).props(width=154.71))
            switch = g.Switch.geometry(True, g.SeparateGeometry.edge(delete_geometry, g.Compare.integer.equal(g.EdgeNeighbors(), 1)).o.selection, separate_geometry.o.selection)
        with g.Frame("Face making"):
            mesh_island = g.MeshIsland()
            reroute_2 = g.Reroute(input=switch.o.output).props(width=19.0)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(g.SampleIndex.point.integer(reroute_2, mesh_island.o.island_count)))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            curve_to_mesh = (
                g.SeparateGeometry.edge(reroute_2, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index))
                >> g.MeshToCurve()
                >> g.CurveToMesh()
            )
            reroute_3 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
            sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=reroute_3).props(width=335.46)
            fill_curve = (
                SPFlatten(Geometry=reroute_3, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal).props(width=171.69)
                >> g.MeshToCurve()
                >> g.SetPosition(position=g.Position().o.position.blur(5, 0.5501828))
                >> g.FillCurve()
            )
            sp_orient_back = SPOrientBack(Input=fill_curve, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal)
            sp_orient_back >> geometry_2.input
        _mesh_island_1 = g.MeshIsland()
        for_each_1 = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(delete_geometry, group_id=integer_math).o.instances)
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        geometry_001 = for_each_1.generated_items.geometry(name="Geometry.001")
        merge_by_distance = g.MergeByDistance(geometry=g.RealizeInstances(geometry=for_each_1.input.o.element, realize_to_point_domain=True), distance=0.1)
        sp_fit_patch = SPFitPatch(Geometry=merge_by_distance, **{"CP Count V": 3}).props(width=570.79)
        separate_geometry_1 = g.SeparateGeometry.point(sp_fit_patch, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame():
            bounding_box = g.BoundingBox(merge_by_distance)
            bounding_box_1 = g.BoundingBox(separate_geometry_1.o.inverted)
            compare_1 = bounding_box_1.o.max - bounding_box_1.o.min > (bounding_box.o.max - bounding_box.o.min) * (2.0, 2.0, 2.0)
            _warning = g.Warning(show=compare_1, message="Some patches did not converged and have been skipped").props(width=353.16)
        g.GeometryToInstance(compare_1.switch.geometry(sp_fit_patch)) >> geometry_3.input
        merge_by_distance >> geometry_001.input
        store_named_attribute = g.StoreNamedAttribute.instance.integer(geometry_3.output, name="SP_type", value=5).props(width=140.0)
        viewer = g.Viewer()
        viewer.items.geometry(reroute, "Geometry")
        viewer.items.boolean(compare, "Value")

        store_named_attribute >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1007.87, -488.97), "Frame.002", (("Group ID", "Edges to Face Groups", "Face Group ID"), ("Value", "Face Area", "Area"), )),
            "Blur Attribute": ("GeometryNodeBlurAttribute", (2094.92, -373.04), "Frame", (("Value", "Position", "Position"), )),
            "Blur Attribute.001": ("GeometryNodeBlurAttribute", (437.04, -480.47), "Frame.002", (("Value", "Map Range", "Result"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (30.33, -187.96), "Frame.003", (("Geometry", "Merge by Distance", "Geometry"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (216.71, -30.18), "Frame.003", (("Geometry", "Separate Geometry.004", "Inverted"), )),
            "Compare": ("FunctionNodeCompare", (603.63, -418.56), "Frame.002", (("A", "Blur Attribute.001", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (725.68, -356.78), "Frame", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "Compare.002": ("FunctionNodeCompare", (1205.61, -527.25), "Frame.002", (("A", "Accumulate Field", "Total"), )),
            "Compare.003": ("FunctionNodeCompare", (1608.25, -182.23), "Frame.002", (("A", "Integer Math", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (1795.33, -35.95), "Frame.002", (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.005": ("FunctionNodeCompare", (583.78, -39.52), "Frame.003", (("A", "Vector Math.002", "Vector"), ("B", "Vector Math.001", "Vector"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1240.55, -237.61), "Frame", (("Curve", "Mesh to Curve.004", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1788.96, -199.92), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare.003", "Result"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (29.97, -547.11), "Frame.002", ()),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1632.6, -101.46), "Frame.002", ()),
            "Edges to Face Groups": ("GeometryNodeEdgesToFaceGroups", (799.0, -425.59), "Frame.002", (("Boundary Edges", "Compare", "Result"), )),
            "Face Area": ("GeometryNodeInputMeshFaceArea", (770.61, -570.69), "Frame.002", ()),
            "Face Group Boundaries": ("GeometryNodeMeshFaceSetBoundaries", (1626.71, -487.15), "Frame.002", (("Face Group ID", "Integer Math", "Value"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (2463.54, -181.02), "Frame", (("Curve", "Set Position", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (556.15, -309.64), "Frame", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (550.08, -935.22), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2826.88, -56.25), "Frame", (("Geometry", "Group.006", "Output"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (3412.87, -787.01), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry.001", "Merge by Distance", "Geometry"), )),
            "Frame": ("NodeFrame", (1093.24, 6.39), None, ()),
            "Frame.002": ("NodeFrame", (-1441.59, 50.33), None, ()),
            "Frame.003": ("NodeFrame", (2030.82, -1035.0), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (3161.38, -804.11), None, (("Geometry", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1694.61, -273.2), None, ()),
            "Group Output": ("NodeGroupOutput", (4193.8, -930.6), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1424.25, -131.64), "Frame", (("Geometry", "Reroute.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1892.33, -212.53), "Frame", (("Geometry", "Reroute.002", "Output"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Group.006": ("GeometryNodeGroup", (2644.67, -45.4), "Frame", (("Input", "Fill Curve", "Mesh"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1388.84, -396.38), "Frame.002", (("Value", "Edges to Face Groups", "Face Group ID"), ("Value#1", "Compare.002", "Result"), )),
            "Map Range": ("ShaderNodeMapRange", (241.95, -465.03), "Frame.002", (("Value", "Edge Angle", "Unsigned Angle"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (982.13, -1002.13), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.13, -444.05), "Frame", ()),
            "Mesh Island.001": ("GeometryNodeInputMeshIsland", (21.4, -1043.08), None, ()),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (1072.76, -250.23), "Frame", (("Mesh", "Separate Geometry", "Selection"), )),
            "Mesh to Curve.005": ("GeometryNodeMeshToCurve", (2090.52, -253.42), "Frame", (("Mesh", "Group.003", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1811.81, -715.59), None, ()),
            "Points": ("GeometryNodePoints", (385.72, -359.68), "Frame", (("Count", "Sample Index", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (1945.24, -404.28), "Frame", ()),
            "Random Value": ("FunctionNodeRandomValue", (1616.05, -432.98), "Frame.002", (("ID", "Integer Math", "Value"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (779.85, -974.26), None, (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Reroute": ("NodeReroute", (123.25, -291.09), "Frame", (("Input", "Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (1526.37, -334.83), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (1403.97, -264.83), "Frame", (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.003": ("NodeReroute", (637.98, -347.61), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "SP - Fit Patch": ("GeometryNodeGroup", (1394.76, -894.97), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (230.22, -355.87), "Frame", (("Geometry", "Reroute", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (884.44, -192.74), "Frame", (("Geometry", "Reroute", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1978.39, -358.7), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Face Group Boundaries", "Boundary Edges"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (2012.53, -63.13), "Frame.002", (("Geometry", "Delete Geometry", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (2080.67, -748.48), None, (("Geometry", "SP - Fit Patch", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (2287.37, -311.48), "Frame", (("Geometry", "Mesh to Curve.005", "Curve"), ("Position", "Blur Attribute", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (322.71, -931.92), None, (("Geometry", "Delete Geometry", "Geometry"), ("Group ID", "Integer Math", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3820.4, -883.37), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "Switch": ("GeometryNodeSwitch", (2288.01, -296.75), "Frame.002", (("False", "Separate Geometry.003", "Selection"), ("True", "Separate Geometry.001", "Selection"), )),
            "Switch.001": ("GeometryNodeSwitch", (2882.37, -826.4), None, (("False", "SP - Fit Patch", "Geometry"), ("Switch", "Compare.005", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (195.74, -197.23), "Frame.003", (("Vector", "Bounding Box", "Max"), ("Vector#1", "Bounding Box", "Min"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (382.86, -196.39), "Frame.003", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (382.12, -39.45), "Frame.003", (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Viewer": ("GeometryNodeViewer", (-675.44, -266.23), None, (("Geometry", "Reroute.003", "Output"), ("Value", "Compare", "Result"), )),
            "Warning.001": ("GeometryNodeWarning", (821.21, -164.64), "Frame.003", (("Show", "Compare.005", "Result"), )),
        }