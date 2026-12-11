from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTORebuildUnifiedCurveControlGeomWITHOUTENPOINTS(CustomGeometryGroup):
    _name = "PROTO Rebuild Unified Curve Control Geom WITHOUT ENPOINTS"
    _tree_properties = {"default_group_node_width": 340, "node_tool_idname": "geometry.sp_rebuild_unified_curve_control_geom_without_enpoints", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_meshed_aop = tree.inputs.geometry("Target meshed AOP")
        switch_index = tree.inputs.boolean("Switch Index", False)
        segment = tree.inputs.integer("Segment", 0)
        geometry = tree.outputs.geometry("Geometry")
        cp_count_of_segment = tree.outputs.integer("CP Count of segment")
        segment_count = tree.outputs.integer("Segment Count")
        first_point_of_segment = tree.outputs.integer("First point of segment")

        index = g.Index()
        named_attribute = g.NamedAttribute.vector("CP_any_order_curve").props(width=255.69)
        with g.Frame("CP count"):
            named_attribute_1 = g.NamedAttribute.integer("CP_count")
            accumulate_field = g.AccumulateField.point.integer(g.Math.subtract(named_attribute_1.o.attribute, named_attribute_1.o.attribute > 0))
            sample_index = g.SampleIndex.point.integer(target_meshed_aop, accumulate_field.o.total + 1.0)
        with g.Frame("Segment Count"):
            accumulate_field_1 = g.AccumulateField.point.integer(named_attribute_1.o.attribute / named_attribute_1.o.attribute)
        named_attribute_2 = g.NamedAttribute.vector("CP_curve").props(width=255.69)
        named_attribute_3 = g.NamedAttribute.vector("CP_planar").props(width=255.69)
        sample_index_1 = g.SampleIndex.point.integer(target_meshed_aop, accumulate_field_1.o.total)
        math_1 = g.Math.floored_modulo(segment, sample_index_1)
        (
            g.Reroute(input=target_meshed_aop).props(width=18.0)
            >> g.SampleIndex.point.integer(value=g.NamedAttribute.integer("CP_count").o.attribute, index=math_1)
            >> cp_count_of_segment
        )
        math_2 = (sample_index.o.value - 1.0).props(label="order")
        sample_index_2 = g.SampleIndex.point.integer(target_meshed_aop, accumulate_field.o.leading, math_1.o.value - 1.0)
        math_3 = g.Math.subtract(sample_index, g.SampleIndex.point.boolean(target_meshed_aop, named_attribute_3.o.exists))
        switch = named_attribute_2.o.exists.switch.vector(named_attribute.o.attribute, named_attribute_2.o.attribute)
        switch_1 = (switch_index & named_attribute.o.exists).switch.integer(index, g.MapRange.float(index, from_max=math_2, to_min=math_2, to_max=0.0).o.result)
        transform_point = named_attribute_3.o.exists.switch.vector(switch, named_attribute_3.o.attribute).transform(g.ObjectInfo(g.SelfObject().props(width=129.53)).o.transform.invert())
        (
            g.MeshLine(sample_index).props(hide_inputs=["Start Location", "Offset"])
            >> g.SetPosition(position=g.SampleIndex.point.vector(target_meshed_aop, transform_point, switch_1 % math_3))
            >> geometry
        )

        sample_index_1 >> segment_count
        sample_index_2 >> first_point_of_segment

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (531.4, -39.89), "Frame", (("Value", "Math", "Value"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (202.99, -39.82), "Frame.001", (("Value", "Math.003", "Value"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (-322.63, 174.28), None, (("Boolean", "Group Input", "Switch Index"), ("Boolean#1", "Named Attribute", "Exists"), )),
            "Compare": ("FunctionNodeCompare", (197.17, -60.99), "Frame", (("A", "Named Attribute.001", "Attribute"), )),
            "Frame": ("NodeFrame", (-1412.65, 623.33), None, ()),
            "Frame.001": ("NodeFrame", (-1241.3, 320.81), None, ()),
            "Group Input": ("NodeGroupInput", (-1179.02, 9.77), None, ()),
            "Group Output": ("NodeGroupOutput", (1244.98, -0.37), None, (("CP Count of segment", "Sample Index.002", "Value"), ("First point of segment", "Sample Index.004", "Value"), ("Geometry", "Set Position", "Geometry"), ("Segment Count", "Sample Index", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (-60.24, 272.3), None, ()),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (324.63, -863.89), None, (("Matrix", "Object Info.002", "Transform"), )),
            "Map Range": ("ShaderNodeMapRange", (168.44, 276.65), None, (("From Max", "Math.002", "Value"), ("To Min", "Math.002", "Value"), ("Value", "Index.001", "Index"), )),
            "Math": ("ShaderNodeMath", (364.28, -60.99), "Frame", (("Value", "Named Attribute.001", "Attribute"), ("Value#1", "Compare", "Result"), )),
            "Math.001": ("ShaderNodeMath", (698.52, -60.99), "Frame", (("Value", "Accumulate Field", "Total"), )),
            "Math.002": ("ShaderNodeMath", (-63.77, 161.5), None, (("Value", "Sample Index.003", "Value"), )),
            "Math.003": ("ShaderNodeMath", (29.96, -92.67), "Frame.001", (("Value", "Named Attribute.001", "Attribute"), ("Value#1", "Named Attribute.001", "Attribute"), )),
            "Math.004": ("ShaderNodeMath", (-404.11, -190.02), None, (("Value", "Group Input", "Segment"), ("Value#1", "Sample Index", "Value"), )),
            "Math.005": ("ShaderNodeMath", (248.48, 692.91), None, (("Value", "Math.004", "Value"), )),
            "Math.006": ("ShaderNodeMath", (541.59, -83.01), None, (("Value", "Switch.001", "Output"), ("Value#1", "Math.007", "Value"), )),
            "Math.007": ("ShaderNodeMath", (355.07, -87.17), None, (("Value", "Sample Index.003", "Value"), ("Value#1", "Sample Index.005", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (810.14, 251.27), None, (("Count", "Sample Index.003", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-369.48, -643.92), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.05, -74.33), "Frame", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (733.44, -410.58), None, ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (-359.65, -783.17), None, ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (-361.21, -937.27), None, ()),
            "Object Info.002": ("GeometryNodeObjectInfo", (144.97, -899.7), None, (("Object", "Self Object.001", "Self Object"), )),
            "Reroute.001": ("NodeReroute", (393.02, -289.84), None, (("Input", "Group Input", "Target meshed AOP"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-651.04, 298.27), None, (("Geometry", "Group Input", "Target meshed AOP"), ("Value", "Accumulate Field.001", "Total"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (804.45, 115.26), None, (("Geometry", "Group Input", "Target meshed AOP"), ("Index", "Math.006", "Value"), ("Value", "Transform Point", "Vector"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (935.57, -256.46), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Math.004", "Value"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (873.62, -43.63), "Frame", (("Geometry", "Group Input", "Target meshed AOP"), ("Value", "Math.001", "Value"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (468.42, 722.17), None, (("Geometry", "Group Input", "Target meshed AOP"), ("Index", "Math.005", "Value"), ("Value", "Accumulate Field", "Leading"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-44.37, -462.81), None, (("Geometry", "Group Input", "Target meshed AOP"), ("Value", "Named Attribute.004", "Exists"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (-12.34, -1070.43), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (985.25, 280.93), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Sample Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (-41.18, -683.5), None, (("False", "Named Attribute", "Attribute"), ("Switch", "Named Attribute.003", "Exists"), ("True", "Named Attribute.003", "Attribute"), )),
            "Switch.001": ("GeometryNodeSwitch", (341.85, 404.97), None, (("False", "Index.001", "Index"), ("Switch", "Boolean Math", "Boolean"), ("True", "Map Range", "Result"), )),
            "Switch.002": ("GeometryNodeSwitch", (-46.96, -841.21), None, (("False", "Switch", "Output"), ("Switch", "Named Attribute.004", "Exists"), ("True", "Named Attribute.004", "Attribute"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (487.25, -789.12), None, (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Switch.002", "Output"), )),
        }