from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropOrExtendCurve import SPCropOrExtendCurve
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegemntSegmentNearestPoints import SPSegemntSegmentNearestPoints
from nodebpy_lib.utils.knot_and_param.SPSegmentParamToWireParam import SPSegmentParamToWireParam
from nodebpy_lib.utils.math_utils.SPProjectPointOnPlane import SPProjectPointOnPlane


class SPTrimCurveWithCurve(CustomGeometryGroup):
    _name = "SP - Trim Curve with Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        target_segment = tree.inputs.integer("Target Segment", 0, structure_type="SINGLE", force_non_field=True)
        self_segment = tree.inputs.integer("Self Segment", 0, structure_type="SINGLE", force_non_field=True)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 25, min_value=0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", -5)
        method = tree.inputs.menu("Method", "Nearest", expanded=True, optional_label=True)
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 1.0), hide_value=True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(method, {"Nearest": 0, "Project": 1})
        with g.Frame():
            split_to_instances = g.SplitToInstances.point(geometry, group_id=g.MeshIsland().o.island_index)
            for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
            for_each.items.integer(split_to_instances.o.group_id, "Group ID")
            segment_count = for_each.main_items.integer(name="Segment Count")
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            sp_prepare_wire = SPPrepareWire(Wire=g.RealizeInstances(for_each.input.o.element)).props(width=200.0)
            sp_prepare_wire.o.segment_count >> segment_count.input
            g.GeometryToInstance(sp_prepare_wire) >> geometry_2.input
            float_to_integer = g.FloatToInteger((for_each.output >> g.AttributeStatistic.instance.float(attribute=segment_count.output)).o.sum)
            integer_math = self_segment % float_to_integer
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=geometry_2.output, Segment=integer_math).props(width=253.88)
        with g.Frame():
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(target).o.geometry}).props(width=253.88)
            sp_isolate_segment_from_flat_list_1 = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=target_segment).props(width=253.88)
        reroute = g.Reroute(input=geometry).props(width=19.0)
        switch = menu_switch.o.project.switch.vector((0.0, 0.0, 0.0), direction)
        with g.Frame():
            sp_project_point_on_plane = SPProjectPointOnPlane(**{"Point postion": g.Position()}, Normal=switch).props(width=180.0)
            set_position = g.SetPosition(geometry=sp_isolate_segment_from_flat_list_1.o.segment, position=sp_project_point_on_plane)
            index_switch = g.IndexSwitch.geometry(menu_switch.o.output, (sp_isolate_segment_from_flat_list_1.o.segment, set_position))
        with g.Frame():
            sp_project_point_on_plane_1 = SPProjectPointOnPlane(**{"Point postion": g.Position()}, Normal=switch).props(width=180.0)
            set_position_1 = g.SetPosition(geometry=sp_isolate_segment_from_flat_list.o.segment, position=sp_project_point_on_plane_1)
            index_switch_1 = g.IndexSwitch.geometry(menu_switch.o.output, (sp_isolate_segment_from_flat_list.o.segment, set_position_1))
        sp_segemnt_segment_nearest_points = SPSegemntSegmentNearestPoints(Iterations=iterations, **{"Tolerance Exponent": tolerance_exponent}, _named_links=[("Geometry", index_switch), ("Segment Info", sp_isolate_segment_from_flat_list_1.o.segment_info), ("Geometry", index_switch_1), ("Segment Info", sp_isolate_segment_from_flat_list.o.segment_info)]).props(width=240.0)
        sample_index = g.SampleIndex.point.float(reroute, sp_segemnt_segment_nearest_points.o.factor_guess_2).props(hide=True)
        sp_segment_param_to_wire_param = SPSegmentParamToWireParam(**{"Segment Parameter": sample_index, "Segment Count": float_to_integer}, Segment=integer_math).props(width=240.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=keep_other_side).props(width=19.0)
            switch_1 = reroute_1.o.output.switch.float((1.0 - sp_segment_param_to_wire_param).props(hide=True), 1.0)
            sp_crop_or_extend_curve = SPCropOrExtendCurve(Geometry=reroute, **{"End 1": switch_1, "End 2": reroute_1.o.output.switch.float(1.0, sp_segment_param_to_wire_param)}).props(width=273.94)
        (
            sp_crop_or_extend_curve
            >> g.SetPosition(selection=g.Compare.integer.equal(g.Index(), 0))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1521.96, -306.45), "Frame.001", (("Attribute", "For Each Geometry Element Output", "Segment Count"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (2954.43, -173.6), None, (("A", "Index", "Index"), )),
            "Float to Integer": ("FunctionNodeFloatToInt", (1701.32, -381.98), "Frame.001", (("Float", "Attribute Statistic", "Sum"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (468.01, -264.03), "Frame.001", (("Geometry", "Split to Instances", "Instances"), ("Group ID", "Split to Instances", "Group ID"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1291.73, -293.73), "Frame.001", (("Geometry", "Geometry to Instance", "Instances"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), )),
            "Frame": ("NodeFrame", (1978.94, 34.94), None, ()),
            "Frame.001": ("NodeFrame", (-2468.65, -786.18), None, ()),
            "Frame.002": ("NodeFrame", (-983.65, -283.24), None, ()),
            "Frame.003": ("NodeFrame", (-15.88, 235.06), None, ()),
            "Frame.004": ("NodeFrame", (7.94, -224.47), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1097.28, -401.62), "Frame.001", (("Geometry", "SP - Prepare Wire", "Wire"), )),
            "Group Input": ("NodeGroupInput", (-2024.8, 15.8), None, ()),
            "Group Output": ("NodeGroupOutput", (3359.87, -105.67), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (206.08, -71.44), "Frame.002", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (536.63, -104.07), "Frame.002", (("Segment", "Group Input", "Target Segment"), ("Wires", "Group.001", "Prepared Wires"), )),
            "Group.004": ("GeometryNodeGroup", (2071.96, -30.31), "Frame.001", (("Segment", "Integer Math", "Value"), ("Wires", "For Each Geometry Element Output", "Geometry#1"), )),
            "Group.007": ("GeometryNodeGroup", (1177.84, -255.75), None, (("Geometry", "Index Switch", "Output"), ("Geometry#1", "Index Switch.001", "Output"), ("Iterations", "Group Input", "Iterations"), ("Segment Info", "Group.002", "Segment Info"), ("Segment Info#1", "Group.004", "Segment Info"), ("Tolerance Exponent", "Group Input", "Tolerance Exponent"), )),
            "Group.008": ("GeometryNodeGroup", (1644.72, -567.72), None, (("Segment", "Integer Math", "Value"), ("Segment Count", "Float to Integer", "Integer"), ("Segment Parameter", "Sample Index.002", "Value"), )),
            "Group.022": ("GeometryNodeGroup", (381.76, -30.14), "Frame", (("End 1", "Switch.001", "Output"), ("End 2", "Switch", "Output"), ("Geometry", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (2725.9, -252.64), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (900.32, -30.05), "Frame.003", (("0", "Group.002", "Segment"), ("1", "Set Position.001", "Geometry"), ("Index", "Menu Switch", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (950.9, -30.24), "Frame.004", (("0", "Group.004", "Segment"), ("1", "Set Position.002", "Geometry"), ("Index", "Menu Switch", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (1871.62, -245.69), "Frame.001", (("Value", "Group Input", "Self Segment"), ("Value#1", "Float to Integer", "Integer"), )),
            "Math": ("ShaderNodeMath", (30.34, -246.23), "Frame", (("Value#1", "Group.008", "Wire Parameter"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-1283.48, 214.34), None, (("Menu", "Group Input", "Method"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (30.09, -410.08), "Frame.001", ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.38, -30.03), "Frame.002", (("Object", "Group Input", "Target"), )),
            "Position": ("GeometryNodeInputPosition", (30.04, -229.89), "Frame.003", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.17, -378.97), "Frame.004", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (653.24, -334.47), "Frame.001", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (1258.3, -10.43), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (126.09, -211.21), "Frame", (("Input", "Group Input", "Keep Other Side"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (844.06, -301.03), "Frame.001", (("Wire", "Realize Instances", "Geometry"), )),
            "SP - Project Point on Plane": ("GeometryNodeGroup", (267.53, -221.18), "Frame.003", (("Normal", "Switch.002", "Output"), ("Point postion", "Position", "Position"), )),
            "SP - Project Point on Plane.001": ("GeometryNodeGroup", (267.66, -370.27), "Frame.004", (("Normal", "Switch.002", "Output"), ("Point postion", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1459.82, -292.54), None, (("Geometry", "Reroute", "Output"), ("Value", "Group.007", "Factor Guess 2"), )),
            "Set Position": ("GeometryNodeSetPosition", (3154.59, -77.2), None, (("Geometry", "Group.022", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (534.26, -198.91), "Frame.003", (("Geometry", "Group.002", "Segment"), ("Position", "SP - Project Point on Plane", "Projected Position"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (534.4, -348.0), "Frame.004", (("Geometry", "Group.004", "Segment"), ("Position", "SP - Project Point on Plane.001", "Projected Position"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (251.28, -263.37), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Switch": ("GeometryNodeSwitch", (218.96, -332.78), "Frame", (("Switch", "Reroute.001", "Output"), ("True", "Group.008", "Wire Parameter"), )),
            "Switch.001": ("GeometryNodeSwitch", (215.94, -169.74), "Frame", (("False", "Math", "Value"), ("Switch", "Reroute.001", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (-894.05, 128.98), None, (("Switch", "Menu Switch", "Project"), ("True", "Group Input", "Direction"), )),
        }