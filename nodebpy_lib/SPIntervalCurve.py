from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.math_utils.SPMirrorAttributeRelative import SPMirrorAttributeRelative


class SPIntervalCurve(CustomGeometryGroup):
    _name = "SP - Interval Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_interval_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_curve_1 = tree.inputs.object("Target Curve 1", optional_label=True)
        target_curve_2 = tree.inputs.object("Target Curve 2", optional_label=True)
        target_segment_1 = tree.inputs.integer("Target Segment 1", 0)
        target_segment_2 = tree.inputs.integer("Target Segment 2", 0)
        factor = tree.inputs.float("Factor", 0.5, min_value=0.0, max_value=1.0, subtype="FACTOR")
        switch = tree.inputs.boolean("Switch", False)
        with tree.inputs.panel("Advanced"):
            n_2nd_target_from_mirror = tree.inputs.boolean("2nd Target From Mirror", False, structure_type="SINGLE", force_non_field=True)
            axis = tree.inputs.menu("Axis", "X", optional_label=True)
            mirror_object = tree.inputs.object("Mirror Object")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Mirror 1st target"):
            reroute = g.Reroute(input=target_curve_1).props(width=19.0)
            object_info = g.ObjectInfo(reroute)
            object_info_1 = g.ObjectInfo(object=reroute, transform_space="RELATIVE")
            sample_index = g.SampleIndex.point.vector(object_info.o.geometry, g.NamedAttribute.vector("CP_curve").props(width=217.19).o.attribute, g.Index())
            object_info_2 = g.ObjectInfo(g.SelfObject())
            rotate_vector = (sample_index.o.value.transform(object_info.o.transform.invert()) * object_info_1.o.scale).rotate(object_info_1.o.rotation)
            sp_mirror_attribute_relative = SPMirrorAttributeRelative(Attribute=rotate_vector + object_info_1.o.location, Axis=g.Reroute(input=axis).props(width=19.0), **{"Mirror Object": g.Reroute(input=mirror_object).props(width=19.0)}).props(width=328.64)
            rotate_vector_1 = (sp_mirror_attribute_relative.o.result * object_info_2.o.scale).rotate(object_info_2.o.rotation)
            store_named_attribute = g.StoreNamedAttribute.point.vector(object_info.o.geometry, name="CP_curve", value=rotate_vector_1 + object_info_2.o.location).props(width=232.42)
        index = g.Index()
        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(target_curve_1).o.geometry}).props(width=309.88)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=target_segment_1).props(width=296.97)
        domain_size = g.DomainSize(sp_isolate_segment_from_flat_list.o.segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_1 = g.Reroute(input=n_2nd_target_from_mirror).props(width=19.0)
        with g.Frame("skip cond"):
            compare = g.Compare(a=g.ObjectInfo(g.Reroute(input=target_curve_1).props(width=19.0)).o.scale, b=(0.0, 0.0, 0.0), epsilon=0.001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            compare_1 = g.Compare(a=g.ObjectInfo(g.Reroute(input=target_curve_2).props(width=19.0)).o.scale, b=(0.0, 0.0, 0.0), epsilon=0.001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
            boolean_math = (~((~compare_1.o.result).props(hide=True) | reroute_1).props(hide=True)).props(hide=True)
            boolean_math_1 = (compare.o.result | boolean_math).props(hide=True)
        switch_1 = n_2nd_target_from_mirror.switch.geometry(g.ObjectInfo(target_curve_2).o.geometry, store_named_attribute)
        sp_isolate_segment_from_flat_list_1 = SPIsolateSegmentFromFlatList(Wires=SPRebuildContourControlGeom(**{"Target meshed Curve": switch_1}).props(width=309.88), Segment=target_segment_2).props(width=296.97)
        domain_size_1 = g.DomainSize(sp_isolate_segment_from_flat_list_1.o.segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = domain_size.o.point_count - domain_size_1.o.point_count
        integer_math_1 = domain_size.o.point_count.max(domain_size_1.o.point_count)
        reroute_2 = g.Reroute(input=integer_math_1).props(width=19.0)
        map_range = (index.o.index + 1.0).props(hide=True).map_range(from_max=reroute_2, to_min=reroute_2, to_max=0.0, clamp=False)
        sample_index_1 = (
            SPRaiseDegreeBezierSegment(Geometry=sp_isolate_segment_from_flat_list_1.o.segment, Iterations=integer_math.max(0)).props(width=303.28)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        sample_index_2 = (
            SPRaiseDegreeBezierSegment(Geometry=sp_isolate_segment_from_flat_list.o.segment, Iterations=(0 - integer_math.min(0)).props(hide=True)).props(width=303.28)
            >> g.SampleIndex.point.vector(value=g.Position(), index=switch.switch.integer(index, map_range))
        )
        set_position = g.SetPosition(geometry=g.MeshLine(integer_math_1).props(hide=True), position=factor.mix.vector(sample_index_2, sample_index_1))
        boolean_math_1.switch.geometry(set_position, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (485.78, -526.23), "Frame.001", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Reroute.003", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (439.38, -346.95), "Frame.001", (("Boolean", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (563.95, -452.94), "Frame.001", (("Boolean", "Boolean Math", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (552.73, -200.15), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (283.39, -35.87), "Frame.001", (("A", "Object Info.001", "Scale"), )),
            "Compare.003": ("FunctionNodeCompare", (271.49, -308.91), "Frame.001", (("A", "Object Info.002", "Scale"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1001.05, -154.18), "Frame", (("Geometry", "Group.017", "Segment"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (1015.92, -392.02), "Frame", (("Geometry", "Group.018", "Segment"), )),
            "Frame": ("NodeFrame", (-1040.82, 1175.82), None, ()),
            "Frame.001": ("NodeFrame", (2065.36, 963.04), None, ()),
            "Frame.003": ("NodeFrame", (-1482.35, -350.96), None, ()),
            "Group Input": ("NodeGroupInput", (-1256.68, -9.16), None, ()),
            "Group Output": ("NodeGroupOutput", (3105.69, 156.56), None, (("Geometry", "Switch.002", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1550.18, -253.13), "Frame.003", (("Attribute", "Vector Math.004", "Vector"), ("Axis", "Reroute.005", "Output"), ("Mirror Object", "Reroute.006", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1825.39, -103.35), "Frame", (("Geometry", "Group.017", "Segment"), ("Iterations", "Integer Math.003", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (1810.94, -327.91), "Frame", (("Geometry", "Group.018", "Segment"), ("Iterations", "Integer Math.001", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (244.91, -44.84), "Frame", (("Target meshed Curve", "Object Info.003", "Geometry"), )),
            "Group.015": ("GeometryNodeGroup", (222.68, -337.89), "Frame", (("Target meshed Curve", "Switch.001", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (609.54, -29.96), "Frame", (("Segment", "Group Input", "Target Segment 1"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Group.018": ("GeometryNodeGroup", (613.55, -352.87), "Frame", (("Segment", "Group Input", "Target Segment 2"), ("Wires", "Group.015", "Prepared Wires"), )),
            "Index": ("GeometryNodeInputIndex", (306.63, -582.29), "Frame.003", ()),
            "Index.001": ("GeometryNodeInputIndex", (1011.57, -95.6), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (441.25, 87.83), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1228.05, -234.03), "Frame", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1414.17, -413.7), "Frame", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1451.86, -223.47), "Frame", (("Value", "Integer Math", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1619.03, -239.72), "Frame", (("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1346.61, -618.95), "Frame", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (522.77, -411.54), "Frame.003", (("Matrix", "Object Info.004", "Transform"), )),
            "Map Range": ("ShaderNodeMapRange", (797.84, 53.8), None, (("From Max", "Reroute.002", "Output"), ("To Min", "Reroute.002", "Output"), ("Value", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (611.89, -40.61), None, (("Value", "Index.002", "Index"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1522.53, -640.34), "Frame", (("Count", "Integer Math.004", "Value"), )),
            "Mix": ("ShaderNodeMix", (1500.29, 195.97), None, (("A#1", "Sample Index.001", "Value"), ("B#1", "Sample Index", "Value"), ("Factor", "Group Input", "Factor"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (234.46, -208.76), "Frame.003", ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.39, -322.95), "Frame", (("Object", "Group Input", "Target Curve 2"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (101.53, -67.6), "Frame.001", (("Object", "Reroute", "Output"), )),
            "Object Info.002": ("GeometryNodeObjectInfo", (89.63, -340.63), "Frame.001", (("Object", "Reroute.001", "Output"), )),
            "Object Info.003": ("GeometryNodeObjectInfo", (35.5, -79.48), "Frame", (("Object", "Group Input", "Target Curve 1"), )),
            "Object Info.004": ("GeometryNodeObjectInfo", (304.39, -356.4), "Frame.003", (("Object", "Reroute.007", "Output"), )),
            "Object Info.006": ("GeometryNodeObjectInfo", (633.99, -548.11), "Frame.003", (("Object", "Reroute.007", "Output"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (1713.27, -422.4), "Frame.003", (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (1011.95, -32.27), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (994.57, 245.57), None, ()),
            "Reroute": ("NodeReroute", (35.66, -303.77), "Frame.001", (("Input", "Group Input", "Target Curve 1"), )),
            "Reroute.001": ("NodeReroute", (35.21, -325.82), "Frame.001", (("Input", "Group Input", "Target Curve 2"), )),
            "Reroute.002": ("NodeReroute", (706.29, -140.31), None, (("Input", "Integer Math.004", "Value"), )),
            "Reroute.003": ("NodeReroute", (2257.71, 324.15), None, (("Input", "Group Input.001", "2nd Target From Mirror"), )),
            "Reroute.005": ("NodeReroute", (1384.67, -243.72), "Frame.003", (("Input", "Group Input.001", "Axis"), )),
            "Reroute.006": ("NodeReroute", (1379.17, -266.66), "Frame.003", (("Input", "Group Input.001", "Mirror Object"), )),
            "Reroute.007": ("NodeReroute", (250.25, -656.49), "Frame.003", (("Input", "Group Input.001", "Target Curve 1"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (1163.6, -343.63), "Frame.003", (("Rotation", "Object Info.006", "Rotation"), ("Vector", "Vector Math", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (2122.8, -227.46), "Frame.003", (("Rotation", "Object Info.007", "Rotation"), ("Vector", "Vector Math.001", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1240.4, 98.37), None, (("Geometry", "Group.008", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1232.89, 351.25), None, (("Geometry", "Group.006", "Geometry"), ("Index", "Switch", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (501.79, -190.22), "Frame.003", (("Geometry", "Object Info.004", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Self Object": ("GeometryNodeSelfObject", (1538.03, -523.27), "Frame.003", ()),
            "Set Position.002": ("GeometryNodeSetPosition", (1792.23, 304.98), None, (("Geometry", "Mesh Line", "Mesh"), ("Position", "Mix", "Result#1"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2458.71, -93.77), "Frame.003", (("Geometry", "Object Info.004", "Geometry"), ("Value", "Vector Math.005", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (997.48, 172.23), None, (("False", "Index.002", "Index"), ("Switch", "Group Input", "Switch"), ("True", "Map Range", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (-720.25, 348.91), None, (("False", "Object Info", "Geometry"), ("Switch", "Group Input.001", "2nd Target From Mirror"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (2892.24, 224.04), None, (("False", "Set Position.002", "Geometry"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (730.65, -327.11), "Frame.003", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Sample Index.004", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (976.42, -349.16), "Frame.003", (("Vector", "Transform Point", "Vector"), ("Vector#1", "Object Info.006", "Scale"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1935.62, -232.99), "Frame.003", (("Vector", "Group.005", "Result"), ("Vector#1", "Object Info.007", "Scale"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1324.84, -346.34), "Frame.003", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Object Info.006", "Location"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (2292.5, -230.17), "Frame.003", (("Vector", "Rotate Vector.001", "Vector"), ("Vector#1", "Object Info.007", "Location"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.11, -35.86),
                "parent": "Frame.003",
                "links": [
                    ("2nd Target From Mirror", "Reroute.003", "Input"),
                    ("2nd Target From Mirror", "Switch.001", "Switch"),
                    ("Axis", "Reroute.005", "Input"),
                    ("Mirror Object", "Reroute.006", "Input"),
                    ("Target Curve 1", "Reroute.007", "Input"),
                ],
            },
        ]