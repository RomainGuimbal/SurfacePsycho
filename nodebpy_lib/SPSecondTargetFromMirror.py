from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSecondTargetFromMirror(CustomGeometryGroup):
    _name = "SP - Second Target from Mirror"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_second_target_from_mirror", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object = tree.inputs.object("Object")
        axis = tree.inputs.menu("Axis", "X", optional_label=True, structure_type="SINGLE", force_non_field=True)
        mirror_object = tree.inputs.object("Mirror Object")
        name = tree.inputs.string("Name", "CP_any_order_surf")
        geometry = tree.outputs.geometry("Geometry")
        transform = tree.outputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the object")

        menu_switch = g.MenuSwitch.vector(axis, {"X": (1.0, 0.0, 0.0), "Y": (0.0, 1.0, 0.0), "Z": (0.0, 0.0, 1.0)}).props(label="Axis")
        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        multiply_matrices = g.MultiplyMatrices(matrix=object_info.o.transform, matrix_001=g.ObjectInfo(object).o.transform.invert())
        object_info_1 = g.ObjectInfo(object=mirror_object, transform_space="RELATIVE")
        with g.Frame("Mirror transform"):
            combine_transform = g.CombineTransform(translation=object_info_1.o.location, rotation=object_info_1.o.rotation).props(hide_inputs=["Scale"])
            reroute = g.Reroute(input=menu_switch.o.output).props(width=9.5)
            reroute_1 = g.Reroute(input=combine_transform.o.transform).props(width=9.5)
            combine_transform_1 = g.CombineTransform(scale=(1.0, 1.0, 1.0) - (reroute.o.output + reroute).props(hide=True)).props(hide_inputs=["Translation", "Rotation"])
            multiply_matrices_1 = g.MultiplyMatrices(matrix=g.MultiplyMatrices(matrix=reroute_1, matrix_001=combine_transform_1), matrix_001=reroute_1.o.output.invert())
        sample_index = g.SampleIndex.point.vector(object_info.o.geometry, g.NamedAttribute.vector(name).o.attribute, g.Index())
        multiply_matrices_2 = g.MultiplyMatrices(matrix=multiply_matrices_1, matrix_001=g.Reroute(input=object_info.o.transform).props(width=9.5))
        vector_math = (sample_index.o.value.transform(multiply_matrices) - object_info_1.o.location).reflect(menu_switch.o.output.rotate(object_info_1.o.rotation))
        transform_point = (vector_math + object_info_1.o.location).props(hide=True).transform(g.ObjectInfo(g.SelfObject()).o.transform)
        (
            g.Reroute(input=object_info.o.geometry).props(width=9.5)
            >> g.StoreNamedAttribute.point.vector(name=name, value=transform_point)
            >> geometry
        )

        multiply_matrices_2 >> transform

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Transform.001": ("FunctionNodeCombineTransform", (398.6, -182.3), "Frame.031", (("Scale", "Vector Math.001", "Vector"), )),
            "Combine Transform.006": ("FunctionNodeCombineTransform", (397.57, -49.11), "Frame.031", (("Rotation", "Object Info.006", "Rotation"), ("Translation", "Object Info.006", "Location"), )),
            "Frame.031": ("NodeFrame", (242.8, -438.32), None, ()),
            "Group Input": ("NodeGroupInput", (-1067.01, -28.1), None, ()),
            "Group Output": ("NodeGroupOutput", (1668.3, -74.61), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Transform", "Multiply Matrices.018", "Matrix"), )),
            "Index": ("GeometryNodeInputIndex", (-650.95, -314.12), None, ()),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-397.03, 11.91), None, (("Matrix", "Object Info.005", "Transform"), )),
            "Invert Matrix.007": ("FunctionNodeInvertMatrix", (593.84, -50.14), "Frame.031", (("Matrix", "Reroute.004", "Output"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (-192.51, -248.41), None, (("Menu", "Group Input", "Axis"), )),
            "Multiply Matrices": ("FunctionNodeMatrixMultiply", (-225.12, 47.27), None, (("Matrix", "Object Info", "Transform"), ("Matrix#1", "Invert Matrix", "Matrix"), )),
            "Multiply Matrices.010": ("FunctionNodeMatrixMultiply", (584.62, -159.63), "Frame.031", (("Matrix", "Reroute.004", "Output"), ("Matrix#1", "Combine Transform.001", "Transform"), )),
            "Multiply Matrices.017": ("FunctionNodeMatrixMultiply", (790.99, -36.02), "Frame.031", (("Matrix", "Multiply Matrices.010", "Matrix"), ("Matrix#1", "Invert Matrix.007", "Matrix"), )),
            "Multiply Matrices.018": ("FunctionNodeMatrixMultiply", (1363.21, -340.41), None, (("Matrix", "Multiply Matrices.017", "Matrix"), ("Matrix#1", "Reroute.003", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-710.75, -177.96), None, (("Name", "Group Input", "Name"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-757.87, 449.2), None, (("Object", "Group Input", "Object"), )),
            "Object Info.005": ("GeometryNodeObjectInfo", (-763.76, 217.51), None, (("Object", "Group Input", "Object"), )),
            "Object Info.006": ("GeometryNodeObjectInfo", (172.88, 110.09), None, (("Object", "Group Input", "Mirror Object"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (966.42, -180.2), None, (("Object", "Self Object", "Self Object"), )),
            "Reroute": ("NodeReroute", (1056.87, 334.68), None, (("Input", "Object Info", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (35.21, -246.57), "Frame.031", (("Input", "Menu Switch.002", "Output"), )),
            "Reroute.003": ("NodeReroute", (313.68, -406.32), None, (("Input", "Object Info", "Transform"), )),
            "Reroute.004": ("NodeReroute", (561.17, -110.9), "Frame.031", (("Input", "Combine Transform.006", "Transform"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (462.11, 70.21), None, (("Rotation", "Object Info.006", "Rotation"), ("Vector", "Menu Switch.002", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-393.24, 221.32), None, (("Geometry", "Object Info", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Self Object": ("GeometryNodeSelfObject", (791.18, -281.07), None, ()),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1375.46, -19.98), None, (("Geometry", "Reroute", "Output"), ("Name", "Group Input", "Name"), ("Value", "Transform Point.003", "Vector"), )),
            "Transform Point.002": ("FunctionNodeTransformPoint", (-65.17, 87.42), None, (("Transform", "Multiply Matrices", "Matrix"), ("Vector", "Sample Index.004", "Value"), )),
            "Transform Point.003": ("FunctionNodeTransformPoint", (1202.96, -158.16), None, (("Transform", "Object Info.007", "Transform"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (659.11, 240.95), None, (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Rotate Vector", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (225.23, -177.07), "Frame.031", (("Vector#1", "Vector Math.004", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (55.57, -238.49), "Frame.031", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Reroute.002", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (840.93, 114.64), None, (("Vector", "Vector Math", "Vector"), ("Vector#1", "Object Info.006", "Location"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (442.7, 237.28), None, (("Vector", "Transform Point.002", "Vector"), ("Vector#1", "Object Info.006", "Location"), )),
        }