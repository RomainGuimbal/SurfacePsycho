from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOInterpolateBezierTangent import PROTOInterpolateBezierTangent
from nodebpy_lib.SPBezierBasisMatrix import SPBezierBasisMatrix
from nodebpy_lib.SPEvaluateInterpolatedPatchSingleDirection import SPEvaluateInterpolatedPatchSingleDirection
from nodebpy_lib.SPInterpolateBezierSegmentTangent import SPInterpolateBezierSegmentTangent
from nodebpy_lib.SPInvertCentrosymmetricMatrixList import SPInvertCentrosymmetricMatrixList
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV


class SPInterpolateBezierPatchUniform(CustomGeometryGroup):
    _name = "SP - Interpolate Bezier Patch Uniform"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_interpolate_bezier_patch_uniform", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, min_value=0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_interpolate_bezier_segment_tangent = SPInterpolateBezierSegmentTangent(**{"Derivative at 0": (0.0, 3.8, 0.0), "Derivative at 1": (-2.0, 1.2999997, 0.0), "Use Custom Parameter": True}).props(width=305.84)
        _proto_interpolate_bezier_tangent = PROTOInterpolateBezierTangent().props(width=312.83)
        index = g.Index()
        reroute = g.Reroute(input=v_count).props(width=19.0)
        reroute_1 = g.Reroute(input=u_count).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": reroute_3, "V Count": reroute_2}).props(width=159.96, hide=True)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_switch_u_and_v_1 = SPSwitchUAndV(**{"U Count": reroute_5, "V Count": reroute_4}).props(width=157.57, hide=True)
        reroute_6 = g.Reroute(input=geometry).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        with g.Frame("Skip cond"):
            reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sample_index = g.SampleIndex.point.boolean(reroute_9, g.NamedAttribute.integer("CP_count").o.exists)
        reroute_10 = g.Reroute(input=u_count).props(width=19.0)
        sp_bezier_basis_matrix = SPBezierBasisMatrix(**{"t Count": reroute_10, "CP Count": reroute_10, "Use Custom Parameter": False}).props(width=312.83)
        reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        field_to_list = g.FieldToList(count=(reroute_11.o.output * reroute_11).props(hide=True), items={"Value": sp_bezier_basis_matrix})
        sp_invert_centrosymmetric_matrix_list = SPInvertCentrosymmetricMatrixList(Size=reroute_11, Matrix=field_to_list).props(width=313.13, warning_propagation="NONE")
        sp_evaluate_interpolated_patch_single_direction = SPEvaluateInterpolatedPatchSingleDirection(**{"Sample Grid": reroute_6}, Position=g.Position().props(width=100.0, hide=True), Value=sp_invert_centrosymmetric_matrix_list.o.output[index], **{"Interpolation Direction Count": reroute_4, "Other Direction Count": reroute_5}).props(width=300.0)
        evaluate_at_index = sp_evaluate_interpolated_patch_single_direction.o.value.point.at(sp_switch_u_and_v_1.o.index)
        reroute_12 = g.Reroute(input=v_count).props(width=19.0)
        sp_bezier_basis_matrix_1 = SPBezierBasisMatrix(**{"t Count": reroute_12, "CP Count": reroute_12, "Use Custom Parameter": False}).props(width=312.83)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        field_to_list_1 = g.FieldToList(count=(reroute_13.o.output * reroute_13).props(hide=True), items={"Value": sp_bezier_basis_matrix_1})
        sp_invert_centrosymmetric_matrix_list_1 = SPInvertCentrosymmetricMatrixList(Size=reroute_13, Matrix=field_to_list_1).props(width=313.13, warning_propagation="NONE")
        sp_evaluate_interpolated_patch_single_direction_1 = SPEvaluateInterpolatedPatchSingleDirection(**{"Sample Grid": reroute_7}, Position=evaluate_at_index, Value=sp_invert_centrosymmetric_matrix_list_1.o.output[index], **{"Interpolation Direction Count": reroute_2, "Other Direction Count": reroute_3}).props(width=300.0)
        evaluate_at_index_1 = sp_evaluate_interpolated_patch_single_direction_1.o.value.point.at(sp_switch_u_and_v.o.index)
        (
            sample_index.o.value.switch.geometry(g.SetPosition(geometry=reroute_8, position=evaluate_at_index_1), reroute_9)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-306.91, 54.85), None, (("Index", "Group.019", "Index"), ("Value", "Group.014", "Value"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (306.22, -87.26), None, (("Index", "Group.021", "Index"), ("Value", "Group.020", "Value"), )),
            "Field to List": ("GeometryNodeFieldToList", (-1654.32, -291.91), None, (("Count", "Integer Math", "Value"), ("Value", "Group.018", "Value"), )),
            "Field to List.001": ("GeometryNodeFieldToList", (-1674.33, -42.11), None, (("Count", "Integer Math.001", "Value"), ("Value", "Group.013", "Value"), )),
            "Frame.002": ("NodeFrame", (326.12, 567.56), None, ()),
            "Get List Item": ("GeometryNodeListGetItem", (-1137.55, -199.96), None, (("Index", "Index.001", "Index"), ("List", "Group.022", "Output"), )),
            "Get List Item.001": ("GeometryNodeListGetItem", (-1124.3, 49.84), None, (("Index", "Index.001", "Index"), ("List", "Group.023", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2478.02, 320.2), None, ()),
            "Group Output": ("NodeGroupOutput", (1162.23, 220.69), None, (("Geometry", "Switch", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (-1434.67, -563.74), None, ()),
            "Group.013": ("GeometryNodeGroup", (-2086.53, -51.65), None, (("CP Count", "Reroute.012", "Output"), ("t Count", "Reroute.012", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (-647.33, 162.21), None, (("Interpolation Direction Count", "Reroute.005", "Output"), ("Other Direction Count", "Reroute.006", "Output"), ("Position", "Position.001", "Position"), ("Sample Grid", "Reroute.010", "Output"), ("Value", "Get List Item.001", "Value"), )),
            "Group.016": ("GeometryNodeGroup", (-1809.68, -504.69), None, ()),
            "Group.018": ("GeometryNodeGroup", (-2084.12, -240.16), None, (("CP Count", "Reroute.013", "Output"), ("t Count", "Reroute.013", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (-630.4, -55.98), None, (("U Count", "Reroute.006", "Output"), ("V Count", "Reroute.005", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (-114.55, -10.87), None, (("Interpolation Direction Count", "Reroute.003", "Output"), ("Other Direction Count", "Reroute.004", "Output"), ("Position", "Evaluate at Index", "Value"), ("Sample Grid", "Reroute.007", "Output"), ("Value", "Get List Item", "Value"), )),
            "Group.021": ("GeometryNodeGroup", (47.29, -227.83), None, (("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "Group.022": ("GeometryNodeGroup", (-1483.31, -183.16), None, (("Matrix", "Field to List", "Value"), ("Size", "Reroute.008", "Output"), )),
            "Group.023": ("GeometryNodeGroup", (-1503.31, 66.63), None, (("Matrix", "Field to List.001", "Value"), ("Size", "Reroute.009", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (-1302.5, -101.16), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1655.48, -259.81), None, (("Value", "Reroute.008", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-1675.67, -10.33), None, (("Value", "Reroute.009", "Output"), ("Value#1", "Reroute.009", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.33, -36.19), "Frame.002", ()),
            "Position.001": ("GeometryNodeInputPosition", (-822.69, 81.1), None, ()),
            "Reroute": ("NodeReroute", (230.81, -257.79), "Frame.002", (("Input", "Reroute.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (-931.17, -51.32), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.002": ("NodeReroute", (-936.82, -30.66), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.003": ("NodeReroute", (-136.19, -231.47), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (-135.72, -220.61), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.005": ("NodeReroute", (-705.29, -31.51), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.006": ("NodeReroute", (-704.36, -46.2), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (-347.44, 302.01), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.008": ("NodeReroute", (-1693.69, -229.29), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.009": ("NodeReroute", (-1711.4, 15.91), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.010": ("NodeReroute", (-729.87, 301.4), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.011": ("NodeReroute", (246.51, 305.12), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.012": ("NodeReroute", (-2166.38, 91.15), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.013": ("NodeReroute", (-2212.21, 52.57), None, (("Input", "Group Input", "V Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (293.86, -57.96), "Frame.002", (("Geometry", "Reroute", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (545.78, 84.85), None, (("Geometry", "Reroute.011", "Output"), ("Position", "Evaluate at Index.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (900.13, 168.87), None, (("False", "Set Position.001", "Geometry"), ("Switch", "Sample Index.004", "Value"), ("True", "Reroute", "Output"), )),
        }