from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBlendCurveIntern import SPBlendCurveIntern
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPTensionGizmoALT import SPTensionGizmoALT
from nodebpy_lib.utils.math_utils.SPMirrorAttributeRelative import SPMirrorAttributeRelative


class SPBlendCurve(CustomGeometryGroup):
    _name = "SP - Blend Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_blend_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target_curve_1 = tree.inputs.object("Target Curve 1", optional_label=True)
        target_curve_2 = tree.inputs.object("Target Curve 2", optional_label=True)
        target_segment_1 = tree.inputs.integer("Target Segment 1", 0)
        target_segment_2 = tree.inputs.integer("Target Segment 2", 0)
        switch_target_end_1 = tree.inputs.boolean("Switch Target End 1", False)
        switch_target_end_2 = tree.inputs.boolean("Switch Target End 2", False)
        tension_1 = tree.inputs.float("Tension 1", 0.5, min_value=0.0, max_value=10.0)
        tension_2 = tree.inputs.float("Tension 2", 0.5, min_value=0.0, max_value=10.0)
        continuity_1 = tree.inputs.menu("Continuity 1", "G3", expanded=True, optional_label=True)
        continuity_2 = tree.inputs.menu("Continuity 2", "G3", expanded=True, optional_label=True)
        _continuity_level = tree.inputs.integer("Continuity Level", 3, min_value=0, max_value=4)
        portion_1 = tree.inputs.float("Portion 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        portion_2 = tree.inputs.float("Portion 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        with tree.inputs.panel("Advanced"):
            n_2nd_target_from_symmetry = tree.inputs.boolean("2nd Target from Symmetry", False, structure_type="SINGLE", force_non_field=True)
            axis = tree.inputs.menu("Axis", "X", expanded=True, optional_label=True)
            mirror_object = tree.inputs.object("Mirror Object", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Mirror 1st target"):
            reroute = g.Reroute(input=target_curve_1).props(width=19.0)
            object_info = g.ObjectInfo(reroute)
            object_info_1 = g.ObjectInfo(object=reroute, transform_space="RELATIVE")
            sample_index = g.SampleIndex.point.vector(object_info.o.geometry, g.NamedAttribute.vector("CP_curve").props(width=217.19).o.attribute, g.Index())
            object_info_2 = g.ObjectInfo(g.SelfObject())
            vector_math = (sample_index.o.value.transform(object_info.o.transform.invert()) * object_info_1.o.scale).props(hide=True)
            vector_math_1 = (vector_math.rotate(object_info_1.o.rotation).props(hide=True) + object_info_1.o.location).props(hide=True)
            sp_mirror_attribute_relative = SPMirrorAttributeRelative(Attribute=vector_math_1, Axis=g.Reroute(input=axis).props(width=19.0), **{"Mirror Object": g.Reroute(input=mirror_object).props(width=19.0)}).props(width=328.64)
            rotate_vector = (sp_mirror_attribute_relative.o.result * object_info_2.o.scale).props(hide=True).rotate(object_info_2.o.rotation).props(hide=True)
            store_named_attribute = g.StoreNamedAttribute.point.vector(object_info.o.geometry, name="CP_curve", value=(rotate_vector + object_info_2.o.location).props(hide=True)).props(width=232.42)
        menu_switch = g.MenuSwitch.integer(continuity_1, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(label="Continuity Level Menu", width=160.0, hide=True)
        menu_switch_1 = g.MenuSwitch.integer(continuity_2, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(label="Continuity Level Menu", width=160.0, hide=True)
        with g.Frame("target geom"):
            object_info_3 = g.ObjectInfo(target_curve_1)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info_3.o.geometry}).props(width=295.62)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=g.Reroute(input=target_segment_1).props(width=19.0)).props(width=250.51)
        with g.Frame("target geom"):
            object_info_4 = g.ObjectInfo(target_curve_2)
            reroute_1 = g.Reroute(input=n_2nd_target_from_symmetry).props(width=19.0)
            sp_rebuild_contour_control_geom_1 = SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_1.o.output.switch.geometry(object_info_4.o.geometry, store_named_attribute)}).props(width=295.62)
            sp_isolate_segment_from_flat_list_1 = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom_1, Segment=reroute_1.o.output.switch.integer(target_segment_2, target_segment_1).props(hide=True)).props(width=250.51)
        reroute_2 = g.Reroute(input=n_2nd_target_from_symmetry).props(width=19.0)
        reroute_3 = g.Reroute(input=switch_target_end_1).props(width=19.0)
        switch = reroute_1.o.output.switch.integer(menu_switch_1.o.output, menu_switch.o.output).props(hide=True)
        sp_blend_curve_intern = SPBlendCurveIntern(**{"Continuity End 1": menu_switch.o.output, "Continuity End 2": switch}, _named_links=[("Target Segment", sp_isolate_segment_from_flat_list.o.segment), ("Switch Target End", reroute_3), ("Tension", tension_1), ("Portion", portion_1), ("Target Segment", sp_isolate_segment_from_flat_list_1.o.segment), ("Switch Target End", reroute_2.o.output.switch.boolean(switch_target_end_2, reroute_3).props(hide=True)), ("Tension", reroute_2.o.output.switch.float(tension_2, tension_1).props(hide=True)), ("Portion", reroute_2.o.output.switch.float(portion_2, portion_1).props(hide=True))]).props(width=258.78)
        with g.Frame():
            compare = g.Compare(a=object_info_3.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_1 = g.Compare(a=object_info_4.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            (
                (compare.o.result & compare_1).props(hide=True).switch.geometry(sp_blend_curve_intern, geometry)
                >> geometry_1
            )
        with g.Frame("Gizmos"):
            position = g.Position()
            reroute_4 = g.Reroute(input=sp_blend_curve_intern.o.geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute_4)
            _sp_tension_gizmo_alt = SPTensionGizmoALT(A=g.Reroute(input=tension_1).props(width=19.0), Position=g.SampleIndex.point.vector(reroute_4, position), **{"Pointing toward": g.SampleIndex.point.vector(reroute_4, position, 1)}).props(width=236.4)
            _sp_tension_gizmo_alt_1 = SPTensionGizmoALT(A=g.Reroute(input=tension_2).props(width=19.0), Position=g.SampleIndex.point.vector(reroute_4, position, domain_size.o.point_count - 1), **{"Pointing toward": g.SampleIndex.point.vector(reroute_4, position, domain_size.o.point_count - 2)}).props(width=257.47)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (189.94, -188.99), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (29.93, -172.68), "Frame", (("A", "Object Info", "Scale"), )),
            "Compare.001": ("FunctionNodeCompare", (32.17, -218.66), "Frame", (("A", "Object Info.001", "Scale"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (167.47, -528.08), "Frame.001", (("Geometry", "Reroute.011", "Output"), )),
            "Frame": ("NodeFrame", (1523.12, -3.71), None, ()),
            "Frame.001": ("NodeFrame", (1437.88, 1155.74), None, ()),
            "Frame.002": ("NodeFrame", (-725.29, 582.39), None, ()),
            "Frame.003": ("NodeFrame", (-2367.0, -905.26), None, ()),
            "Frame.004": ("NodeFrame", (-486.0, -557.96), None, ()),
            "Group Input": ("NodeGroupInput", (-1291.75, -9.16), None, ()),
            "Group Output": ("NodeGroupOutput", (2554.26, -19.84), None, (("Geometry", "Switch.004", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (722.85, -121.77), "Frame.001", (("A", "Reroute.009", "Output"), ("Pointing toward", "Sample Index.002", "Value"), ("Position", "Sample Index", "Value"), )),
            "Group.004": ("GeometryNodeGroup", (661.95, -449.96), "Frame.001", (("A", "Reroute.010", "Output"), ("Pointing toward", "Sample Index.003", "Value"), ("Position", "Sample Index.001", "Value"), )),
            "Group.005": ("GeometryNodeGroup", (1216.22, -161.21), "Frame.003", (("Attribute", "Vector Math.004", "Vector"), ("Axis", "Reroute.005", "Output"), ("Mirror Object", "Reroute.006", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (869.29, 54.54), None, (("Continuity End 1", "Menu Switch", "Output"), ("Continuity End 2", "Switch.005", "Output"), ("Portion", "Group Input", "Portion 1"), ("Portion#1", "Switch.002", "Output"), ("Switch Target End", "Reroute.008", "Output"), ("Switch Target End#1", "Switch.003", "Output"), ("Target Segment", "Group.015", "Segment"), ("Target Segment#1", "Group.018", "Segment"), ("Tension", "Group Input", "Tension 1"), ("Tension#1", "Switch.001", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (244.37, -40.01), "Frame.002", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.015": ("GeometryNodeGroup", (613.38, -92.59), "Frame.002", (("Segment", "Reroute.018", "Output"), ("Wires", "Group.014", "Prepared Wires"), )),
            "Group.016": ("GeometryNodeGroup", (494.76, -47.4), "Frame.004", (("Target meshed Curve", "Switch.006", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (866.43, -95.3), "Frame.004", (("Segment", "Switch", "Output"), ("Wires", "Group.016", "Prepared Wires"), )),
            "Index": ("GeometryNodeInputIndex", (248.43, -410.93), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (238.86, -763.54), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (248.64, -900.47), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (440.83, -244.44), "Frame.003", (("Matrix", "Object Info.004", "Transform"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (519.57, -164.65), None, (("Menu", "Group Input", "Continuity 1"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (519.57, -254.78), None, (("Menu", "Group Input", "Continuity 2"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (184.61, -55.61), "Frame.003", ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.32, -36.02), "Frame.002", (("Object", "Group Input", "Target Curve 1"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.21, -36.2), "Frame.004", (("Object", "Group Input", "Target Curve 2"), )),
            "Object Info.004": ("GeometryNodeObjectInfo", (254.54, -203.25), "Frame.003", (("Object", "Reroute.007", "Output"), )),
            "Object Info.006": ("GeometryNodeObjectInfo", (726.34, -338.16), "Frame.003", (("Object", "Reroute.007", "Output"), )),
            "Object Info.007": ("GeometryNodeObjectInfo", (1396.74, -342.1), "Frame.003", (("Object", "Self Object", "Self Object"), )),
            "Position": ("GeometryNodeInputPosition", (203.69, -241.87), "Frame.001", ()),
            "Reroute": ("NodeReroute", (444.88, -476.15), None, (("Input", "Group Input", "2nd Target from Symmetry"), )),
            "Reroute.002": ("NodeReroute", (250.9, -67.11), "Frame.004", (("Input", "Group Input", "2nd Target from Symmetry"), )),
            "Reroute.005": ("NodeReroute", (937.28, -561.63), "Frame.003", (("Input", "Group Input.001", "Axis"), )),
            "Reroute.006": ("NodeReroute", (938.61, -576.28), "Frame.003", (("Input", "Group Input.001", "Mirror Object"), )),
            "Reroute.007": ("NodeReroute", (209.27, -487.79), "Frame.003", (("Input", "Group Input.001", "Target Curve 1"), )),
            "Reroute.008": ("NodeReroute", (300.26, -75.8), None, (("Input", "Group Input", "Switch Target End 1"), )),
            "Reroute.009": ("NodeReroute", (46.5, -441.31), "Frame.001", (("Input", "Group Input", "Tension 1"), )),
            "Reroute.010": ("NodeReroute", (40.62, -470.82), "Frame.001", (("Input", "Group Input", "Tension 2"), )),
            "Reroute.011": ("NodeReroute", (35.21, -390.23), "Frame.001", (("Input", "Group.008", "Geometry"), )),
            "Reroute.018": ("NodeReroute", (114.05, -262.97), "Frame.002", (("Input", "Group Input", "Target Segment 1"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (980.47, -248.17), "Frame.003", (("Rotation", "Object Info.006", "Rotation"), ("Vector", "Vector Math", "Vector"), )),
            "Rotate Vector.001": ("FunctionNodeRotateVector", (1659.83, -229.45), "Frame.003", (("Rotation", "Object Info.007", "Rotation"), ("Vector", "Vector Math.001", "Vector"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (469.93, -35.83), "Frame.001", (("Geometry", "Reroute.011", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (441.16, -571.96), "Frame.001", (("Geometry", "Reroute.011", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (470.37, -255.41), "Frame.001", (("Geometry", "Reroute.011", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (442.09, -781.9), "Frame.001", (("Geometry", "Reroute.011", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (451.94, -37.06), "Frame.003", (("Geometry", "Object Info.004", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Self Object": ("GeometryNodeSelfObject", (1221.5, -442.97), "Frame.003", ()),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1823.42, -35.95), "Frame.003", (("Geometry", "Object Info.004", "Geometry"), ("Value", "Vector Math.005", "Vector"), )),
            "Switch": ("GeometryNodeSwitch", (314.33, -234.29), "Frame.004", (("False", "Group Input", "Target Segment 2"), ("Switch", "Reroute.002", "Output"), ("True", "Group Input", "Target Segment 1"), )),
            "Switch.001": ("GeometryNodeSwitch", (517.54, -383.87), None, (("False", "Group Input", "Tension 2"), ("Switch", "Reroute", "Output"), ("True", "Group Input", "Tension 1"), )),
            "Switch.002": ("GeometryNodeSwitch", (517.54, -428.14), None, (("False", "Group Input", "Portion 2"), ("Switch", "Reroute", "Output"), ("True", "Group Input", "Portion 1"), )),
            "Switch.003": ("GeometryNodeSwitch", (517.54, -339.6), None, (("False", "Group Input", "Switch Target End 2"), ("Switch", "Reroute", "Output"), ("True", "Reroute.008", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (361.18, -30.27), "Frame", (("False", "Group.008", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (526.54, -492.36), None, (("False", "Menu Switch.001", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Menu Switch", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (300.39, -43.77), "Frame.004", (("False", "Object Info.001", "Geometry"), ("Switch", "Reroute.002", "Output"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (655.63, -104.44), "Frame.003", (("Transform", "Invert Matrix", "Matrix"), ("Vector", "Sample Index.004", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (976.53, -284.26), "Frame.003", (("Vector", "Transform Point", "Vector"), ("Vector#1", "Object Info.006", "Scale"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1664.51, -270.24), "Frame.003", (("Vector", "Group.005", "Result"), ("Vector#1", "Object Info.007", "Scale"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (981.96, -208.57), "Frame.003", (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Object Info.006", "Location"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1658.03, -189.84), "Frame.003", (("Vector", "Rotate Vector.001", "Vector"), ("Vector#1", "Object Info.007", "Location"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.19, -451.51),
                "parent": "Frame.003",
                "links": [
                    ("Axis", "Reroute.005", "Input"),
                    ("Mirror Object", "Reroute.006", "Input"),
                    ("Target Curve 1", "Reroute.007", "Input"),
                ],
            },
        ]