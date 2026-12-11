from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class SPDenseMeshFromContour(CustomGeometryGroup):
    _name = "SP - Dense Mesh from Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_mesh_generator_from_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        trim_contour = tree.inputs.geometry("Trim Contour")
        vertices_u = tree.inputs.integer("Vertices U", 16, min_value=1, structure_type="SINGLE", force_non_field=True)
        vertices_v = tree.inputs.integer("Vertices V", 16, min_value=1, structure_type="SINGLE", force_non_field=True)
        min_u = tree.inputs.float("Min U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_u = tree.inputs.float("Max U", 1.0, min_value=-10_000.0, max_value=10_000.0)
        min_v = tree.inputs.float("Min V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 1.0, min_value=-10_000.0, max_value=10_000.0)
        clamp_range = tree.inputs.boolean("Clamp Range", False)
        uv_mesh = tree.outputs.geometry("UV Mesh")

        with g.Frame("Duplicate corners for fix"):
            index = g.Index()
            reroute = g.Reroute(input=vertices_u).props(width=19.0)
            integer_math = (reroute.o.output * g.Reroute(input=vertices_v).props(width=19.0)).props(hide=True)
            boolean_math = (g.Compare.integer.equal(index, integer_math - reroute).o.result | g.Compare.integer.equal(index, integer_math - 1)).props(hide=True)
            boolean_math_1 = (g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, reroute.o.output - 1)).props(hide=True)
            boolean_math_2 = (boolean_math | boolean_math_1).props(hide=True)
        with g.Frame("Grid"):
            mesh_to_curve = (
                SPGridMesh(**{"U Count": vertices_u, "V Count": vertices_v}).props(width=181.95)
                >> g.ExtrudeMesh.vertices(selection=boolean_math_2, offset_scale=0.0)
                >> g.Triangulate(quad_method="Fixed", n_gon_method="Clip")
                >> g.DeleteGeometry.only_faces(domain="FACE")
                >> g.MeshToCurve()
            )
        with g.Frame():
            reroute_1 = g.Reroute(input=trim_contour).props(width=19.0)
            attribute_statistic = g.AttributeStatistic.point.vector(reroute_1, attribute=g.Position()).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Standard Deviation", "Variance"])
            mesh_to_curve_1 = (
                (g.TransformGeometry(geometry=reroute_1, translation=(0.0, 0.0, 0.0) - attribute_statistic.o.min).props(width=140.0) >> g.TransformGeometry(scale=(1.0, 1.0, 1.0) / attribute_statistic.o.range)).props(width=140.0)
                >> g.MergeByDistance(distance=0.00001)
                >> g.MeshToCurve()
            )
        combine_xyz = g.CombineXYZ(x=g.Reroute(input=max_u).props(width=19.0), y=g.Reroute(input=max_v).props(width=19.0))
        combine_xyz_1 = g.CombineXYZ(x=g.Reroute(input=min_u).props(width=19.0), y=g.Reroute(input=min_v).props(width=19.0))
        map_range = g.Position().o.position.map_range(combine_xyz_1, combine_xyz, combine_xyz_1, combine_xyz)
        with g.Frame():
            merge_by_distance = (
                (g.JoinGeometry((mesh_to_curve_1, mesh_to_curve)) >> g.FillCurve() >> g.TransformGeometry(translation=attribute_statistic.o.min, scale=attribute_statistic.o.range)).props(width=140.0)
                >> g.DeleteGeometry.point(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 0))
                >> g.MergeByDistance(distance=0.00001)
            )
        (
            (clamp_range.switch.geometry(merge_by_distance, g.SetPosition(geometry=merge_by_distance, position=map_range)) >> g.StoreNamedAttribute.corner.vector_2d(name="UVMap", value=g.Position())).props(width=140.0)
            >> uv_mesh
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (213.43, -235.98), "Frame.006", (("Attribute", "Position.002", "Position"), ("Geometry", "Reroute.004", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (775.42, -212.53), "Frame.003", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (775.42, -261.28), "Frame.003", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (775.42, -310.03), "Frame.003", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (2082.95, -645.73), None, (("X", "Reroute.007", "Output"), ("Y", "Reroute.009", "Output"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (2080.78, -774.01), None, (("X", "Reroute.006", "Output"), ("Y", "Reroute.008", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (575.44, -35.88), "Frame.003", (("A", "Index", "Index"), ("B", "Integer Math.003", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (575.44, -192.37), "Frame.003", (("A", "Index", "Index"), ("B", "Integer Math.004", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (575.44, -348.86), "Frame.003", (("A", "Index", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (575.44, -505.35), "Frame.003", (("A", "Index", "Index"), ("B", "Integer Math.005", "Value"), )),
            "Compare.010": ("FunctionNodeCompare", (606.57, -218.59), "Frame.007", (("A", "Vertex Neighbors.001", "Vertex Count"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (596.37, -70.77), "Frame", (("Geometry", "Triangulate", "Mesh"), )),
            "Delete Geometry.003": ("GeometryNodeDeleteGeometry", (688.66, -38.34), "Frame.007", (("Geometry", "Transform Geometry.003", "Geometry"), ("Selection", "Compare.010", "Result"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (246.7, -37.41), "Frame", (("Mesh", "Group.003", "Mesh"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (216.35, -85.42), "Frame.007", (("Curve", "Join Geometry.006", "Geometry"), )),
            "Frame": ("NodeFrame", (235.59, -257.26), None, ()),
            "Frame.003": ("NodeFrame", (-570.91, -634.73), None, ()),
            "Frame.006": ("NodeFrame", (-396.53, 304.94), None, ()),
            "Frame.007": ("NodeFrame", (1358.47, 207.53), None, ()),
            "Group Input": ("NodeGroupInput", (-1931.51, -290.7), None, ()),
            "Group Output": ("NodeGroupOutput", (3213.34, -347.51), None, (("UV Mesh", "Store Named Attribute.001", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (30.33, -36.06), "Frame", (("U Count", "Group Input", "Vertices U"), ("V Count", "Group Input", "Vertices V"), )),
            "Index": ("GeometryNodeInputIndex", (342.43, -82.24), "Frame.003", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (118.3, -342.96), "Frame.003", (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (323.3, -167.16), "Frame.003", (("Value", "Integer Math.002", "Value"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (326.32, -313.78), "Frame.003", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (320.69, -458.88), "Frame.003", (("Value", "Reroute.001", "Output"), )),
            "Join Geometry.006": ("GeometryNodeJoinGeometry", (30.11, -113.4), "Frame.007", (("Geometry", "Mesh to Curve.002", "Curve"), ("Geometry", "Mesh to Curve.003", "Curve"), )),
            "Map Range": ("ShaderNodeMapRange", (2327.46, -532.99), None, (("From Max#1", "Combine XYZ.001", "Vector"), ("From Min#1", "Combine XYZ", "Vector"), ("To Max#1", "Combine XYZ.001", "Vector"), ("To Min#1", "Combine XYZ", "Vector"), ("Vector", "Position", "Position"), )),
            "Merge by Distance.004": ("GeometryNodeMergeByDistance", (1190.45, -81.27), "Frame.006", (("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Merge by Distance.007": ("GeometryNodeMergeByDistance", (909.56, -50.86), "Frame.007", (("Geometry", "Delete Geometry.003", "Geometry"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (762.06, -93.35), "Frame", (("Mesh", "Delete Geometry", "Geometry"), )),
            "Mesh to Curve.003": ("GeometryNodeMeshToCurve", (1362.49, -85.4), "Frame.006", (("Mesh", "Merge by Distance.004", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (2080.1, -588.36), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (2810.87, -401.27), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (30.14, -379.15), "Frame.006", ()),
            "Reroute": ("NodeReroute", (35.21, -255.97), "Frame.003", (("Input", "Group Input", "Vertices V"), )),
            "Reroute.001": ("NodeReroute", (44.31, -222.97), "Frame.003", (("Input", "Group Input", "Vertices U"), )),
            "Reroute.004": ("NodeReroute", (126.92, -77.61), "Frame.006", (("Input", "Group Input", "Trim Contour"), )),
            "Reroute.006": ("NodeReroute", (2024.19, -717.3), None, (("Input", "Group Input", "Max U"), )),
            "Reroute.007": ("NodeReroute", (2029.73, -696.56), None, (("Input", "Group Input", "Min U"), )),
            "Reroute.008": ("NodeReroute", (2008.9, -757.98), None, (("Input", "Group Input", "Max V"), )),
            "Reroute.009": ("NodeReroute", (2018.38, -737.98), None, (("Input", "Group Input", "Min V"), )),
            "Set Position": ("GeometryNodeSetPosition", (2541.3, -376.42), None, (("Geometry", "Merge by Distance.007", "Geometry"), ("Position", "Map Range", "Vector"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3000.87, -254.26), None, (("Geometry", "Switch", "Output"), ("Value", "Position.001", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (2802.85, -198.68), None, (("False", "Merge by Distance.007", "Geometry"), ("Switch", "Group Input", "Clamp Range"), ("True", "Set Position", "Geometry"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (803.66, -95.42), "Frame.006", (("Geometry", "Transform Geometry.002", "Geometry"), ("Scale", "Vector Math.002", "Vector"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (628.11, -30.31), "Frame.006", (("Geometry", "Reroute.004", "Output"), ("Translation", "Vector Math.003", "Vector"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (408.74, -30.02), "Frame.007", (("Geometry", "Fill Curve.001", "Mesh"), ("Scale", "Attribute Statistic", "Range"), ("Translation", "Attribute Statistic", "Min"), )),
            "Triangulate": ("GeometryNodeTriangulate", (429.63, -60.19), "Frame", (("Mesh", "Extrude Mesh", "Mesh"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (403.95, -321.64), "Frame.006", (("Vector#1", "Attribute Statistic", "Range"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (411.09, -100.32), "Frame.006", (("Vector#1", "Attribute Statistic", "Min"), )),
            "Vertex Neighbors.001": ("GeometryNodeInputMeshVertexNeighbors", (414.27, -282.57), "Frame.007", ()),
        }