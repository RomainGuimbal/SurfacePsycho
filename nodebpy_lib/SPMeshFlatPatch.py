from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPDenseMeshFromContour import SPDenseMeshFromContour
from nodebpy_lib.utils.SPOrientBackMatrix import SPOrientBackMatrix
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentIndex import SPStoreSegmentIndex


class SPMeshFlatPatch(CustomGeometryGroup):
    _name = "SP - Mesh FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_mesh_flatpatch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Point cloud or mesh to merge points of")
        orient = tree.inputs.boolean("Orient", False, structure_type="SINGLE", force_non_field=True)
        transform = tree.inputs.matrix("Transform")
        flip_normal = tree.inputs.boolean("Flip Normal", False, structure_type="SINGLE", force_non_field=True)
        force_interior_density = tree.inputs.boolean("Force Interior Density", False, structure_type="SINGLE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 16, min_value=1, structure_type="SINGLE", force_non_field=True)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=orient).props(width=19.0)
        with g.Frame("Interior density"):
            reroute_1 = g.Reroute(input=resolution).props(width=19.0)
            sp_dense_mesh_from_contour = SPDenseMeshFromContour(**{"Trim Contour": geometry, "Vertices U": reroute_1, "Vertices V": reroute_1}).props(width=272.49)
        reroute_2 = g.Reroute(input=flip_normal).props(width=19.0, hide=True)
        with g.Frame("N Gon"):
            mesh_to_curve = (g.MergeByDistance(geometry=geometry, selection=g.VertexNeighbors().props(hide_outputs=["Face Count"]).o.vertex_count < 2, distance=0.00001) >> g.MeshToCurve()).props(hide=True)
            with g.Frame("N-gon mode fails since 5.2"):
                fill_curve = mesh_to_curve >> g.FillCurve()
        switch = g.Reroute(input=force_interior_density).props(width=19.0).o.output.switch.geometry(fill_curve, sp_dense_mesh_from_contour).props(hide=True)
        with g.Frame("Too many outer contours warning"):
            sample_index = g.SampleIndex.point.integer(switch, g.MeshIsland().o.island_count).props(label="Sample 0", hide=True)
            _warning = g.Warning.warning(sample_index > 1, "Several Islands, split to different objects before exporting").props(width=379.81)
        store_named_attribute = (SPStoreSegmentIndex(**{"UV Mesh": switch}, Contour=g.Reroute(input=geometry).props(width=19.0)).props(width=289.21) >> g.StoreNamedAttribute.corner.vector_2d(name="UVMap", value=g.Position())).props(width=140.0)
        sp_orient_back_matrix = SPOrientBackMatrix(Input=store_named_attribute, Orient=reroute, Transform=transform).props(width=180.0)
        with g.Frame("Normal flip"):
            vector_math = g.VectorMath.dot_product(vector_001=g.SampleIndex.face.vector(sp_orient_back_matrix, g.Normal(True).o.normal))
            compare = vector_math.o.value < 0.0
        switch_1 = g.Reroute(input=reroute.o.output).props(width=19.0).o.output.switch.boolean(reroute_2, (reroute_2.o.output ^ compare).props(hide=True))
        flip_faces = g.FlipFaces(mesh=sp_orient_back_matrix, selection=switch_1)

        flip_faces >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (2494.84, -597.0), None, (("Boolean", "Reroute.017", "Output"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare": ("FunctionNodeCompare", (208.63, -67.87), "Frame.001", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.001": ("FunctionNodeCompare", (372.64, -36.24), "Frame.003", (("A", "Sample Index.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (563.39, -79.21), "Frame.008", (("A", "Vector Math.002", "Value"), )),
            "Fill Curve.001": ("GeometryNodeFillCurve", (30.09, -35.95), "Frame.002", (("Curve", "Mesh to Curve.003", "Curve"), )),
            "Flip Faces.001": ("GeometryNodeFlipFaces", (2853.5, -353.96), None, (("Mesh", "Group.009", "Output"), ("Selection", "Switch.006", "Output"), )),
            "Frame": ("NodeFrame", (75.01, -609.32), None, ()),
            "Frame.001": ("NodeFrame", (-305.47, -113.75), None, ()),
            "Frame.002": ("NodeFrame", (690.35, -36.04), "Frame.001", ()),
            "Frame.003": ("NodeFrame", (902.65, 50.86), None, ()),
            "Frame.008": ("NodeFrame", (1690.41, -573.85), None, ()),
            "Group Input": ("NodeGroupInput", (-539.28, -393.97), None, ()),
            "Group Output": ("NodeGroupOutput", (3054.76, -327.72), None, (("Output", "Flip Faces.001", "Mesh"), )),
            "Group.007": ("GeometryNodeGroup", (1058.79, -232.31), None, (("Contour", "Reroute.004", "Output"), ("UV Mesh", "Switch", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (1622.29, -346.89), None, (("Input", "Store Named Attribute", "Geometry"), ("Orient", "Reroute", "Output"), ("Transform", "Group Input", "Transform"), )),
            "Group.015": ("GeometryNodeGroup", (66.77, -35.9), "Frame", (("Trim Contour", "Group Input", "Geometry"), ("Vertices U", "Reroute.003", "Output"), ("Vertices V", "Reroute.003", "Output"), )),
            "Merge by Distance.003": ("GeometryNodeMergeByDistance", (374.44, -83.28), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.04, -83.14), "Frame.003", ()),
            "Mesh to Curve.003": ("GeometryNodeMeshToCurve", (535.15, -124.66), "Frame.001", (("Mesh", "Merge by Distance.003", "Geometry"), )),
            "Normal.002": ("GeometryNodeInputNormal", (30.18, -182.13), "Frame.008", ()),
            "Position": ("GeometryNodeInputPosition", (1203.21, -375.89), None, ()),
            "Reroute": ("NodeReroute", (1464.21, -451.9), None, (("Input", "Group Input", "Orient"), )),
            "Reroute.001": ("NodeReroute", (1595.93, -507.74), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (527.69, -532.04), None, (("Input", "Group Input", "Force Interior Density"), )),
            "Reroute.003": ("NodeReroute", (35.21, -147.55), "Frame", (("Input", "Group Input", "Resolution"), )),
            "Reroute.004": ("NodeReroute", (967.6, -426.33), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.017": ("NodeReroute", (2426.09, -552.34), None, (("Input", "Group Input", "Flip Normal"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (210.11, -131.06), "Frame.003", (("Geometry", "Switch", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (227.51, -35.84), "Frame.008", (("Geometry", "Group.009", "Output"), ("Value", "Normal.002", "Normal"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1377.47, -222.07), None, (("Geometry", "Group.007", "UV Mesh"), ("Value", "Position", "Position"), )),
            "Switch": ("GeometryNodeSwitch", (825.51, -284.9), None, (("False", "Fill Curve.001", "Mesh"), ("Switch", "Reroute.002", "Output"), ("True", "Group.015", "UV Mesh"), )),
            "Switch.006": ("GeometryNodeSwitch", (2655.14, -446.42), None, (("False", "Reroute.017", "Output"), ("Switch", "Reroute.001", "Output"), ("True", "Boolean Math.003", "Boolean"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (401.09, -83.98), "Frame.008", (("Vector#1", "Sample Index.002", "Value"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.2, -108.54), "Frame.001", ()),
            "Warning": ("GeometryNodeWarning", (559.91, -42.63), "Frame.003", (("Show", "Compare.001", "Result"), )),
        }