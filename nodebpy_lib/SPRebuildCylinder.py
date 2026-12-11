from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPGlobalToLocal import SPGlobalToLocal


class SPRebuildCylinder(CustomGeometryGroup):
    _name = "SP - Rebuild Cylinder"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_rebuild_cylinder", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to sample a value on")
        geometry_1 = tree.outputs.geometry("Geometry")
        radius = tree.outputs.float("Radius")
        length = tree.outputs.float("Length")
        transform = tree.outputs.matrix("Transform")

        with g.Frame():
            named_attribute = g.NamedAttribute.vector("axis3_cylinder")
            named_attribute_1 = g.NamedAttribute.float("radius_length")
        sample_index = g.SampleIndex.point.float(geometry, named_attribute_1.o.attribute)
        sample_index_1 = g.SampleIndex.point.float(geometry, named_attribute_1.o.attribute, 1)
        sample_index_2 = g.SampleIndex.point.vector(geometry, named_attribute.o.attribute, 1)
        sample_index_3 = g.SampleIndex.point.vector(geometry, named_attribute.o.attribute, 2)
        sp_global_to_local = SPGlobalToLocal(Vector=g.SampleIndex.point.vector(geometry, named_attribute.o.attribute), **{"Object Transform": g.ObjectInfo(g.SelfObject()).o.transform})
        vector = sample_index_2.o.value.cross(sample_index_3)
        combine_matrix = g.CombineMatrix(column_1_row_1=sample_index_3.o.value.x, column_1_row_2=sample_index_3.o.value.y, column_1_row_3=sample_index_3.o.value.z, column_2_row_1=vector.x, column_2_row_2=vector.y, column_2_row_3=vector.z, column_3_row_1=sample_index_2.o.value.x, column_3_row_2=sample_index_2.o.value.y, column_3_row_3=sample_index_2.o.value.z, column_4_row_1=sp_global_to_local.o.vector.x, column_4_row_2=sp_global_to_local.o.vector.y, column_4_row_3=sp_global_to_local.o.vector.z)
        (
            ((g.JoinGeometry((g.MeshLine.end_points(2), g.PointsToVertices(g.Points(position=(1.0, 0.0, 0.5))))) >> g.TransformGeometry(scale=g.CombineXYZ(x=sample_index, z=sample_index_1))).props(width=140.0) >> g.TransformGeometry(transform=combine_matrix, mode="Matrix")).props(width=140.0)
            >> geometry_1
        )

        sample_index >> radius
        sample_index_1 >> length
        combine_matrix >> transform

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Matrix": ("FunctionNodeCombineMatrix", (1054.52, 565.24), None, (("Column 1 Row 1", "Separate XYZ", "X"), ("Column 1 Row 2", "Separate XYZ", "Y"), ("Column 1 Row 3", "Separate XYZ", "Z"), ("Column 2 Row 1", "Separate XYZ.001", "X"), ("Column 2 Row 2", "Separate XYZ.001", "Y"), ("Column 2 Row 3", "Separate XYZ.001", "Z"), ("Column 3 Row 1", "Separate XYZ.003", "X"), ("Column 3 Row 2", "Separate XYZ.003", "Y"), ("Column 3 Row 3", "Separate XYZ.003", "Z"), ("Column 4 Row 1", "Separate XYZ.002", "X"), ("Column 4 Row 2", "Separate XYZ.002", "Y"), ("Column 4 Row 3", "Separate XYZ.002", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (935.25, -543.42), None, (("X", "Sample Index.001", "Value"), ("Z", "Sample Index.002", "Value"), )),
            "Frame": ("NodeFrame", (-176.29, -232.41), None, ()),
            "Group Input": ("NodeGroupInput", (-318.41, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1632.16, -135.67), None, (("Geometry", "Transform Geometry", "Geometry"), ("Length", "Sample Index.002", "Value"), ("Radius", "Sample Index.001", "Value"), ("Transform", "Combine Matrix", "Matrix"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (583.92, -647.18), None, (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Points to Vertices", "Mesh"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (178.17, -528.72), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.05, -30.22), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (31.79, -162.87), "Frame", ()),
            "Object Info": ("GeometryNodeObjectInfo", (-141.89, 452.17), None, (("Object", "Self Object", "Self Object"), )),
            "Points": ("GeometryNodePoints", (179.51, -844.11), None, ()),
            "Points to Vertices": ("GeometryNodePointsToVertices", (368.84, -758.91), None, (("Points", "Points", "Points"), )),
            "SP - Global to Local": ("GeometryNodeGroup", (609.61, 529.95), None, (("Object Transform", "Object Info", "Transform"), ("Vector", "Sample Index", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (385.11, 563.2), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (368.54, -139.26), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (366.47, -344.4), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (387.93, 355.64), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (385.34, 156.33), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Self Object": ("GeometryNodeSelfObject", (-305.95, 315.36), None, ()),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (872.13, 542.6), None, (("Vector", "Sample Index.004", "Value"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (868.48, 410.53), None, (("Vector", "Vector Math", "Vector"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (861.05, 144.22), None, (("Vector", "SP - Global to Local", "Vector"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (856.38, 275.72), None, (("Vector", "Sample Index.003", "Value"), )),
            "Transform Geometry": ("GeometryNodeTransform", (1377.79, -250.38), None, (("Geometry", "Transform Geometry.001", "Geometry"), ("Transform", "Combine Matrix", "Matrix"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1111.83, -346.95), None, (("Geometry", "Join Geometry", "Geometry"), ("Scale", "Combine XYZ", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (570.2, 301.04), None, (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Sample Index.004", "Value"), )),
        }