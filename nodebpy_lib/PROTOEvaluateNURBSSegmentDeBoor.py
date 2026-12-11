from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineBasis import SPBSplineBasis
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPPrepareNURBSCurveEval import SPPrepareNURBSCurveEval
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class PROTOEvaluateNURBSSegmentDeBoor(CustomGeometryGroup):
    _name = "PROTO Evaluate NURBS Segment deBoor"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_nurbs_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        resolution = tree.inputs.integer("Resolution", 0)
        degree = tree.inputs.integer("Degree", 1, min_value=1)
        knot = tree.inputs.float("Knot", 1.0)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0)
        min_parameter = tree.inputs.float("Min Parameter", 0.0)
        max_parameter = tree.inputs.float("Max Parameter", 0.0)
        geometry = tree.outputs.geometry("Geometry")

        sp_prepare_nurbs_curve_eval = SPPrepareNURBSCurveEval(**{"Control Geom": control_geom}, Resolution=resolution, Degree=degree, Clamped=clamped, Cyclic=cyclic, **{"Use Custom t": use_custom_t, "Custom t": custom_t, "Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=242.65)
        sp_b_spline_basis = SPBSplineBasis(Degree=degree, **{"CP Count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "t Count": sp_prepare_nurbs_curve_eval.o.t_count}, t=sp_prepare_nurbs_curve_eval.o.t, Knot=knot, **{"Max Parameter": max_parameter}).props(width=224.31)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            boolean_math = (g.Compare.float.not_equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result & named_attribute.o.exists).props(hide=True)
            sample_index = g.SampleIndex.point.float(control_geom, boolean_math.switch.float(1.0, named_attribute.o.attribute), sp_prepare_nurbs_curve_eval.o.cp_index)
        with g.Frame("structure"):
            _reroute = g.Reroute().props(label="UV Point 1", width=19.0)
            _reroute_1 = g.Reroute().props(label="UV Point 2", width=19.0)
            _reroute_2 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_3 = g.Reroute().props(label="Cp1", width=19.0)
            _reroute_4 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_5 = g.Reroute().props(label="Cp2", width=19.0)
            _reroute_6 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_7 = g.Reroute().props(label="Cp3", width=19.0)
            _reroute_8 = g.Reroute().props(width=19.0)
        reroute_9 = g.Reroute(input=sp_prepare_nurbs_curve_eval.o.virtual_cp_count).props(width=19.0)
        points = g.Points((reroute_9.o.output * sp_prepare_nurbs_curve_eval.o.t_count).props(hide=True)).props(hide=True)
        _sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": g.Reroute(input=sp_prepare_nurbs_curve_eval.o.t_count).props(width=19.0), "n (col count)": g.Reroute(input=sp_prepare_nurbs_curve_eval.o.virtual_cp_count).props(width=19.0)}, Matrix=sp_b_spline_basis).props(width=216.17)
        (
            SPEvaluateNURBS(**{"Control Geom": g.Reroute(input=control_geom).props(width=19.0), "CP Count": reroute_9, "CP Index": sp_prepare_nurbs_curve_eval.o.cp_index, "t Index": sp_prepare_nurbs_curve_eval.o.t_index, "Parametric Space Geom": sp_prepare_nurbs_curve_eval.o.parametric_space_support, "Basis support": points}, Basis=(sp_b_spline_basis.o.matrix_t_count_cp_count * sample_index).props(hide=True)).props(width=300.27)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (209.09, -76.09), "Frame.002", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Named Attribute", "Exists"), )),
            "Compare.001": ("FunctionNodeCompare", (35.87, -83.25), "Frame.002", (("A", "Named Attribute", "Attribute"), )),
            "Frame.001": ("NodeFrame", (-680.12, -307.69), None, ()),
            "Frame.002": ("NodeFrame", (-492.88, -221.26), None, ()),
            "Group": ("GeometryNodeGroup", (546.27, -16.31), None, (("Matrix", "Group.005", "Matrix (t_count*CP_count)"), ("m (row count)", "Reroute.031", "Output"), ("n (col count)", "Reroute.030", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1265.08, 48.3), None, ()),
            "Group Output": ("NodeGroupOutput", (1047.05, 380.78), None, (("Geometry", "Group.002", "Evaluated Geom"), )),
            "Group.002": ("GeometryNodeGroup", (647.68, 402.64), None, (("Basis", "Math", "Value"), ("Basis support", "Points", "Points"), ("CP Count", "Reroute.014", "Output"), ("CP Index", "Group.003", "CP index"), ("Control Geom", "Reroute", "Output"), ("Parametric Space Geom", "Group.003", "Parametric space support"), ("t Index", "Group.003", "t index"), )),
            "Group.003": ("GeometryNodeGroup", (-787.08, 336.57), None, (("Clamped", "Group Input", "Clamped"), ("Control Geom", "Group Input", "Control Geom"), ("Custom t", "Group Input", "Custom t"), ("Cyclic", "Group Input", "Cyclic"), ("Degree", "Group Input", "Degree"), ("Max Parameter", "Group Input", "Max Parameter"), ("Min Parameter", "Group Input", "Min Parameter"), ("Resolution", "Group Input", "Resolution"), ("Use Custom t", "Group Input", "Use Custom t"), )),
            "Group.005": ("GeometryNodeGroup", (-117.23, 103.81), None, (("CP Count", "Group.003", "Virtual CP Count"), ("Degree", "Group Input", "Degree"), ("Knot", "Group Input", "Knot"), ("Max Parameter", "Group Input", "Max Parameter"), ("t", "Group.003", "t"), ("t Count", "Group.003", "t count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (114.33, 215.78), None, (("Value", "Reroute.014", "Output"), ("Value#1", "Group.003", "t count"), )),
            "Math": ("ShaderNodeMath", (286.46, 74.91), None, (("Value", "Group.005", "Matrix (t_count*CP_count)"), ("Value#1", "Sample Index.002", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.12, -121.2), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (282.76, 207.27), None, (("Count", "Integer Math.002", "Value"), )),
            "Reroute": ("NodeReroute", (-810.54, 351.1), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Reroute.014": ("NodeReroute", (67.98, 297.07), None, (("Input", "Group.003", "Virtual CP Count"), )),
            "Reroute.030": ("NodeReroute", (-163.88, -143.64), None, (("Input", "Group.003", "Virtual CP Count"), )),
            "Reroute.031": ("NodeReroute", (-280.95, -123.49), None, (("Input", "Group.003", "t count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (475.05, -36.08), "Frame.002", (("Geometry", "Group Input", "Control Geom"), ("Index", "Group.003", "CP index"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (211.2, -109.76), "Frame.002", (("Switch", "Boolean Math", "Boolean"), ("True", "Named Attribute", "Attribute"), )),
        }