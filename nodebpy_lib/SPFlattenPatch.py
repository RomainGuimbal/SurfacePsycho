from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class SPFlattenPatch(CustomGeometryGroup):
    _name = "SP - Flatten Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_flatten_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        influence = tree.inputs.float("Influence", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        custom_plane = tree.inputs.object("Custom Plane", description="Mean plane if empty", optional_label=True)
        use_offset = tree.inputs.boolean("Use Offset", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=custom_plane, transform_space="RELATIVE")
        compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        reroute = g.Reroute(input=geometry).props(width=19.0)
        separate_geometry = g.SeparateGeometry.edge(geometry, (influence > 0.5) & g.Compare.integer.equal(g.EdgeNeighbors(), 1))
        with g.Frame("FlatPatch Case"):
            domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch = g.Compare.integer.equal(domain_size.o.point_count, 0).o.result.switch.geometry(separate_geometry.o.selection, separate_geometry.o.inverted)
        combine_transform = g.CombineTransform(translation=object_info.o.transform.translation, rotation=object_info.o.transform.rotation)
        sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=(switch >> g.MeshToCurve()).props(hide=True))
        combine_transform_1 = g.CombineTransform(translation=sp_mean_plane_of_curve.o.offset, rotation=object_info.o.transform.rotation)
        reroute_1 = g.Reroute(input=sp_mean_plane_of_curve.o.offset).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_mean_plane_of_curve.o.normal).props(width=19.0)
        sp_orient_back = SPOrientBack(Input=SPFlatten(Geometry=reroute, Orient=True, Offset=reroute_1, Normal=reroute_2), Orient=True, Offset=reroute_1, Normal=reroute_2)
        _combine_matrix = g.CombineMatrix(column_3_row_1=sp_mean_plane_of_curve.o.normal.x, column_3_row_2=sp_mean_plane_of_curve.o.normal.y, column_3_row_3=sp_mean_plane_of_curve.o.normal.z, column_4_row_1=sp_mean_plane_of_curve.o.offset.x, column_4_row_2=sp_mean_plane_of_curve.o.offset.y, column_4_row_3=sp_mean_plane_of_curve.o.offset.z)
        reroute_3 = g.Reroute(input=use_offset.switch.matrix(combine_transform_1, combine_transform)).props(width=19.0)
        transform_geometry = ((g.TransformGeometry(geometry=reroute, transform=reroute_3.o.output.invert(), mode="Matrix").props(width=140.0) >> g.TransformGeometry(scale=(1.0, 1.0, 0.0))).props(width=140.0) >> g.TransformGeometry(transform=reroute_3, mode="Matrix")).props(width=140.0)
        sample_index = (
            compare.o.result.switch.geometry(transform_geometry, sp_orient_back)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        set_position = g.SetPosition(geometry=reroute, position=g.Mix.vector(influence, g.Position(), sample_index, clamp_factor=False).o.result_vector)

        set_position >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (-1116.09, -283.31), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Combine Matrix": ("FunctionNodeCombineMatrix", (278.95, -479.45), None, (("Column 3 Row 1", "Separate XYZ", "X"), ("Column 3 Row 2", "Separate XYZ", "Y"), ("Column 3 Row 3", "Separate XYZ", "Z"), ("Column 4 Row 1", "Separate XYZ.001", "X"), ("Column 4 Row 2", "Separate XYZ.001", "Y"), ("Column 4 Row 3", "Separate XYZ.001", "Z"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (-37.19, 364.14), None, (("Rotation", "Separate Transform", "Rotation"), ("Translation", "Group.004", "Offset"), )),
            "Combine Transform.001": ("FunctionNodeCombineTransform", (-33.02, 171.89), None, (("Rotation", "Separate Transform", "Rotation"), ("Translation", "Separate Transform", "Translation"), )),
            "Compare": ("FunctionNodeCompare", (-1296.45, -361.97), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Compare.001": ("FunctionNodeCompare", (-612.64, 538.81), None, (("A", "Object Info", "Scale"), )),
            "Compare.002": ("FunctionNodeCompare", (-1293.42, -190.91), None, (("A", "Group Input", "Influence"), )),
            "Compare.003": ("FunctionNodeCompare", (181.55, -41.22), "Frame", (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.07, -36.04), "Frame", (("Geometry", "Separate Geometry", "Selection"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-1497.03, -427.62), None, ()),
            "Frame": ("NodeFrame", (-933.35, -374.26), None, ()),
            "Group Input": ("NodeGroupInput", (-1495.3, 41.09), None, ()),
            "Group Output": ("NodeGroupOutput", (2025.86, 36.82), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (509.8, -207.18), None, (("Input", "Group.005", "Geometry"), ("Normal", "Reroute.003", "Output"), ("Offset", "Reroute.002", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-206.76, -310.95), None, (("Geometry", "Mesh to Curve", "Curve"), )),
            "Group.005": ("GeometryNodeGroup", (340.92, -124.43), None, (("Geometry", "Reroute.004", "Output"), ("Normal", "Reroute.003", "Output"), ("Offset", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1259.14, -286.93), None, ()),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (481.57, 152.96), None, (("Matrix", "Reroute.001", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-377.71, -411.8), None, (("Mesh", "Switch", "Output"), )),
            "Mix": ("ShaderNodeMix", (1660.53, -79.35), None, (("A#1", "Position", "Position"), ("B#1", "Sample Index", "Value"), ("Factor", "Group Input", "Influence"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-1048.08, 233.52), None, (("Object", "Group Input", "Custom Plane"), )),
            "Position": ("GeometryNodeInputPosition", (1420.79, -36.73), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (1259.14, -228.54), None, ()),
            "Reroute.001": ("NodeReroute", (403.66, 37.1), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.002": ("NodeReroute", (277.31, -312.53), None, (("Input", "Group.004", "Offset"), )),
            "Reroute.003": ("NodeReroute", (278.82, -334.52), None, (("Input", "Group.004", "Normal"), )),
            "Reroute.004": ("NodeReroute", (204.42, -64.52), None, (("Input", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1424.81, -116.44), None, (("Geometry", "Switch.002", "Output"), ("Index", "Index", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-950.8, -178.32), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Separate Transform": ("FunctionNodeSeparateTransform", (-276.67, 232.6), None, (("Transform", "Object Info", "Transform"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (94.24, -577.49), None, (("Vector", "Group.004", "Normal"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (92.67, -705.58), None, (("Vector", "Group.004", "Offset"), )),
            "Set Position": ("GeometryNodeSetPosition", (1852.75, 34.94), None, (("Geometry", "Reroute.004", "Output"), ("Position", "Mix", "Result#1"), )),
            "Switch": ("GeometryNodeSwitch", (339.29, -40.75), "Frame", (("False", "Separate Geometry", "Selection"), ("Switch", "Compare.003", "Result"), ("True", "Separate Geometry", "Inverted"), )),
            "Switch.001": ("GeometryNodeSwitch", (176.67, 260.66), None, (("False", "Combine Transform", "Transform"), ("Switch", "Group Input", "Use Offset"), ("True", "Combine Transform.001", "Transform"), )),
            "Switch.002": ("GeometryNodeSwitch", (1255.64, 243.9), None, (("False", "Transform Geometry.002", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Group.003", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (691.6, 179.58), None, (("Geometry", "Reroute.004", "Output"), ("Transform", "Invert Matrix", "Matrix"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (881.62, 298.07), None, (("Geometry", "Transform Geometry", "Geometry"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1065.61, 155.75), None, (("Geometry", "Transform Geometry.001", "Geometry"), ("Transform", "Reroute.001", "Output"), )),
        }