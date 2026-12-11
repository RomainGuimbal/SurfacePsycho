from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPRealizeNURBSSegmentInfo import SPRealizeNURBSSegmentInfo
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.SPWireParamToSegmentParam import SPWireParamToSegmentParam
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPIsolateSegments import SPIsolateSegments
from nodebpy_lib.utils.SPMergeToWireAndPreserveAttribute import SPMergeToWireAndPreserveAttribute


class SPCropWireIntern(CustomGeometryGroup):
    _name = "SP - Crop Wire [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire = tree.inputs.geometry("Wire")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        is_closed = tree.inputs.boolean("Is Closed", False)
        end_1 = tree.inputs.float("End 1", 0.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0)
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=segment_index).props(label="segment index", width=19.0)
        reroute_1 = g.Reroute(input=auto_knot_method).props(width=19.0)
        reroute_2 = g.Reroute(input=end_2).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=end_1).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output).props(width=19.0)
        boolean_math = (g.Compare.float.equal(reroute_5, 0.0, 0.0).props(hide=True).o.result & g.Compare.float.equal(reroute_3, 1.0, 0.0).props(hide=True)).props(hide=True)
        reroute_6 = g.Reroute(input=wire).props(width=19.0)
        with g.Frame("Fails in case 2 endpoints have same position but don't connect"):
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            closure_zone.inputs.integer("Segment Count")
            geometry = closure_zone.outputs.geometry("Geometry")
            sp_realize_nurbs_segment_info = SPRealizeNURBSSegmentInfo(Segment=segment.output, **{"Segment Info": segment_info.output}).props(width=250.07)
            remove_named_attribute = g.RemoveNamedAttribute(geometry=segment.output, name="Degree").props(warning_propagation="NONE")
            separate_bundle = g.SeparateBundle(segment_info.output)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle.items.float("Knot", structure_type="FIELD")
            separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            switch = g.Compare.integer.equal(segment_type.output, 1).o.result.switch.geometry(remove_named_attribute, sp_realize_nurbs_segment_info)
            g.GeometryToInstance(switch) >> geometry.input
            sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": reroute_6}, Closure=closure_zone.closure, **{"Auto Knot Method": auto_knot_method}).props(width=160.0)
            sp_merge_to_wire_and_preserve_attribute = SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": sp_segment_iterator}, Distance=0.00001).props(width=324.02)
        reroute_7 = g.Reroute(input=is_closed).props(width=19.0)
        reroute_8 = g.Reroute(input=end_1).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=g.Reroute(input=segment_count).props(width=19.0).o.output).props(width=19.0)
        reroute_11 = g.Reroute(input=segment_count).props(width=19.0)
        with g.Frame("Param"):
            with g.Frame("range"):
                reroute_12 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                reroute_13 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
                math_1 = reroute_13.o.output.min(reroute_12)
                math_2 = reroute_13.o.output.max(reroute_12)
            reroute_14 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            sp_wire_param_to_segment_param = SPWireParamToSegmentParam(**{"Wire Parameter": math_1, "Segment Count": reroute_14}).props(width=327.4)
            sp_wire_param_to_segment_param_1 = SPWireParamToSegmentParam(**{"Wire Parameter": math_2, "Segment Count": reroute_14}).props(width=327.4)
            reroute_15 = g.Reroute(input=sp_wire_param_to_segment_param_1.o.segment_parameter).props(width=19.0)
            reroute_16 = g.Reroute(input=sp_wire_param_to_segment_param_1.o.segment).props(width=19.0)
            reroute_17 = g.Reroute(input=sp_wire_param_to_segment_param.o.segment_parameter).props(width=19.0)
            reroute_18 = g.Reroute(input=sp_wire_param_to_segment_param.o.segment).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_11.o.output).props(label="segment count", width=19.0)
        reroute_20 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=g.Reroute(input=reroute_22.o.output).props(width=19.0).o.output).props(width=19.0)
        compare = g.Compare.float.equal(reroute_23, 1.0, 0.0).props(label="=1", hide=True)
        reroute_24 = g.Reroute(input=reroute_22.o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=end_2).props(width=19.0)
        with g.Frame("Single segment case"):
            reroute_26 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_26, "Fallback Resolution": 0}).props(width=208.95)
            math_3 = (1.0 - g.Reroute(input=reroute_8.o.output).props(width=19.0)).props(width=100.0, hide=True)
            sp_crop_segment = SPCropSegment(Input=reroute_26, **{"End 1": math_3, "End 2": g.Reroute(input=reroute_25.o.output).props(width=19.0), "Auto Knot Method": g.Reroute(input=reroute_1.o.output).props(width=19.0), "Segment Info": sp_segment_info}).props(width=350.78)
        reroute_27 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=reroute_28.o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=g.Reroute(input=reroute_17.o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=g.Reroute(input=reroute_18.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Both ends are on same segment"):
            compare_1 = (reroute_31 >= reroute_29).props(hide=True)
        reroute_32 = g.Reroute(input=sp_merge_to_wire_and_preserve_attribute.o.geometry).props(width=19.0)
        with g.Frame("Unchanged segments"):
            integer_math = g.IntegerMath(value=g.Reroute(input=reroute_29.o.output).props(width=19.0), value_001=compare).props(hide=True)
            sp_isolate_segments = SPIsolateSegments(Geometry=reroute_32, **{"Segment Index": reroute}, Min=(g.Reroute(input=reroute_31.o.output).props(width=19.0).o.output + 1).props(hide=True), Max=integer_math).props(width=160.0)
            reroute_33 = g.Reroute(input=sp_isolate_segments.o.selection).props(width=19.0)
            domain_size = g.DomainSize(reroute_33).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            switch_1 = (domain_size.o.point_count > 0).props(hide=True).switch.geometry(true=g.GeometryToInstance(reroute_33)).props(hide=True)
        with g.Frame("End 1"):
            sp_isolate_segment = SPIsolateSegment(Wire=reroute_32, **{"Segment index": reroute, "Segment Count": reroute_20, "Closed Wire": reroute_7}, Segment=reroute_31).props(width=239.13)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": reroute_20}).props(width=208.95)
            sp_crop_segment_1 = SPCropSegment(Input=sp_isolate_segment.o.segment, **{"End 1": (1.0 - reroute_30).props(hide=True), "End 2": compare_1.switch.float(1.0, reroute_24).props(hide=True), "Auto Knot Method": reroute_27, "Segment Info": sp_segment_info_1}).props(width=350.78)
            geometry_to_instance = g.GeometryToInstance(sp_crop_segment_1)
        sp_isolate_segment_1 = SPIsolateSegment(Wire=g.Reroute(input=reroute_32.o.output).props(width=19.0), **{"Segment index": g.Reroute(input=reroute.o.output).props(width=19.0), "Segment Count": reroute_21, "Closed Wire": g.Reroute(input=reroute_7.o.output).props(width=19.0)}, Segment=reroute_28).props(width=239.13)
        sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": sp_isolate_segment_1.o.segment, "Segment Count": g.Reroute(input=reroute_21.o.output).props(width=19.0)}).props(width=208.95)
        sp_crop_segment_2 = SPCropSegment(Input=sp_isolate_segment_1.o.segment, **{"End 2": reroute_23, "Auto Knot Method": reroute_27, "Segment Info": sp_segment_info_2}).props(width=350.78)
        switch_2 = (compare_1 | compare).props(hide=True).switch.geometry(g.GeometryToInstance(sp_crop_segment_2))
        join_geometry = g.JoinGeometry((geometry_to_instance, switch_1, switch_2))
        sp_merge_to_wire_and_preserve_attribute_1 = SPMergeToWireAndPreserveAttribute(**{"Wire Fragments": join_geometry}, Distance=0.00001).props(width=260.0)
        switch_3 = g.Compare.integer.equal(reroute_10, 1).props(hide=True).o.result.switch.geometry(sp_merge_to_wire_and_preserve_attribute_1, sp_crop_segment)
        (
            boolean_math.switch.geometry(switch_3, g.Reroute(input=g.Reroute(input=wire).props(width=19.0).o.output).props(width=19.0))
            >> output
        )
        viewer = g.Viewer()
        viewer.items.geometry(join_geometry, "Geometry")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (2629.79, -200.87), None, (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (227.25, -139.17), None, (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Closure Input": ("NodeClosureInput", (30.31, -167.9), "Frame", ()),
            "Closure Output": ("NodeClosureOutput", (1049.36, -120.5), "Frame", (("Geometry", "Geometry to Instance", "Instances"), )),
            "Compare": ("FunctionNodeCompare", (568.08, -94.83), "Frame.001", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (37.67, -151.59), None, (("A", "Reroute.018", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (2629.79, -109.68), None, (("A", "Reroute.004", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (2629.79, -156.33), None, (("A", "Reroute.002", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (430.84, -36.02), "Frame", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Compare.009": ("FunctionNodeCompare", (30.33, -39.82), "Frame.004", (("A", "Reroute.027", "Output"), ("B", "Reroute.040", "Output"), )),
            "Compare.013": ("FunctionNodeCompare", (2286.89, -161.15), None, (("A", "Reroute.019", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (568.75, -54.7), "Frame.001", (("Geometry", "Reroute.052", "Output"), )),
            "Frame": ("NodeFrame", (-3343.24, -53.96), None, ()),
            "Frame.001": ("NodeFrame", (435.59, 296.86), None, ()),
            "Frame.003": ("NodeFrame", (-558.57, -644.26), None, ()),
            "Frame.004": ("NodeFrame", (-408.71, 150.18), None, ()),
            "Frame.006": ("NodeFrame", (30.18, -36.04), "Frame.012", ()),
            "Frame.007": ("NodeFrame", (-669.47, -191.61), None, ()),
            "Frame.008": ("NodeFrame", (-205.41, 922.8), None, ()),
            "Frame.012": ("NodeFrame", (-2641.15, 751.31), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (846.45, -144.46), "Frame", (("Geometry", "Switch.001", "Output"), )),
            "Geometry to Instance.002": ("GeometryNodeGeometryToInstance", (551.81, -139.42), "Frame.001", (("Geometry", "Reroute.052", "Output"), )),
            "Geometry to Instance.003": ("GeometryNodeGeometryToInstance", (1120.77, -220.2), "Frame.008", (("Geometry", "Group.008", "Output"), )),
            "Geometry to Instance.004": ("GeometryNodeGeometryToInstance", (1179.13, -140.48), "Frame.007", (("Geometry", "Group.001", "Output"), )),
            "Group": ("GeometryNodeGroup", (382.48, -222.94), "Frame.012", (("Segment Count", "Reroute.014", "Output"), ("Wire Parameter", "Math.002", "Value"), )),
            "Group Input": ("NodeGroupInput", (-3331.29, 250.92), None, ()),
            "Group Output": ("NodeGroupOutput", (3165.13, -251.42), None, (("Output", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (793.63, -127.84), "Frame.007", (("Auto Knot Method", "Reroute.047", "Output"), ("End 2", "Reroute.018", "Output"), ("Input", "Group.006", "Segment"), ("Segment Info", "Group.016", "Segment Info"), )),
            "Group.002": ("GeometryNodeGroup", (330.95, -325.82), "Frame", (("Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (312.69, -52.72), "Frame.001", (("Geometry", "Reroute.020", "Output"), ("Max", "Integer Math", "Value"), ("Min", "Integer Math.001", "Value"), ("Segment Index", "Reroute", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (30.07, -36.3), "Frame.008", (("Closed Wire", "Reroute.016", "Output"), ("Segment", "Reroute.027", "Output"), ("Segment Count", "Reroute.022", "Output"), ("Segment index", "Reroute", "Output"), ("Wire", "Reroute.020", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (226.15, -86.67), "Frame.007", (("Closed Wire", "Reroute.030", "Output"), ("Segment", "Reroute.036", "Output"), ("Segment Count", "Reroute.029", "Output"), ("Segment index", "Reroute.028", "Output"), ("Wire", "Reroute.025", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (710.13, -107.96), "Frame.008", (("Auto Knot Method", "Reroute.047", "Output"), ("End 1", "Math.004", "Value"), ("End 2", "Switch.003", "Output"), ("Input", "Group.005", "Segment"), ("Segment Info", "Group.012", "Segment Info"), )),
            "Group.009": ("GeometryNodeGroup", (381.85, -63.62), "Frame.012", (("Segment Count", "Reroute.014", "Output"), ("Wire Parameter", "Math.001", "Value"), )),
            "Group.010": ("GeometryNodeGroup", (422.14, -35.86), "Frame.003", (("Auto Knot Method", "Reroute.045", "Output"), ("End 1", "Math", "Value"), ("End 2", "Reroute.046", "Output"), ("Input", "Reroute.043", "Output"), ("Segment Info", "Group.014", "Segment Info"), )),
            "Group.012": ("GeometryNodeGroup", (317.24, -151.4), "Frame.008", (("Segment CP", "Group.005", "Segment"), ("Segment Count", "Reroute.022", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (149.88, -184.82), "Frame.003", (("Segment CP", "Reroute.043", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (493.62, -176.39), "Frame.007", (("Segment CP", "Group.006", "Segment"), ("Segment Count", "Reroute.037", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (94.6, -186.33), "Frame.001", (("Value", "Reroute.041", "Output"), ("Value#1", "Compare.002", "Result"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (96.18, -79.76), "Frame.001", (("Value", "Reroute.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1595.8, 19.54), None, (("Geometry", "Geometry to Instance.003", "Instances"), ("Geometry", "Switch.002", "Output"), ("Geometry", "Switch.004", "Output"), )),
            "Math": ("ShaderNodeMath", (241.57, -103.47), "Frame.003", (("Value#1", "Reroute.044", "Output"), )),
            "Math.001": ("ShaderNodeMath", (87.72, -35.96), "Frame.006", (("Value", "Reroute.035", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.002": ("ShaderNodeMath", (88.2, -195.25), "Frame.006", (("Value", "Reroute.035", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Math.004": ("ShaderNodeMath", (378.79, -302.17), "Frame.008", (("Value#1", "Reroute.039", "Output"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (408.59, -200.03), "Frame", (("Geometry", "Closure Input", "Segment"), )),
            "Reroute": ("NodeReroute", (-1141.6, 179.47), None, (("Input", "Group Input", "Segment Index"), )),
            "Reroute.001": ("NodeReroute", (56.01, -41.06), "Frame.001", (("Input", "Reroute.027", "Output"), )),
            "Reroute.002": ("NodeReroute", (1184.26, 1054.23), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1271.18, 59.57), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.004": ("NodeReroute", (1199.45, 1084.64), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.005": ("NodeReroute", (-2584.74, 1052.17), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.006": ("NodeReroute", (-2593.44, 1079.68), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1140.6, 232.12), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.008": ("NodeReroute", (-2923.6, 515.87), None, (("Input", "Group Input", "End 2"), )),
            "Reroute.009": ("NodeReroute", (35.21, -208.96), "Frame.006", (("Input", "Reroute.008", "Output"), )),
            "Reroute.010": ("NodeReroute", (-2936.31, 537.58), None, (("Input", "Group Input", "End 1"), )),
            "Reroute.011": ("NodeReroute", (-2175.43, 208.91), None, (("Input", "Group Input", "Wire"), )),
            "Reroute.012": ("NodeReroute", (-1142.0, 273.98), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.013": ("NodeReroute", (35.21, -76.8), "Frame.007", (("Input", "Reroute.007", "Output"), )),
            "Reroute.014": ("NodeReroute", (335.51, -380.5), "Frame.012", (("Input", "Reroute.033", "Output"), )),
            "Reroute.015": ("NodeReroute", (1207.12, 1136.12), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.016": ("NodeReroute", (-1141.6, 129.08), None, (("Input", "Group Input", "Is Closed"), )),
            "Reroute.017": ("NodeReroute", (-2610.84, 1134.69), None, (("Input", "Group Input", "Wire"), )),
            "Reroute.018": ("NodeReroute", (675.46, -73.47), "Frame.007", (("Input", "Reroute.013", "Output"), )),
            "Reroute.019": ("NodeReroute", (888.12, 1108.31), None, (("Input", "Reroute.032", "Output"), )),
            "Reroute.020": ("NodeReroute", (-1141.6, 204.67), None, (("Input", "SP - Segment Iterator.002", "Geometry"), )),
            "Reroute.021": ("NodeReroute", (-1259.46, 97.98), None, (("Input", "Group Input", "End 1"), )),
            "Reroute.022": ("NodeReroute", (-314.63, 672.43), None, (("Input", "Reroute.023", "Output"), )),
            "Reroute.023": ("NodeReroute", (-1141.6, 154.27), None, (("Input", "Reroute.033", "Output"), )),
            "Reroute.024": ("NodeReroute", (767.64, -258.33), "Frame.012", (("Input", "Group", "Segment Parameter"), )),
            "Reroute.025": ("NodeReroute", (109.62, -167.67), "Frame.007", (("Input", "Reroute.020", "Output"), )),
            "Reroute.026": ("NodeReroute", (-1328.17, 206.54), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.027": ("NodeReroute", (-530.97, 282.32), None, (("Input", "Reroute.031", "Output"), )),
            "Reroute.028": ("NodeReroute", (103.45, -187.3), "Frame.007", (("Input", "Reroute", "Output"), )),
            "Reroute.029": ("NodeReroute", (95.28, -211.13), "Frame.007", (("Input", "Reroute.023", "Output"), )),
            "Reroute.030": ("NodeReroute", (89.34, -230.02), "Frame.007", (("Input", "Reroute.016", "Output"), )),
            "Reroute.031": ("NodeReroute", (-1139.09, 294.56), None, (("Input", "Reroute.050", "Output"), )),
            "Reroute.032": ("NodeReroute", (-2602.14, 1107.19), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.033": ("NodeReroute", (-2537.74, 165.75), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.034": ("NodeReroute", (-530.97, 220.97), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.035": ("NodeReroute", (38.14, -188.13), "Frame.006", (("Input", "Reroute.010", "Output"), )),
            "Reroute.036": ("NodeReroute", (-1140.6, 252.44), None, (("Input", "Reroute.048", "Output"), )),
            "Reroute.037": ("NodeReroute", (162.33, -283.1), "Frame.007", (("Input", "Reroute.029", "Output"), )),
            "Reroute.038": ("NodeReroute", (-1265.21, 78.62), None, (("Input", "Group Input", "End 2"), )),
            "Reroute.039": ("NodeReroute", (-530.97, 261.87), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.040": ("NodeReroute", (-530.97, 241.42), None, (("Input", "Reroute.036", "Output"), )),
            "Reroute.041": ("NodeReroute", (35.21, -74.85), "Frame.001", (("Input", "Reroute.040", "Output"), )),
            "Reroute.043": ("NodeReroute", (75.13, -73.76), "Frame.003", (("Input", "Reroute.026", "Output"), )),
            "Reroute.044": ("NodeReroute", (61.82, -87.55), "Frame.003", (("Input", "Reroute.021", "Output"), )),
            "Reroute.045": ("NodeReroute", (35.21, -115.11), "Frame.003", (("Input", "Reroute.003", "Output"), )),
            "Reroute.046": ("NodeReroute", (48.51, -101.33), "Frame.003", (("Input", "Reroute.038", "Output"), )),
            "Reroute.047": ("NodeReroute", (-203.51, 44.89), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.048": ("NodeReroute", (767.64, -236.18), "Frame.012", (("Input", "Group", "Segment"), )),
            "Reroute.049": ("NodeReroute", (767.64, -214.03), "Frame.012", (("Input", "Group.009", "Segment Parameter"), )),
            "Reroute.050": ("NodeReroute", (767.64, -191.87), "Frame.012", (("Input", "Group.009", "Segment"), )),
            "Reroute.052": ("NodeReroute", (508.03, -103.06), "Frame.001", (("Input", "Group.003", "Selection"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (1272.49, -166.36), "Frame", (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Reroute.011", "Output"), )),
            "SP - Segment Iterator.002": ("GeometryNodeGroup", (1466.84, -132.82), "Frame", (("Wire Fragments", "SP - Segment Iterator", "Geometry"), )),
            "SP - Segment Iterator.003": ("GeometryNodeGroup", (1827.07, -95.58), None, (("Wire Fragments", "Join Geometry", "Geometry"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (264.62, -72.57), "Frame", (("Bundle", "Closure Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (2860.68, -214.77), None, (("False", "Switch.006", "Output"), ("Switch", "Boolean Math.001", "Boolean"), ("True", "Reroute.015", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (656.77, -149.06), "Frame", (("False", "Remove Named Attribute", "Geometry"), ("Switch", "Compare.005", "Result"), ("True", "Group.002", "Segment"), )),
            "Switch.002": ("GeometryNodeSwitch", (740.79, -157.07), "Frame.001", (("Switch", "Compare", "Result"), ("True", "Geometry to Instance.002", "Instances"), )),
            "Switch.003": ("GeometryNodeSwitch", (375.29, -343.42), "Frame.008", (("Switch", "Compare.009", "Result"), ("True", "Reroute.034", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (1396.84, -35.77), "Frame.007", (("False", "Geometry to Instance.004", "Instances"), ("Switch", "Boolean Math.008", "Boolean"), )),
            "Switch.006": ("GeometryNodeSwitch", (2515.83, -304.58), None, (("False", "SP - Segment Iterator.003", "Geometry"), ("Switch", "Compare.013", "Result"), ("True", "Group.010", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (1756.82, 124.88), None, (("Geometry", "Join Geometry", "Geometry"), )),
        }