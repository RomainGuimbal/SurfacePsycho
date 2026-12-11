from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDPROTOCurveNormal import OLDPROTOCurveNormal


class PROTO3(CustomGeometryGroup):
    _name = "PROTO 3"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_003", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        y = tree.inputs.float("Y", 0.5, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")
        value = tree.outputs.boolean("Value")

        _combine_xyz = g.CombineXYZ(y=y)
        old_proto_curve_normal = OLDPROTOCurveNormal(Geometry=geometry).props(width=220.2)
        capture = g.CaptureAttribute.point(geometry=old_proto_curve_normal)
        normal = capture.items.vector(old_proto_curve_normal.o.normal, "Normal")
        index = g.Index()
        named_attribute = g.NamedAttribute.float("Endpoints")
        sample_index = g.SampleIndex.point.boolean(geometry, named_attribute.o.attribute, index.o.index - 1).props(hide=True)
        sample_index_1 = g.SampleIndex.point.boolean(geometry, named_attribute.o.attribute, index.o.index - 2).props(hide=True)
        sample_index_2 = (
            capture.o.geometry
            >> g.MergeByDistance()
            >> g.SampleIndex.point.vector(value=normal.output, index=g.Index())
        )
        set_position = g.SetPosition(geometry=geometry, selection=sample_index.o.value | sample_index_1, offset=sample_index_2.o.value * y)
        _vector_math = g.Position().o.position * (1.0, 0.0, 1.0)

        set_position >> geometry_1
        sample_index >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (522.7, -242.12), None, (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (189.14, 316.3), None, (("Geometry", "Group", "Geometry"), ("Normal", "Group", "Normal"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (866.74, -124.79), None, (("Y", "Group Input", "Y"), )),
            "Group": ("GeometryNodeGroup", (-75.86, 300.91), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1576.88, 31.16), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-240.45, -376.67), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (293.46, 44.59), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-34.19, -295.02), None, (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-46.41, -432.2), None, (("Value", "Index", "Index"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (433.3, 317.56), None, (("Geometry", "Capture Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-279.48, -225.62), None, ()),
            "Position": ("GeometryNodeInputPosition", (579.14, 378.32), None, ()),
            "Sample Index": ("GeometryNodeSampleIndex", (276.88, -207.17), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (278.03, -268.08), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Integer Math.001", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (620.23, 256.87), None, (("Geometry", "Merge by Distance", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Capture Attribute", "Normal"), )),
            "Set Position": ("GeometryNodeSetPosition", (1204.36, 107.47), None, (("Geometry", "Group Input", "Geometry"), ("Offset", "Vector Math", "Vector"), ("Selection", "Boolean Math", "Boolean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (968.93, 278.68), None, (("Scale", "Group Input", "Y"), ("Vector", "Sample Index.002", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (767.76, 430.92), None, (("Vector", "Position", "Position"), )),
        }