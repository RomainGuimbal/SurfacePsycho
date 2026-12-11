from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierBasisMatrix import SPBezierBasisMatrix
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPCrownControlALTNormal import SPCrownControlALTNormal
from nodebpy_lib.SPEvaluateInterpolatedPatchSingleDirection import SPEvaluateInterpolatedPatchSingleDirection
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPInvertCentrosymmetricMatrix import SPInvertCentrosymmetricMatrix
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPCrownControlIntern import SPCrownControlIntern
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.index_utils.SPSideIndexOfGridContour import SPSideIndexOfGridContour
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV


class SPCrownSurface(CustomGeometryGroup):
    _name = "SP - Crown Surface"
    _tree_properties = {"default_group_node_width": 150, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        ratio = tree.inputs.float("Ratio", 0.1, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        bias = tree.inputs.float("Bias", 0.0, min_value=-1.0, max_value=1.0, subtype="FACTOR")
        spread = tree.inputs.float("Spread", 0.0, min_value=0.0, max_value=1.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_isolate_control_grid_side = SPIsolateControlGridSide().props(width=220.0)
        reroute = g.Reroute().props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.25)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=244.78)
        sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv).props(width=268.62)
        sp_side_index_of_grid_contour = SPSideIndexOfGridContour(**{"Vertices U": sp_retrieve_grid_size.o.u_count, "Vertices V": sp_retrieve_grid_size.o.v_count}).props(width=220.0)
        separate_bundle = g.SeparateBundle(sp_fundamental_forms_from_derivatives.o.fundamental_forms)
        separate_bundle.items.float("E")
        separate_bundle.items.float("F")
        separate_bundle.items.float("G")
        separate_bundle.items.float("L")
        separate_bundle.items.float("M")
        separate_bundle.items.float("N")
        separate_bundle.items.vector("Normal")
        separate_bundle.items.vector("U Derivative")
        separate_bundle.items.vector("V Derivative")
        set_position = (g.Reroute(input=separate_geometry.o.inverted).props(width=19.0) >> g.SetPosition()).props(hide_inputs=["Selection", "Position"])
        _join_geometry = g.JoinGeometry((set_position, g.Reroute(input=separate_geometry.o.selection).props(width=19.0)))
        split_to_instances = g.SplitToInstances.edge(separate_geometry.o.inverted, group_id=sp_side_index_of_grid_contour)
        with g.Frame():
            integer_math = g.IntegerMath.subtract(value_001=1).props(width=100.0, hide=True)
            math_1 = (g.Index().props(width=100.0, hide=True).o.index / integer_math).props(hide=True)
            reroute_2 = g.Reroute(input=split_to_instances.o.instances).props(width=19.0)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute_3, "Fallback Resolution": integer_math}).props(width=220.0)
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": reroute_3, "Segment Info": sp_segment_info}).props(width=289.05)
            sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_3, "Parameter Support": reroute_3}, Parameter=math_1, **{"Segment Info": sp_segment_info}).props(width=289.05)
            capture = g.CaptureAttribute.point(geometry=sp_evaluate_segment)
            normal = capture.items.vector(sp_segment_derivatives.o.velocity, "Normal")
            reroute_4 = g.Reroute(input=normal.output).props(width=19.0)
            reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": reroute_5, "Fallback Resolution": integer_math}).props(width=220.0)
            sp_segment_derivatives_1 = SPSegmentDerivatives(**{"Control Geom": reroute_5, "Parameter Support": reroute_5}, Parameter=math_1, **{"Segment Info": sp_segment_info_1}).props(width=289.05)
            sp_evaluate_segment_1 = SPEvaluateSegment(**{"Segment CP": reroute_5, "Segment Info": sp_segment_info_1}).props(width=289.05)
            capture_1 = g.CaptureAttribute.point(geometry=sp_evaluate_segment_1)
            normal_1 = capture_1.items.vector(sp_segment_derivatives_1.o.velocity, "Normal")
            reroute_6 = g.Reroute(input=capture_1.o.geometry).props(width=19.0)
            reroute_7 = g.Reroute(input=normal_1.output).props(width=19.0)
            reroute_8 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        with g.Frame():
            position = g.Position()
            reroute_9 = g.Reroute(input=bias).props(width=19.0)
            reroute_10 = g.Reroute(input=spread).props(width=19.0)
            reroute_11 = g.Reroute(input=ratio).props(width=19.0)
            sp_crown_control_intern = SPCrownControlIntern(Normal=(1.0, 0.0, 0.0), Ratio=reroute_11, Bias=reroute_9, Spread=reroute_10).props(width=200.0)
            for_each = g.ForEachGeometryElementZone(geometry=g.Points(count=reroute, radius=0.0).props(hide=True))
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            position_1 = for_each.generated_items.vector(name="Position")
            reroute_12 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_13 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_12, g.Reroute(input=reroute_7.o.output).props(width=19.0), for_each.index)
            sample_index_1 = g.SampleIndex.point.vector(reroute_13, g.Reroute(input=reroute_4.o.output).props(width=19.0), for_each.index)
            mix = g.Mix.vector(0.5, sample_index.o.value.normalize().props(hide=True), sample_index_1.o.value.normalize().props(hide=True)).props(hide=True)
            sp_crown_control_intern_1 = SPCrownControlIntern(**{"End 1": g.SampleIndex.point.vector(reroute_12, position, for_each.index), "End 2": g.SampleIndex.point.vector(reroute_13, position, for_each.index)}, Normal=mix.o.result_vector.normalize().props(hide=True), Ratio=reroute_11, Bias=reroute_9, Spread=reroute_10).props(width=200.0)
            (
                g.Points(count=sp_crown_control_intern.o.point_count, radius=0.0).props(hide=True)
                >> geometry_2.input
            )
            sp_crown_control_intern_1.o.position >> position_1.input
        _sp_crown_control_alt_normal = SPCrownControlALTNormal(Normal=(1.0, 0.0, 0.0), Ratio=reroute_11, Bias=reroute_9, Spread=reroute_10).props(width=200.0)
        reroute_14 = g.Reroute(input=sp_crown_control_intern.o.point_count).props(width=19.0)
        with g.Frame():
            set_position_1 = (
                SPGridMesh(**{"U Count": reroute_14, "V Count": reroute_1}).props(width=200.0)
                >> g.SetPosition(position=g.SampleIndex.point.vector(geometry_2.output, position_1.output, g.Index()))
            )
        with g.Frame("Interpolate in a single direction"):
            reroute_15 = g.Reroute(input=g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
            reroute_17 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sp_bezier_basis_matrix = SPBezierBasisMatrix(**{"t Count": reroute_17, "CP Count": reroute_17, "Use Custom Parameter": False}).props(width=312.83)
            sp_invert_centrosymmetric_matrix = SPInvertCentrosymmetricMatrix(Size=reroute_17, Matrix=sp_bezier_basis_matrix).props(width=313.13, warning_propagation="NONE")
            reroute_18 = g.Reroute(input=reroute_17.o.output).props(width=19.0)
            reroute_19 = g.Reroute(input=reroute_18.o.output).props(width=19.0)
            sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": reroute_16, "V Count": reroute_19}).props(width=159.96, hide=True)
            sp_switch_u_and_v_1 = SPSwitchUAndV(**{"U Count": g.Reroute(input=reroute_18.o.output).props(width=19.0), "V Count": g.Reroute(input=reroute_15.o.output).props(width=19.0)}).props(width=157.57, hide=True)
            evaluate_at_index = g.Position().props(width=100.0, hide=True).o.position.point.at(sp_switch_u_and_v_1.o.index)
            reroute_20 = g.Reroute(input=set_position_1.o.geometry).props(width=19.0)
            sp_evaluate_interpolated_patch_single_direction = SPEvaluateInterpolatedPatchSingleDirection(**{"Sample Grid": reroute_20}, Position=evaluate_at_index, Value=sp_invert_centrosymmetric_matrix, **{"Interpolation Direction Count": reroute_19, "Other Direction Count": reroute_16}).props(width=300.0)
            evaluate_at_index_1 = sp_evaluate_interpolated_patch_single_direction.o.value.point.at(sp_switch_u_and_v.o.index)
            set_position_2 = g.SetPosition(geometry=reroute_20, position=evaluate_at_index_1)
        with g.Frame():
            reroute_21 = g.Reroute(input=geometry).props(width=19.0)
            join_geometry_1 = g.JoinGeometry((set_position_2, g.SeparateGeometry.point(reroute_21, g.NamedAttribute.float("Trim Contour").o.attribute).o.selection))
            (
                SPPassTrough(Geom=join_geometry_1, All=g.Reroute(input=reroute_21.o.output).props(width=19.0)).props(width=248.29)
                >> geometry_1
            )
        _switch = g.MenuSwitch.boolean(direction, {"U": False, "V": True}).o.output.switch.integer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (971.51, -251.18), "Frame.005", (("Geometry", "Group.022", "Meshed"), ("Normal", "Group.013", "Velocity"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (978.21, -608.3), "Frame.005", (("Geometry", "Group.012", "Meshed"), ("Normal", "Group.014", "Velocity"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (789.14, -65.97), "Frame.001", (("Index", "Group.019", "Index"), ("Value", "Position.001", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1402.27, -208.08), "Frame.001", (("Index", "Group.021", "Index"), ("Value", "Group.020", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (193.68, -143.99), "Frame.008", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1924.95, -194.17), "Frame.008", (("Geometry", "Points.001", "Points"), ("Position", "Group.002", "Position"), )),
            "Frame.001": ("NodeFrame", (5858.02, -582.32), None, ()),
            "Frame.003": ("NodeFrame", (5833.59, 102.71), None, ()),
            "Frame.005": ("NodeFrame", (1933.76, -705.71), None, ()),
            "Frame.008": ("NodeFrame", (3583.59, 238.76), None, ()),
            "Frame.009": ("NodeFrame", (7477.94, -119.12), None, ()),
            "Group": ("GeometryNodeGroup", (716.16, -62.06), "Frame.009", (("All", "Reroute.001", "Output"), ("Geom", "Join Geometry", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (344.12, -437.59), None, ()),
            "Group Output": ("NodeGroupOutput", (8771.45, -132.83), None, (("Geometry", "Group", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (1268.64, -16.46), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.002": ("GeometryNodeGroup", (1415.82, -232.3), "Frame.008", (("Bias", "Reroute.008", "Output"), ("End 1", "Sample Index", "Value"), ("End 2", "Sample Index.001", "Value"), ("Normal", "Vector Math.002", "Vector"), ("Ratio", "Reroute.011", "Output"), ("Spread", "Reroute.010", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1239.71, -801.22), "Frame.008", (("Bias", "Reroute.008", "Output"), ("Ratio", "Reroute.011", "Output"), ("Spread", "Reroute.010", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (236.21, -254.25), "Frame.003", (("U Count", "Reroute.020", "Output"), ("V Count", "Reroute.019", "Output"), )),
            "Group.011": ("GeometryNodeGroup", (4826.89, -793.41), None, (("Bias", "Reroute.008", "Output"), ("Ratio", "Reroute.011", "Output"), ("Spread", "Reroute.010", "Output"), )),
            "Group.012": ("GeometryNodeGroup", (609.35, -872.76), "Frame.005", (("Segment CP", "Reroute.023", "Output"), ("Segment Info", "Group.017", "Segment Info"), )),
            "Group.013": ("GeometryNodeGroup", (617.93, -261.83), "Frame.005", (("Control Geom", "Reroute.027", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "Reroute.027", "Output"), ("Segment Info", "Group.016", "Segment Info"), )),
            "Group.014": ("GeometryNodeGroup", (616.62, -564.12), "Frame.005", (("Control Geom", "Reroute.023", "Output"), ("Parameter", "Math", "Value"), ("Parameter Support", "Reroute.023", "Output"), ("Segment Info", "Group.017", "Segment Info"), )),
            "Group.015": ("GeometryNodeGroup", (568.57, -275.88), "Frame.001", (("Matrix", "Group.018", "Value"), ("Size", "Reroute.017", "Output"), )),
            "Group.016": ("GeometryNodeGroup", (316.13, -180.44), "Frame.005", (("Fallback Resolution", "Integer Math.003", "Value"), ("Segment CP", "Reroute.027", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (317.01, -749.13), "Frame.005", (("Fallback Resolution", "Integer Math.003", "Value"), ("Segment CP", "Reroute.023", "Output"), )),
            "Group.018": ("GeometryNodeGroup", (200.35, -242.31), "Frame.001", (("CP Count", "Reroute.017", "Output"), ("t Count", "Reroute.017", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (602.32, -154.54), "Frame.001", (("U Count", "Reroute.015", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (1010.6, -116.55), "Frame.001", (("Interpolation Direction Count", "Reroute.007", "Output"), ("Other Direction Count", "Reroute.013", "Output"), ("Position", "Evaluate at Index", "Value"), ("Sample Grid", "Reroute.016", "Output"), ("Value", "Group.015", "Output"), )),
            "Group.021": ("GeometryNodeGroup", (1143.34, -348.64), "Frame.001", (("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (616.06, -29.99), "Frame.005", (("Segment CP", "Reroute.027", "Output"), ("Segment Info", "Group.016", "Segment Info"), )),
            "Group.024": ("GeometryNodeGroup", (2499.04, -58.97), None, ()),
            "Group.025": ("GeometryNodeGroup", (1550.5, 184.75), None, (("Control Geom", "Separate Geometry", "Inverted"), ("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Group.026": ("GeometryNodeGroup", (1833.84, 332.96), None, (("Su", "Group.025", "Su"), ("Suu", "Group.025", "Suu"), ("Suv", "Group.025", "Suv"), ("Sv", "Group.025", "Sv"), ("Svv", "Group.025", "Svv"), )),
            "Index": ("GeometryNodeInputIndex", (30.4, -189.66), "Frame.003", ()),
            "Index.001": ("GeometryNodeInputIndex", (248.75, -495.06), "Frame.005", ()),
            "Integer Math.003": ("FunctionNodeIntegerMath", (168.54, -556.82), "Frame.005", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (434.15, -32.28), "Frame.009", (("Geometry", "Separate Geometry.001", "Selection"), ("Geometry", "Set Position.001", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (4480.7, 636.06), None, (("Geometry", "Reroute", "Output"), ("Geometry", "Set Position.002", "Geometry"), )),
            "Math": ("ShaderNodeMath", (377.72, -515.56), "Frame.005", (("Value", "Index.001", "Index"), ("Value#1", "Integer Math.003", "Value"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (855.66, -225.55), None, (("Menu", "Group Input", "Direction"), )),
            "Mix": ("ShaderNodeMix", (1071.62, -488.18), "Frame.008", (("A#1", "Vector Math", "Vector"), ("B#1", "Vector Math.001", "Vector"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (719.91, 328.35), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.14, -29.97), "Frame.009", ()),
            "Points": ("GeometryNodePoints", (29.98, -232.72), "Frame.008", (("Count", "Reroute.024", "Output"), )),
            "Points.001": ("GeometryNodePoints", (1695.06, -471.09), "Frame.008", (("Count", "Group.008", "Point Count"), )),
            "Position": ("GeometryNodeInputPosition", (221.69, -371.2), "Frame.008", ()),
            "Position.001": ("GeometryNodeInputPosition", (606.03, -106.32), "Frame.001", ()),
            "Reroute": ("NodeReroute", (4054.88, 617.43), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.001": ("NodeReroute", (651.39, -224.33), "Frame.009", (("Input", "Reroute.009", "Output"), )),
            "Reroute.002": ("NodeReroute", (4060.06, 593.16), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.003": ("NodeReroute", (35.21, -453.55), "Frame.005", (("Input", "Split to Instances", "Instances"), )),
            "Reroute.004": ("NodeReroute", (512.95, -686.18), "Frame.008", (("Input", "Reroute.022", "Output"), )),
            "Reroute.005": ("NodeReroute", (330.31, -172.14), "Frame.001", (("Input", "Reroute.017", "Output"), )),
            "Reroute.006": ("NodeReroute", (324.66, -151.48), "Frame.001", (("Input", "Reroute.018", "Output"), )),
            "Reroute.007": ("NodeReroute", (969.39, -352.97), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.008": ("NodeReroute", (1048.4, -922.34), "Frame.008", (("Input", "Group Input", "Bias"), )),
            "Reroute.009": ("NodeReroute", (115.39, -229.97), "Frame.009", (("Input", "Group Input", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (1048.67, -944.17), "Frame.008", (("Input", "Group Input", "Spread"), )),
            "Reroute.011": ("NodeReroute", (1048.4, -900.64), "Frame.008", (("Input", "Group Input", "Ratio"), )),
            "Reroute.012": ("NodeReroute", (512.95, -579.8), "Frame.008", (("Input", "Reroute.028", "Output"), )),
            "Reroute.013": ("NodeReroute", (969.86, -342.1), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.014": ("NodeReroute", (390.76, -152.33), "Frame.001", (("Input", "Reroute.006", "Output"), )),
            "Reroute.015": ("NodeReroute", (391.69, -167.02), "Frame.001", (("Input", "Reroute.005", "Output"), )),
            "Reroute.016": ("NodeReroute", (967.95, -65.11), "Frame.001", (("Input", "Set Position", "Geometry"), )),
            "Reroute.017": ("NodeReroute", (35.21, -270.94), "Frame.001", (("Input", "Reroute.019", "Output"), )),
            "Reroute.018": ("NodeReroute", (40.44, -239.15), "Frame.001", (("Input", "Reroute.020", "Output"), )),
            "Reroute.019": ("NodeReroute", (5723.75, -765.42), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.020": ("NodeReroute", (5725.31, -731.27), None, (("Input", "Group.008", "Point Count"), )),
            "Reroute.021": ("NodeReroute", (512.95, -650.72), "Frame.008", (("Input", "Reroute.032", "Output"), )),
            "Reroute.022": ("NodeReroute", (1267.36, -421.44), "Frame.005", (("Input", "Capture Attribute.001", "Normal"), )),
            "Reroute.023": ("NodeReroute", (216.44, -737.07), "Frame.005", (("Input", "Reroute.003", "Output"), )),
            "Reroute.024": ("NodeReroute", (2967.84, -232.06), None, ()),
            "Reroute.025": ("NodeReroute", (512.95, -615.26), "Frame.008", (("Input", "Reroute.029", "Output"), )),
            "Reroute.027": ("NodeReroute", (216.44, -358.94), "Frame.005", (("Input", "Reroute.003", "Output"), )),
            "Reroute.028": ("NodeReroute", (1211.99, -361.12), "Frame.005", (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.029": ("NodeReroute", (1230.45, -381.22), "Frame.005", (("Input", "Capture Attribute", "Normal"), )),
            "Reroute.032": ("NodeReroute", (1248.9, -401.33), "Frame.005", (("Input", "Capture Attribute.001", "Geometry"), )),
            "SP - Side Index of Grid Contour": ("GeometryNodeGroup", (1536.75, -88.09), None, (("Vertices U", "Group.001", "U Count"), ("Vertices V", "Group.001", "V Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (890.5, -30.01), "Frame.008", (("Geometry", "Reroute.012", "Output"), ("Index", "For Each Geometry Element Input", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (892.3, -228.25), "Frame.008", (("Geometry", "Reroute.021", "Output"), ("Index", "For Each Geometry Element Input", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (250.07, -30.32), "Frame.003", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (894.79, -434.53), "Frame.008", (("Geometry", "Reroute.012", "Output"), ("Index", "For Each Geometry Element Input", "Index"), ("Value", "Reroute.025", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (896.8, -637.88), "Frame.008", (("Geometry", "Reroute.021", "Output"), ("Index", "For Each Geometry Element Input", "Index"), ("Value", "Reroute.004", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (2146.95, 268.92), None, (("Bundle", "Group.026", "Fundamental Forms"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (938.85, 306.18), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (202.18, -40.25), "Frame.009", (("Geometry", "Reroute.009", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (513.73, -258.47), "Frame.003", (("Geometry", "Group.009", "Mesh"), ("Position", "Sample Index.002", "Value"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (1641.83, -35.97), "Frame.001", (("Geometry", "Reroute.016", "Output"), ("Position", "Evaluate at Index.001", "Value"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (4284.69, 667.78), None, (("Geometry", "Reroute.002", "Output"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (1609.8, -292.41), None, (("Geometry", "Separate Geometry", "Inverted"), ("Group ID", "SP - Side Index of Grid Contour", "Index (Edge Attribute)"), )),
            "Switch": ("GeometryNodeSwitch", (1228.94, -226.84), None, (("Switch", "Menu Switch", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1067.25, -534.73), "Frame.008", (("Vector", "Sample Index.003", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1066.64, -569.64), "Frame.008", (("Vector", "Sample Index.004", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1068.82, -440.01), "Frame.008", (("Vector", "Mix", "Result#1"), )),
        }