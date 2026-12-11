from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class PROTOGeometryNodesHh(CustomGeometryGroup):
    _name = "PROTO Geometry Nodes hh"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.proto_geometry_nodes_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Filetering"):
            edge_angle = g.EdgeAngle()
            with g.Frame("Adjust this function for filter improvement"):
                math_1 = edge_angle.o.unsigned_angle ** 2.19
            edges_to_face_groups = g.EdgesToFaceGroups(math_1.blur(3) > 0.001).props(width=140.0)
            integer_math = g.IntegerMath.multiply(edges_to_face_groups, g.FaceArea().o.area.face.total(edges_to_face_groups) > 1.0)
            _random_value = g.RandomValue.vector((0.0, 0.0, 0.0), (1.0, 1.0, 1.0), integer_math, 13).props(hide=True)
            reroute = g.Reroute(input=geometry).props(width=19.0)
            separate_geometry = g.SeparateGeometry.edge(reroute, g.FaceGroupBoundaries(integer_math).props(width=154.71))
            separate_geometry_1 = g.SeparateGeometry.edge(g.DeleteGeometry.face(reroute, g.Compare.integer.equal(integer_math, 0)), g.Compare.integer.equal(g.EdgeNeighbors(), 1))
            switch = g.Switch.geometry(True, separate_geometry_1.o.selection, separate_geometry.o.selection)
        with g.Frame("Face making"):
            for_each = g.ForEachGeometryElementZone.instance(geometry=g.SplitToInstances.point(switch, group_id=g.MeshIsland().o.island_index).o.instances)
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            mesh_to_curve = g.MeshToCurve(g.RealizeInstances(for_each.input.o.element)).props(hide=True)
            sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=mesh_to_curve).props(width=335.46)
            set_position = (
                SPFlatten(Geometry=g.CurveToMesh(mesh_to_curve).props(hide=True), Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal).props(width=171.69)
                >> g.MeshToCurve()
                >> g.SetPosition(position=g.Position().o.position.blur(5, 0.5501828))
            )
            store_named_attribute = (
                SPOrientBack(Input=set_position, Orient=True, Offset=sp_mean_plane_of_curve.o.offset, Normal=sp_mean_plane_of_curve.o.normal)
                >> g.CurveToMesh()
                >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)
            )
            g.GeometryToInstance(store_named_attribute) >> geometry_2.input
        SPSetPatchInstanceType(Geometry=geometry_2.output).props(width=200.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1031.69, -501.68), "Frame.002", (("Group ID", "Edges to Face Groups", "Face Group ID"), ("Value", "Face Area", "Area"), )),
            "Blur Attribute": ("GeometryNodeBlurAttribute", (1833.9, -389.85), "Frame", (("Value", "Position", "Position"), )),
            "Blur Attribute.001": ("GeometryNodeBlurAttribute", (460.87, -493.17), "Frame.002", (("Value", "Math", "Value"), )),
            "Compare": ("FunctionNodeCompare", (627.45, -431.26), "Frame.002", (("A", "Blur Attribute.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (1229.44, -539.95), "Frame.002", (("A", "Accumulate Field", "Total"), )),
            "Compare.003": ("FunctionNodeCompare", (1697.96, -182.16), "Frame.002", (("A", "Integer Math", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (1885.04, -35.87), "Frame.002", (("A", "Edge Neighbors", "Face Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1305.08, -287.05), "Frame", (("Curve", "Mesh to Curve.004", "Curve"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (2472.35, -45.15), "Frame", (("Curve", "Group.006", "Output"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1878.67, -199.85), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Compare.003", "Result"), )),
            "Edge Angle": ("GeometryNodeInputMeshEdgeAngle", (30.12, -568.18), "Frame.002", ()),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (1722.32, -101.38), "Frame.002", ()),
            "Edges to Face Groups": ("GeometryNodeEdgesToFaceGroups", (822.83, -438.3), "Frame.002", (("Boundary Edges", "Compare", "Result"), )),
            "Face Area": ("GeometryNodeInputMeshFaceArea", (794.44, -583.39), "Frame.002", ()),
            "Face Group Boundaries": ("GeometryNodeMeshFaceSetBoundaries", (1650.53, -499.86), "Frame.002", (("Face Group ID", "Integer Math", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (419.56, -231.81), "Frame", (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (3068.95, -131.36), "Frame", (("Geometry", "Geometry to Instance", "Instances"), )),
            "Frame": ("NodeFrame", (1229.82, -71.44), None, ()),
            "Frame.001": ("NodeFrame", (219.18, -472.24), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-1465.41, 63.04), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (2849.29, -136.14), "Frame", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1694.61, -273.2), None, ()),
            "Group Output": ("NodeGroupOutput", (5221.5, -152.28), None, (("Geometry", "SP - Set Patch Instance Type", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1111.8, -116.49), "Frame", (("Geometry", "Mesh to Curve.004", "Curve"), )),
            "Group.003": ("GeometryNodeGroup", (1606.28, -196.18), "Frame", (("Geometry", "Curve to Mesh", "Mesh"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Group.006": ("GeometryNodeGroup", (2288.82, -35.8), "Frame", (("Input", "Set Position", "Geometry"), ("Normal", "Group.001", "Normal"), ("Offset", "Group.001", "Offset"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1412.66, -409.08), "Frame.002", (("Value", "Edges to Face Groups", "Face Group ID"), ("Value#1", "Compare.002", "Result"), )),
            "Math": ("ShaderNodeMath", (30.26, -35.93), "Frame.001", (("Value", "Edge Angle", "Unsigned Angle"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.2, -327.6), "Frame", ()),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (815.32, -234.83), "Frame", (("Mesh", "Realize Instances", "Geometry"), )),
            "Mesh to Curve.005": ("GeometryNodeMeshToCurve", (1833.07, -238.02), "Frame", (("Mesh", "Group.003", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (1684.22, -421.09), "Frame", ()),
            "Random Value": ("FunctionNodeRandomValue", (1639.87, -445.68), "Frame.002", (("ID", "Integer Math", "Value"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (615.28, -204.12), "Frame", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute.001": ("NodeReroute", (1812.16, -366.77), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "SP - Set Patch Instance Type": ("GeometryNodeGroup", (4885.32, -161.36), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1867.74, -374.1), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Selection", "Face Group Boundaries", "Boundary Edges"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (2102.24, -63.06), "Frame.002", (("Geometry", "Delete Geometry", "Geometry"), ("Selection", "Compare.004", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (2029.92, -296.08), "Frame", (("Geometry", "Mesh to Curve.005", "Curve"), ("Position", "Blur Attribute", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (249.34, -223.61), "Frame", (("Geometry", "Switch", "Output"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2639.47, -98.96), "Frame", (("Geometry", "Curve to Mesh.002", "Mesh"), )),
            "Switch": ("GeometryNodeSwitch", (2311.83, -309.46), "Frame.002", (("False", "Separate Geometry.003", "Selection"), ("True", "Separate Geometry.001", "Selection"), )),
        }