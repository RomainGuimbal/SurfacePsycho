from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.NodeGroupHhhh import NodeGroupHhhh
from nodebpy_lib.SPChangeDegreeBezierPatchIntern import SPChangeDegreeBezierPatchIntern
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPGridFromSegments import SPGridFromSegments
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolatePatchCustomParam import SPInterpolatePatchCustomParam
from nodebpy_lib.SPLoftTargetInfo import SPLoftTargetInfo
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSwitchCurveDirection import SPSwitchCurveDirection
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh


class PROTOGordonSurface(CustomGeometryGroup):
    _name = "PROTO Gordon Surface"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.proto_2_rails", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        with tree.inputs.panel("U Direction"):
            with tree.inputs.panel("Side 1"):
                object = tree.inputs.object("Object", optional_label=True)
                segment = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            with tree.inputs.panel("Side 2"):
                object_1 = tree.inputs.object("Object", optional_label=True)
                segment_1 = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2_1 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            with tree.inputs.panel("Guide"):
                object_2 = tree.inputs.object("Object", optional_label=True)
                segment_2 = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1_2 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        with tree.inputs.panel("V Direction"):
            with tree.inputs.panel("Side 1"):
                object_3 = tree.inputs.object("Object", optional_label=True)
                segment_3 = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1_3 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2_3 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            with tree.inputs.panel("Side 2"):
                object_4 = tree.inputs.object("Object", optional_label=True)
                segment_4 = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1_4 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2_4 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
            with tree.inputs.panel("Guide"):
                object_5 = tree.inputs.object("Object", optional_label=True)
                segment_5 = tree.inputs.integer("Segment", 5, min_value=0, structure_type="SINGLE", force_non_field=True)
                _end_1_5 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
                _end_2_5 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("skip cond"):
            compare = g.Compare.integer.less_than(0, 2)
        _sp_grid_from_segments = SPGridFromSegments(**{"Invert 2": True}).props(width=231.37)
        with g.Frame():
            sp_loft_target_info = SPLoftTargetInfo(Object=object_1, Segment=segment_1)
            sp_loft_target_info_1 = SPLoftTargetInfo(Object=object, Segment=segment)
        with g.Frame("Guide"):
            sp_loft_target_info_2 = SPLoftTargetInfo(Object=object_2, Segment=segment_2)
        with g.Frame():
            sp_loft_target_info_3 = SPLoftTargetInfo(Object=object_4, Segment=segment_4)
            sp_loft_target_info_4 = SPLoftTargetInfo(Object=object_3, Segment=segment_3)
        with g.Frame("Guide V"):
            sp_loft_target_info_5 = SPLoftTargetInfo(Object=object_5, Segment=segment_5)
            position = g.Position()
            reroute = g.Reroute(input=sp_loft_target_info_5.o.geometry).props(width=19.0)
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sample_index = g.SampleIndex.point.vector(reroute, position).props(label="Sample 0", hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute, position, (domain_size.o.point_count - 1).props(hide=True)).props(hide=True)
            separate_bundle = g.SeparateBundle(SPSegmentInfo(**{"Segment CP": sp_loft_target_info_5.o.geometry}).props(width=180.0))
            type = separate_bundle.items.integer("Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            knot_support = separate_bundle.items.geometry("Knot Support", structure_type="")
            knot = separate_bundle.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            combine_bundle = g.CombineBundle()
            combine_bundle.items.integer(type.output, "Type")
            combine_bundle.items.integer(point_count.output, "Point Count")
            combine_bundle.items.integer(degree.output, "Degree")
            combine_bundle.items.integer(name="Resolution")
            combine_bundle.items.geometry(knot_support.output, "Knot Support")
            combine_bundle.items.float(knot.output, "Knot")
            combine_bundle.items.float(unique_knot.output, "Unique Knot")
            combine_bundle.items.integer(multiplicity.output, "Multiplicity")
            combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length")
            combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis")
            combine_bundle.items.float(min_parameter.output, "Min Parameter")
            combine_bundle.items.float(max_parameter.output, "Max Parameter")
            combine_bundle.items.boolean(rational.output, "Rational")
            combine_bundle.items.boolean(clamped.output, "Clamped")
            combine_bundle.items.boolean(cyclic.output, "Cyclic")
            sample_index_2 = (SPEvaluateSegment(**{"Segment CP": sp_loft_target_info_5.o.geometry, "Use Custom Evaluation Points": True, "Custom Evaluation Points": 0.5, "Segment Info": combine_bundle.o.bundle}).props(width=200.0) >> g.SampleIndex.point.vector(value=g.Position())).props(label="Sample Mid", hide=True)
        position_1 = g.Position()
        reroute_1 = g.Reroute(input=sp_loft_target_info.o.geometry).props(width=19.0)
        domain_size_1 = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_2 = g.Reroute(input=sp_loft_target_info_1.o.geometry).props(width=19.0)
        domain_size_2 = g.DomainSize(reroute_2).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_3 = g.Reroute(input=sp_loft_target_info_2.o.geometry).props(width=19.0)
        domain_size_3 = g.DomainSize(reroute_3).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_4 = g.Reroute().props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_loft_target_info_1.o.geometry).props(width=19.0)
        reroute_7 = g.Reroute(input=sp_loft_target_info_2.o.p_count).props(width=19.0)
        reroute_8 = g.Reroute(input=sp_loft_target_info_2.o.is_target_present).props(width=19.0)
        reroute_9 = g.Reroute(input=sp_loft_target_info_5.o.p_count).props(width=19.0)
        reroute_10 = g.Reroute(input=sp_loft_target_info.o.p_count).props(width=19.0)
        reroute_11 = g.Reroute(input=sp_loft_target_info_5.o.is_target_present).props(width=19.0)
        reroute_12 = g.Reroute(input=sp_loft_target_info.o.is_target_present).props(width=19.0)
        reroute_13 = g.Reroute(input=sp_loft_target_info_4.o.geometry).props(width=19.0)
        reroute_14 = g.Reroute(input=sp_loft_target_info_3.o.geometry).props(width=19.0)
        reroute_15 = g.Reroute(input=sp_loft_target_info_1.o.p_count).props(width=19.0)
        reroute_16 = g.Reroute(input=sp_loft_target_info_4.o.p_count).props(width=19.0)
        reroute_17 = g.Reroute(input=sp_loft_target_info_2.o.geometry).props(width=19.0)
        reroute_18 = g.Reroute(input=sp_loft_target_info_5.o.geometry).props(width=19.0)
        reroute_19 = g.Reroute(input=sp_loft_target_info.o.geometry).props(width=19.0)
        reroute_20 = g.Reroute(input=sp_loft_target_info_3.o.p_count).props(width=19.0)
        reroute_21 = g.Reroute(input=sp_loft_target_info_3.o.is_target_present).props(width=19.0)
        reroute_22 = g.Reroute(input=sp_loft_target_info_1.o.is_target_present).props(width=19.0)
        reroute_23 = g.Reroute(input=sp_loft_target_info_4.o.is_target_present).props(width=19.0)
        with g.Frame("Sweeps"):
            nodegroup_hhhh = NodeGroupHhhh(_named_links=[("Input", reroute_22), ("Input", reroute_6), ("Input", reroute_15), ("Input", reroute_8), ("Input", reroute_17), ("Input", reroute_7), ("Input", reroute_12), ("Input", reroute_19), ("Input", reroute_10)])
            nodegroup_hhhh_1 = NodeGroupHhhh(_named_links=[("Input", reroute_23), ("Input", reroute_13), ("Input", reroute_16), ("Input", reroute_11), ("Input", reroute_18), ("Input", reroute_9), ("Input", reroute_21), ("Input", reroute_14), ("Input", reroute_20)])
        with g.Frame("Match degrees"):
            integer_math = nodegroup_hhhh.o.v_count - nodegroup_hhhh_1.o.u_count
            integer_math_1 = nodegroup_hhhh.o.u_count - nodegroup_hhhh_1.o.v_count
            sp_change_degree_bezier_patch_intern = SPChangeDegreeBezierPatchIntern(Grid=nodegroup_hhhh_1, **{"U Count": nodegroup_hhhh_1.o.u_count, "V Count": nodegroup_hhhh_1.o.v_count, "U Iteration": integer_math.max(0), "V Iteration": integer_math_1.max(0)}).props(width=318.15)
            sp_change_degree_bezier_patch_intern_1 = SPChangeDegreeBezierPatchIntern(Grid=nodegroup_hhhh, **{"U Count": nodegroup_hhhh.o.u_count, "V Count": nodegroup_hhhh.o.v_count, "U Iteration": g.Reroute(input=integer_math_1.min(0) - 0).props(width=19.0), "V Iteration": g.Reroute(input=0 - integer_math.min(0)).props(width=19.0)}).props(width=318.15)
        reroute_24 = g.Reroute(input=sp_change_degree_bezier_patch_intern_1.o.u_count).props(width=19.0)
        reroute_25 = g.Reroute(input=sp_change_degree_bezier_patch_intern_1.o.v_count).props(width=19.0)
        _sp_interpolate_patch_custom_param = SPInterpolatePatchCustomParam(**{"U Count": reroute_24, "V Count": reroute_25, "V Parameter": 0.1}).props(width=240.0)
        sp_rotate_grid_index = SPRotateGridIndex(**{"Side offset": 3, "U Count": g.Reroute(input=sp_change_degree_bezier_patch_intern.o.v_count).props(width=19.0), "V Count": g.Reroute(input=sp_change_degree_bezier_patch_intern.o.u_count).props(width=19.0)}).props(width=160.0)
        sample_index_3 = (
            sp_change_degree_bezier_patch_intern
            >> g.SampleIndex.point.vector(value=g.Position(), index=sp_rotate_grid_index.o.index)
        )
        sample_index_4 = g.SampleIndex.point.vector(reroute_1, position_1, (domain_size_1.o.point_count - 1).props(hide=True)).props(hide=True)
        sample_index_5 = g.SampleIndex.point.vector(reroute_2, position_1, (domain_size_2.o.point_count - 1).props(hide=True)).props(hide=True)
        sample_index_6 = g.SampleIndex.point.vector(reroute_3, position_1, (domain_size_3.o.point_count - 1).props(hide=True)).props(hide=True)
        index_switch = g.IndexSwitch.vector(g.Index(), (g.SampleIndex.point.vector(reroute_2, position_1).props(label="Sample 0", hide=True), sample_index_1, sample_index_5, g.SampleIndex.point.vector(reroute_3, position_1).props(label="Sample 0", hide=True), sample_index_2, sample_index_6, sample_index_4, sample_index, g.SampleIndex.point.vector(reroute_1, position_1).props(label="Sample 0", hide=True)))
        separate_geometry = g.SeparateGeometry.point(reroute_4, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        set_position = (
            SPGridMesh(**{"U Count": 3, "V Count": 3, "Shade Smooth": False}).props(width=160.0, hide=True)
            >> g.SetPosition(position=index_switch)
        )
        sample_index_7 = (
            SPChangeDegreeBezierPatchIntern(Grid=set_position, **{"U Count": 3, "V Count": 3, "U Iteration": sp_change_degree_bezier_patch_intern_1.o.u_count - 3, "V Iteration": sp_change_degree_bezier_patch_intern_1.o.v_count - 3}).props(width=318.15)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        _switch = g.Switch.geometry(true=SPSwitchCurveDirection(Geometry=sp_loft_target_info.o.geometry))
        set_position_1 = (
            sp_change_degree_bezier_patch_intern_1
            >> g.SetPosition(offset=sample_index_3.o.value - sample_index_7)
        )
        set_shade_smooth = (
            SPInterpolateBezierPatchUniform(Geometry=set_position_1, **{"U Count": reroute_24, "V Count": reroute_25}).props(width=240.0)
            >> g.SetShadeSmooth.face()
        )
        reroute_26 = g.Reroute(input=set_shade_smooth.o.mesh).props(width=19.0)
        join_geometry = g.JoinGeometry((SPPassTrough(Geom=reroute_26, All=reroute_5).props(width=236.83), separate_geometry.o.selection))
        _switch_1 = compare.o.result.switch.geometry(join_geometry, reroute_5)

        reroute_26 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (666.39, -400.84), "Frame.005", (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Compare.004": ("FunctionNodeCompare", (30.08, -35.97), "Frame.006", ()),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-2089.93, 1873.93), None, (("Geometry", "Reroute.001", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (941.05, -592.57), "Frame.005", (("Geometry", "Reroute.003", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-2236.19, 2436.52), None, (("Geometry", "Reroute.007", "Output"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (-2241.5, 2317.57), None, (("Geometry", "Reroute.008", "Output"), )),
            "Frame": ("NodeFrame", (-3265.94, 2562.24), None, ()),
            "Frame.001": ("NodeFrame", (-3244.76, 2087.39), None, ()),
            "Frame.002": ("NodeFrame", (83.65, 1306.51), None, ()),
            "Frame.003": ("NodeFrame", (554.29, 1412.92), None, ()),
            "Frame.004": ("NodeFrame", (-3238.41, 1580.71), None, ()),
            "Frame.005": ("NodeFrame", (-2514.71, 1624.8), None, ()),
            "Frame.006": ("NodeFrame", (3703.24, 674.51), None, ()),
            "Group Input": ("NodeGroupInput", (-3557.51, 2237.82), None, ()),
            "Group Output": ("NodeGroupOutput", (4447.54, 1538.62), None, (("Geometry", "Reroute", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (30.27, -447.14), "Frame.002", (("Input", "Reroute.032", "Output"), ("Input#1", "Reroute.022", "Output"), ("Input#2", "Reroute.025", "Output"), ("Input#3", "Reroute.020", "Output"), ("Input#4", "Reroute.027", "Output"), ("Input#5", "Reroute.018", "Output"), ("Input#6", "Reroute.030", "Output"), ("Input#7", "Reroute.023", "Output"), ("Input#8", "Reroute.029", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (3131.19, 1063.17), None, ()),
            "Group.005": ("GeometryNodeGroup", (3304.81, 1543.84), None, (("Geometry", "Set Position", "Geometry"), ("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (641.17, -56.29), "Frame.003", (("Grid", "Group.009", "Geometry"), ("U Count", "Group.009", "U Count"), ("U Iteration", "Reroute.004", "Output"), ("V Count", "Group.009", "V Count"), ("V Iteration", "Reroute.005", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (597.88, -454.66), "Frame.003", (("Grid", "Group.002", "Geometry"), ("U Count", "Group.002", "U Count"), ("U Iteration", "Integer Math.013", "Value"), ("V Count", "Group.002", "V Count"), ("V Iteration", "Integer Math.012", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (1894.01, 1858.47), None, (("Grid", "Set Position.001", "Geometry"), ("U Iteration", "Integer Math.014", "Value"), ("V Iteration", "Integer Math.015", "Value"), )),
            "Group.009": ("GeometryNodeGroup", (30.12, -55.98), "Frame.002", (("Input", "Reroute.031", "Output"), ("Input#1", "Reroute.015", "Output"), ("Input#2", "Reroute.024", "Output"), ("Input#3", "Reroute.017", "Output"), ("Input#4", "Reroute.026", "Output"), ("Input#5", "Reroute.016", "Output"), ("Input#6", "Reroute.021", "Output"), ("Input#7", "Reroute.028", "Output"), ("Input#8", "Reroute.019", "Output"), )),
            "Group.028": ("GeometryNodeGroup", (3304.43, 1369.37), None, (("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Group.035": ("GeometryNodeGroup", (29.93, -235.75), "Frame", (("Object", "Group Input", "Object#1"), ("Segment", "Group Input", "Segment#1"), )),
            "Group.036": ("GeometryNodeGroup", (30.25, -56.29), "Frame.001", (("Object", "Group Input", "Object#2"), ("Segment", "Group Input", "Segment#2"), )),
            "Group.037": ("GeometryNodeGroup", (35.39, -50.05), "Frame", (("Object", "Group Input", "Object"), ("Segment", "Group Input", "Segment"), )),
            "Group.038": ("GeometryNodeGroup", (3949.5, 1165.91), None, (("All", "Reroute.006", "Output"), ("Geom", "Reroute", "Output"), )),
            "Group.039": ("GeometryNodeGroup", (30.05, -237.17), "Frame.004", (("Object", "Group Input", "Object#4"), ("Segment", "Group Input", "Segment#4"), )),
            "Group.040": ("GeometryNodeGroup", (30.19, -193.02), "Frame.005", (("Object", "Group Input", "Object#5"), ("Segment", "Group Input", "Segment#5"), )),
            "Group.041": ("GeometryNodeGroup", (30.05, -50.11), "Frame.004", (("Object", "Group Input", "Object#3"), ("Segment", "Group Input", "Segment#3"), )),
            "Group.042": ("GeometryNodeGroup", (-2781.48, 1991.61), None, (("Geometry", "Group.035", "Geometry"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (-938.37, 2490.74), None, (("0", "Sample Index.002", "Value"), ("1", "Sample Index.010", "Value"), ("2", "Sample Index.006", "Value"), ("3", "Sample Index.009", "Value"), ("4", "Sample Index.008", "Value"), ("5", "Sample Index.011", "Value"), ("6", "Sample Index.003", "Value"), ("7", "Sample Index.007", "Value"), ("8", "Sample Index.005", "Value"), ("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (-2037.1, 2721.86), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (2059.57, 1507.39), None, ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.02, -725.79), "Frame.003", (("Value", "Group.009", "V Count"), ("Value#1", "Group.002", "U Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (58.53, -335.94), "Frame.003", (("Value", "Group.009", "U Count"), ("Value#1", "Group.002", "V Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (229.15, -798.6), "Frame.003", (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (401.65, -787.2), "Frame.003", (("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (246.26, -432.28), "Frame.003", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (396.59, -430.25), "Frame.003", (("Value", "Integer Math.010", "Value"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (245.18, -293.65), "Frame.003", (("Value", "Integer Math.007", "Value"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (229.41, -645.9), "Frame.003", (("Value", "Integer Math.004", "Value"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (1680.06, 1745.51), None, (("Value", "Group.006", "U Count"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (1681.24, 1613.54), None, (("Value", "Group.006", "V Count"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (-2090.68, 1835.61), None, (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (940.3, -630.89), "Frame.005", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (-2236.94, 2398.2), None, (("Value", "Domain Size.002", "Point Count"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (-2242.25, 2279.25), None, (("Value", "Domain Size.003", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4263.4, 1033.56), None, (("Geometry", "Group.038", "Geom"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (3484.79, 749.99), None, ()),
            "Position": ("GeometryNodeInputPosition", (2104.05, 1014.99), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (2051.99, 1573.01), None, ()),
            "Position.003": ("GeometryNodeInputPosition", (-2308.98, 2654.11), None, ()),
            "Position.004": ("GeometryNodeInputPosition", (857.56, -36.06), "Frame.005", ()),
            "Position.005": ("GeometryNodeInputPosition", (883.05, -211.18), "Frame.005", ()),
            "Reroute": ("NodeReroute", (3806.35, 1503.14), None, (("Input", "Set Shade Smooth", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (-2148.89, 1935.01), None, (("Input", "Group.035", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (2037.97, 796.36), None, (("Input", "Group.007", "U Count"), )),
            "Reroute.003": ("NodeReroute", (902.6, -161.21), "Frame.005", (("Input", "Group.040", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (598.34, -263.73), "Frame.003", (("Input", "Integer Math.011", "Value"), )),
            "Reroute.005": ("NodeReroute", (608.38, -295.37), "Frame.003", (("Input", "Integer Math.009", "Value"), )),
            "Reroute.006": ("NodeReroute", (3692.36, 912.08), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.007": ("NodeReroute", (-2317.82, 2549.17), None, (("Input", "Group.037", "Geometry"), )),
            "Reroute.008": ("NodeReroute", (-2317.82, 2359.04), None, (("Input", "Group.036", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (3494.59, 896.86), None, ()),
            "Reroute.012": ("NodeReroute", (2037.97, 774.12), None, (("Input", "Group.007", "V Count"), )),
            "Reroute.013": ("NodeReroute", (3150.13, 1344.05), None, (("Input", "Group.006", "U Count"), )),
            "Reroute.014": ("NodeReroute", (3150.61, 1320.08), None, (("Input", "Group.006", "V Count"), )),
            "Reroute.015": ("NodeReroute", (-2297.81, -60.52), None, (("Input", "Group.037", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (-2365.74, -231.49), None, (("Input", "Group.036", "P Count"), )),
            "Reroute.017": ("NodeReroute", (-2350.3, -191.58), None, (("Input", "Group.036", "Is Target Present"), )),
            "Reroute.018": ("NodeReroute", (-2577.76, -762.94), None, (("Input", "Group.040", "P Count"), )),
            "Reroute.019": ("NodeReroute", (-2355.86, -206.22), None, (("Input", "Group.035", "P Count"), )),
            "Reroute.020": ("NodeReroute", (-2560.79, -720.29), None, (("Input", "Group.040", "Is Target Present"), )),
            "Reroute.021": ("NodeReroute", (-2341.25, -167.67), None, (("Input", "Group.035", "Is Target Present"), )),
            "Reroute.022": ("NodeReroute", (-2494.98, -550.27), None, (("Input", "Group.041", "Geometry"), )),
            "Reroute.023": ("NodeReroute", (-2548.16, -688.54), None, (("Input", "Group.039", "Geometry"), )),
            "Reroute.024": ("NodeReroute", (-2305.88, -79.34), None, (("Input", "Group.037", "P Count"), )),
            "Reroute.025": ("NodeReroute", (-2502.62, -570.66), None, (("Input", "Group.041", "P Count"), )),
            "Reroute.026": ("NodeReroute", (-2357.95, -211.56), None, (("Input", "Group.036", "Geometry"), )),
            "Reroute.027": ("NodeReroute", (-2569.28, -741.61), None, (("Input", "Group.040", "Geometry"), )),
            "Reroute.028": ("NodeReroute", (-2348.54, -186.95), None, (("Input", "Group.035", "Geometry"), )),
            "Reroute.029": ("NodeReroute", (-2556.29, -708.96), None, (("Input", "Group.039", "P Count"), )),
            "Reroute.030": ("NodeReroute", (-2540.04, -668.12), None, (("Input", "Group.039", "Is Target Present"), )),
            "Reroute.031": ("NodeReroute", (-2289.74, -41.69), None, (("Input", "Group.037", "Is Target Present"), )),
            "Reroute.032": ("NodeReroute", (-2487.11, -529.92), None, (("Input", "Group.041", "Is Target Present"), )),
            "SP - Evaluate Segment": ("GeometryNodeGroup", (857.52, -316.41), "Frame.005", (("Segment CP", "Group.040", "Geometry"), ("Segment Info", "Combine Bundle", "Bundle"), )),
            "SP - Rotate Grid index": ("GeometryNodeGroup", (2087.75, 943.13), None, (("U Count", "Reroute.012", "Output"), ("V Count", "Reroute.002", "Output"), )),
            "SP - Rotate Grid index.001": ("GeometryNodeGroup", (-944.54, 2654.2), None, ()),
            "SP - Segment Info": ("GeometryNodeGroup", (281.98, -458.65), "Frame.005", (("Segment CP", "Group.040", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2361.39, 1191.06), None, (("Geometry", "Group.007", "Grid"), ("Index", "SP - Rotate Grid index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (2284.07, 1735.45), None, (("Geometry", "Group.008", "Grid"), ("Index", "Index.004", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-2048.27, 2574.39), None, (("Geometry", "Reroute.007", "Output"), ("Value", "Position.003", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-1902.26, 1910.36), None, (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.016", "Value"), ("Value", "Position.003", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-1912.56, 2003.98), None, (("Geometry", "Reroute.001", "Output"), ("Value", "Position.003", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (-2048.27, 2452.64), None, (("Geometry", "Reroute.007", "Output"), ("Index", "Integer Math.018", "Value"), ("Value", "Position.003", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1158.61, -169.16), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1158.56, -332.71), "Frame.005", (("Geometry", "SP - Evaluate Segment", "Meshed"), ("Value", "Position.005", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (-2048.27, 2388.4), None, (("Geometry", "Reroute.008", "Output"), ("Value", "Position.003", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (1157.31, -465.44), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.017", "Value"), ("Value", "Position.004", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (-2048.27, 2266.65), None, (("Geometry", "Reroute.008", "Output"), ("Index", "Integer Math.019", "Value"), ("Value", "Position.003", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (494.19, -402.86), "Frame.005", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (3655.32, 861.92), None, (("Geometry", "Reroute.010", "Output"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (2897.47, 1472.62), None, (("Geometry", "Group.006", "Grid"), ("Offset", "Vector Math", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (-722.15, 2542.3), None, (("Geometry", "SP - Rotate Grid index.001", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (3652.2, 1576.34), None, (("Mesh", "Group.005", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (-2610.23, 2000.63), None, (("True", "Group.042", "Geometry"), )),
            "Switch.016": ("GeometryNodeSwitch", (4505.92, 907.99), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Compare.004", "Result"), ("True", "Reroute.006", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (2705.96, 1323.71), None, (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
        }