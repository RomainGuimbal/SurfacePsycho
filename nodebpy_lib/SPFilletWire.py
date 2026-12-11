from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBlendSegmentPairsIntern import SPBlendSegmentPairsIntern
from nodebpy_lib.SPTrimSegmentsForFilletIntern import SPTrimSegmentsForFilletIntern
from nodebpy_lib.SPWireSegmentsCountsNotAccurate import SPWireSegmentsCountsNotAccurate
from nodebpy_lib.SPWireSegmentsPCountsNOLOOPBUTSLOW import SPWireSegmentsPCountsNOLOOPBUTSLOW
from nodebpy_lib.utils.SPSegmentCPLength import SPSegmentCPLength


class SPFilletWire(CustomGeometryGroup):
    _name = "SP - Fillet Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_fillet_wire", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        segment_index = tree.inputs.integer("Segment Index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        closed_wire = tree.inputs.boolean("Closed Wire", True, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Factor", optional_label=True, structure_type="SINGLE", force_non_field=True)
        fillet = tree.inputs.float("Fillet", 0.0, subtype="FACTOR")
        continuity_level = tree.inputs.integer("Continuity Level", 3, min_value=0, max_value=4, structure_type="FIELD")
        tension_offset = tree.inputs.float("Tension Offset", 0.0)
        influence = tree.inputs.float("Influence", 1.0, min_value=0.0, max_value=2.0, subtype="FACTOR", default_attribute="bevel_weight_vert")
        output = tree.outputs.geometry("Output")

        menu_switch = g.MenuSwitch.integer(method, {"Factor": 0, "Distance (Fast)": 1, "Distance (Accurate)": 2})
        reroute = g.Reroute(input=segment_index).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=influence).props(label="Influence", width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=g.Reroute(input=continuity_level).props(label="Continuity", width=19.0).o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=fillet).props(label="Fillet", width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=mesh).props(width=19.0)
        with g.Frame("Influence skip"):
            attribute_statistic = g.AttributeStatistic.point.float(reroute_4, attribute=reroute_1).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            reroute_5 = g.Reroute(input=g.Compare.float.equal(attribute_statistic.o.sum, 0.0, 0.0000001).o.result).props(label="skip (influence 0)", width=19.0)
        domain_size = g.DomainSize(reroute_4).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(reroute_4).props(hide=True)).props(hide=True)
        reroute_6 = g.Reroute(input=closed_wire).props(label="Closed", width=19.0)
        reroute_7 = g.Reroute(input=segment_count).props(label="Segment Count", width=19.0)
        with g.Frame():
            reroute_8 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            reroute_9 = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_7.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_11 = g.Reroute(input=reroute.o.output).props(width=19.0)
            _sp_wire_segments_counts_not_accurate = SPWireSegmentsCountsNotAccurate(Geometry=reroute_9, **{"Segment Count": reroute_10, "Point Count": reroute_8, "Segment index": reroute_11.o.output.point.evaluate().props(hide=True)}).props(width=309.26)
            sp_wire_segments_p_counts_no_loop_but_slow = SPWireSegmentsPCountsNOLOOPBUTSLOW(Geometry=reroute_9, **{"Segment index": reroute_11, "Segment Count": reroute_10}, Closed=reroute_6).props(width=324.84)
        with g.Frame("starting index of segment"):
            reroute_12 = g.Reroute(input=sp_wire_segments_p_counts_no_loop_but_slow.o.cp_count).props(width=19.0)
            accumulate_field = g.IntegerMath.subtract(reroute_12, reroute_12 > 0).props(hide=True).o.value.point.trailing()
            integer_math = accumulate_field.point.at(g.Index()) % reroute_8
        reroute_13 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=integer_math).props(width=19.0)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(curve_to_mesh, "Wire")
        combine_bundle.items.integer(domain_size.o.point_count, "Point Count")
        combine_bundle.items.float(SPSegmentCPLength().props(width=272.74), "CP Length")
        combine_bundle.items.integer(g.Reroute(input=menu_switch.o.output).props(width=19.0), "Method")
        combine_bundle.items.integer(reroute_13, "Segment Count")
        combine_bundle.items.float(reroute_3, "Fillet")
        combine_bundle.items.integer(reroute_2, "Continuity Level")
        combine_bundle.items.float(reroute_1.o.output.point.at(reroute_14).props(hide=True), "Influence")
        combine_bundle.items.boolean(reroute_5, "Skip Influence 0")
        evaluate_at_index = g.Reroute(input=tension_offset).props(label="Tension offset", width=19.0).o.output.point.at(reroute_14).props(hide=True)
        sp_trim_segments_for_fillet_intern = SPTrimSegmentsForFilletIntern(**{"Segment Index": reroute, "Closed Wire": g.Reroute(input=reroute_6.o.output).props(width=19.0)}, Bundle=combine_bundle.o.bundle).props(width=239.92)
        sp_blend_segment_pairs_intern = SPBlendSegmentPairsIntern(**{"Segment Instances": sp_trim_segments_for_fillet_intern.o.instances}, Bundle=combine_bundle.o.bundle, **{"Tension offset": evaluate_at_index}, _named_links=[("Input", sp_trim_segments_for_fillet_intern.o.geometry), ("Input", sp_trim_segments_for_fillet_intern.o.segment_type)]).props(width=226.13)
        with g.Frame().props(color=(0.207, 0.207, 0.207)):
            with g.Frame():
                realize_instances = g.RealizeInstances(geometry=sp_trim_segments_for_fillet_intern.o.instances, depth=1, realize_to_point_domain=True).props(hide=True)
                merge_by_distance = (
                    (g.JoinGeometry((sp_blend_segment_pairs_intern, realize_instances)).props(hide=True) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=True)).props(width=140.0)
                    >> g.MergeByDistance(distance=0.000001)
                )
            with g.Frame("Skip"):
                boolean_math = (g.Compare.float.equal(fillet, 0.0, 0.000001).o.result | (reroute_13 < 2)).props(hide=True)
                boolean_math.switch.geometry(merge_by_distance, mesh) >> output

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (381.78, -185.33), "Frame.011", (("Value", "Integer Math.006", "Value"), )),
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (29.92, -45.17), "Frame.010", (("Attribute", "Reroute.023", "Output"), ("Geometry", "Reroute.038", "Output"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (208.64, -267.53), "Frame.001", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Combine Bundle": ("NodeCombineBundle", (-2206.54, -1056.73), None, (("CP Length", "Group.005", "Total"), ("Continuity Level", "Reroute.004", "Output"), ("Fillet", "Reroute.001", "Output"), ("Influence", "Evaluate at Index.002", "Value"), ("Method", "Reroute.008", "Output"), ("Point Count", "Domain Size", "Point Count"), ("Segment Count", "Reroute.007", "Output"), ("Skip Influence 0", "Reroute.026", "Output"), ("Wire", "Curve to Mesh", "Mesh"), )),
            "Compare": ("FunctionNodeCompare", (29.93, -303.12), "Frame.001", (("A", "Reroute.007", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (203.0, -198.27), "Frame.002", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.006": ("FunctionNodeCompare", (207.61, -71.97), "Frame.001", (("A", "Group Input.001", "Fillet"), )),
            "Compare.007": ("FunctionNodeCompare", (197.93, -36.2), "Frame.010", (("A", "Attribute Statistic", "Sum"), )),
            "Compare.009": ("FunctionNodeCompare", (60.5, -235.9), "Frame.011", (("A", "Reroute.003", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-4811.84, -1133.08), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-4819.98, -1235.31), None, (("Geometry", "Reroute.038", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (566.76, -56.44), "Frame.011", (("Index", "Index.003", "Index"), ("Value", "Accumulate Field.002", "Trailing"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-2502.12, -1403.87), None, (("Index", "Reroute.009", "Output"), ("Value", "Reroute.023", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (-2502.6, -1364.05), None, (("Index", "Reroute.009", "Output"), ("Value", "Reroute.027", "Output"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (35.11, -403.43), "Frame.007", (("Value", "Reroute.071", "Output"), )),
            "Frame.001": ("NodeFrame", (937.06, -30.18), "Frame.008", ()),
            "Frame.002": ("NodeFrame", (30.18, -342.56), "Frame.008", ()),
            "Frame.007": ("NodeFrame", (-4211.79, -1782.82), None, ()),
            "Frame.008": ("NodeFrame", (-1323.0, -788.26), None, ()),
            "Frame.010": ("NodeFrame", (-3753.0, -1491.85), None, ()),
            "Frame.011": ("NodeFrame", (-3540.24, -1822.2), None, ()),
            "Group": ("GeometryNodeGroup", (-1577.78, -1184.77), None, (("Bundle", "Combine Bundle", "Bundle"), ("Input", "Group.006", "Geometry"), ("Input#1", "Group.006", "Segment Type"), ("Segment Instances", "Group.006", "Instances"), ("Tension offset", "Evaluate at Index.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-5583.23, -1204.08), None, ()),
            "Group Output": ("NodeGroupOutput", (348.81, -1183.56), None, (("Output", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (181.21, -235.34), "Frame.007", (("Geometry", "Reroute.006", "Output"), ("Point Count", "Reroute.002", "Output"), ("Segment Count", "Reroute.033", "Output"), ("Segment index", "Evaluate on Domain", "Value"), )),
            "Group.003": ("GeometryNodeGroup", (182.6, -40.71), "Frame.007", (("Closed", "Reroute.044", "Output"), ("Geometry", "Reroute.006", "Output"), ("Segment Count", "Reroute.033", "Output"), ("Segment index", "Reroute.071", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (-2843.54, -752.54), None, ()),
            "Group.006": ("GeometryNodeGroup", (-2020.5, -714.62), None, (("Bundle", "Combine Bundle", "Bundle"), ("Closed Wire", "Reroute", "Output"), ("Segment Index", "Reroute.005", "Output"), )),
            "Index.003": ("GeometryNodeInputIndex", (391.7, -118.6), "Frame.011", ()),
            "Integer Math.006": ("FunctionNodeIntegerMath", (220.37, -207.25), "Frame.011", (("Value", "Reroute.003", "Output"), ("Value#1", "Compare.009", "Result"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (761.37, -35.96), "Frame.011", (("Value", "Evaluate at Index.001", "Value"), ("Value#1", "Reroute.002", "Output"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (206.22, -146.7), "Frame.002", (("Geometry", "Group", "Geometry"), ("Geometry", "Realize Instances.002", "Geometry"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-5171.81, -782.56), None, (("Menu", "Group Input", "Method"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (570.36, -71.37), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-4812.97, -1178.34), None, (("Mesh", "Reroute.038", "Output"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (210.99, -102.5), "Frame.002", (("Geometry", "Group.006", "Instances"), )),
            "Reroute": ("NodeReroute", (-2832.34, -1288.06), None, (("Input", "Reroute.044", "Output"), )),
            "Reroute.001": ("NodeReroute", (-2828.51, -1312.02), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.002": ("NodeReroute", (68.97, -198.09), "Frame.007", (("Input", "Domain Size", "Point Count"), )),
            "Reroute.003": ("NodeReroute", (35.21, -211.16), "Frame.011", (("Input", "Group.003", "CP Count"), )),
            "Reroute.004": ("NodeReroute", (-2817.63, -1336.16), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.005": ("NodeReroute", (-4693.06, -943.28), None, (("Input", "Group Input", "Segment Index"), )),
            "Reroute.006": ("NodeReroute", (86.19, -35.21), "Frame.007", (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.007": ("NodeReroute", (-2518.65, -915.52), None, (("Input", "Reroute.067", "Output"), )),
            "Reroute.008": ("NodeReroute", (-4004.78, -1258.26), None, (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.009": ("NodeReroute", (-2532.43, -1402.33), None, (("Input", "Integer Math.007", "Value"), )),
            "Reroute.016": ("NodeReroute", (35.21, -237.62), "Frame.007", (("Input", "Reroute.067", "Output"), )),
            "Reroute.023": ("NodeReroute", (-3892.38, -1410.36), None, (("Input", "Reroute.028", "Output"), )),
            "Reroute.026": ("NodeReroute", (386.1, -69.15), "Frame.010", (("Input", "Compare.007", "Result"), )),
            "Reroute.027": ("NodeReroute", (-5361.87, -1385.46), None, (("Input", "Group Input", "Tension Offset"), )),
            "Reroute.028": ("NodeReroute", (-5366.33, -1412.75), None, (("Input", "Group Input", "Influence"), )),
            "Reroute.029": ("NodeReroute", (-5361.87, -1354.46), None, (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.030": ("NodeReroute", (-5366.33, -1327.99), None, (("Input", "Group Input", "Fillet"), )),
            "Reroute.033": ("NodeReroute", (140.0, -241.66), "Frame.007", (("Input", "Reroute.016", "Output"), )),
            "Reroute.038": ("NodeReroute", (-5041.83, -1258.98), None, (("Input", "Group Input", "Mesh"), )),
            "Reroute.044": ("NodeReroute", (-5375.2, -1295.34), None, (("Input", "Group Input", "Closed Wire"), )),
            "Reroute.067": ("NodeReroute", (-4672.77, -957.68), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.071": ("NodeReroute", (41.88, -336.54), "Frame.007", (("Input", "Reroute.005", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (403.36, -30.08), "Frame.002", (("Geometry", "Join Geometry.003", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (407.55, -357.3), "Frame.001", (("False", "Merge by Distance", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input.001", "Mesh"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.43, -268.75), "Frame.002", ()),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (31.2, -35.94),
                "parent": "Frame.001",
                "links": [
                    ("Fillet", "Compare.006", "A"),
                    ("Mesh", "Switch", "True"),
                ],
            },
        ]