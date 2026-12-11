from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBSplineDerivativesBasisUpTo5th import SPBSplineDerivativesBasisUpTo5th
from nodebpy_lib.SPPrepareNURBSCurveEval import SPPrepareNURBSCurveEval


class SPNURBSDerivativesBasisUpTo5th(CustomGeometryGroup):
    _name = "SP - NURBS Derivatives Basis [Up to 5th]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_nurbs_derivatives_basis_up_to_5th_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        degree = tree.inputs.integer("Degree", 0)
        knot = tree.inputs.float("Knot", 0.0)
        resolution = tree.inputs.integer("Resolution", 0)
        clamped = tree.inputs.boolean("Clamped", False, structure_type="SINGLE", force_non_field=True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t = tree.inputs.float("Custom t", 0.0)
        min_parameter = tree.inputs.float("Min Parameter", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_parameter = tree.inputs.float("Max Parameter", 1.0, min_value=-10_000.0, max_value=10_000.0)
        cp_1 = tree.outputs.geometry("CP")
        cp_count = tree.outputs.integer("CP Count")
        cp_index = tree.outputs.integer("CP Index")
        t_index = tree.outputs.integer("t Index")
        parametric_space_support = tree.outputs.geometry("Parametric space support")
        basis_support = tree.outputs.geometry("Basis support")
        n = tree.outputs.float("N")
        n_1 = tree.outputs.float("N'")
        n_2 = tree.outputs.float("N''")
        n_3 = tree.outputs.float("N'''")
        n_4 = tree.outputs.float("N''''")

        sp_prepare_nurbs_curve_eval = SPPrepareNURBSCurveEval(**{"Control Geom": cp}, Resolution=resolution, Degree=degree, Clamped=clamped, Cyclic=cyclic, **{"Use Custom t": use_custom_t, "Custom t": custom_t, "Min Parameter": min_parameter, "Max Parameter": max_parameter}).props(width=242.65)
        sp_b_spline_derivatives_basis_up_to_5th = SPBSplineDerivativesBasisUpTo5th(Degree=degree, **{"CP Count": sp_prepare_nurbs_curve_eval.o.virtual_cp_count, "t Count": sp_prepare_nurbs_curve_eval.o.t_count}, t=sp_prepare_nurbs_curve_eval.o.t, Knot=knot, **{"Max Parameter": max_parameter}).props(width=268.85)
        integer_math = (sp_prepare_nurbs_curve_eval.o.virtual_cp_count * sp_prepare_nurbs_curve_eval.o.t_count).props(hide=True)
        with g.Frame("Weights"):
            named_attribute = g.NamedAttribute.float("Weight")
            boolean_math = (g.Compare.float.not_equal(named_attribute.o.attribute, 0.0, 0.0).props(hide=True).o.result & named_attribute.o.exists).props(hide=True)
            sample_index = g.SampleIndex.point.float(cp, boolean_math.switch.float(1.0, named_attribute.o.attribute), sp_prepare_nurbs_curve_eval.o.cp_index)
        points = g.Points(integer_math).props(hide=True)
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
        (sp_b_spline_derivatives_basis_up_to_5th.o.n * sample_index).props(hide=True) >> n_1
        (sp_b_spline_derivatives_basis_up_to_5th.o.n * sample_index).props(hide=True) >> n_2
        (sp_b_spline_derivatives_basis_up_to_5th.o.n * sample_index).props(hide=True) >> n
        (sp_b_spline_derivatives_basis_up_to_5th.o.n * sample_index).props(hide=True) >> n_3
        (sp_b_spline_derivatives_basis_up_to_5th.o.n * sample_index).props(hide=True) >> n_4

        cp >> cp_1
        sp_prepare_nurbs_curve_eval >> cp_count
        sp_prepare_nurbs_curve_eval.o.cp_index >> cp_index
        sp_prepare_nurbs_curve_eval.o.t_index >> t_index
        sp_prepare_nurbs_curve_eval.o.parametric_space_support >> parametric_space_support
        points >> basis_support

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (209.0, -171.69), "Frame.002", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Named Attribute", "Exists"), )),
            "Compare.001": ("FunctionNodeCompare", (35.78, -178.85), "Frame.002", (("A", "Named Attribute", "Attribute"), )),
            "Frame.001": ("NodeFrame", (176.6, 89.28), None, ()),
            "Frame.002": ("NodeFrame", (380.65, 78.39), None, ()),
            "Group Input": ("NodeGroupInput", (-542.6, 601.58), None, ()),
            "Group Output": ("NodeGroupOutput", (1617.31, 588.61), None, (("Basis support", "Points", "Points"), ("CP", "Group Input", "CP"), ("CP Count", "Group.003", "Virtual CP Count"), ("CP Index", "Group.003", "CP index"), ("N", "Math.002", "Value"), ("N'", "Math", "Value"), ("N''", "Math.001", "Value"), ("N'''", "Math.003", "Value"), ("N''''", "Math.004", "Value"), ("Parametric space support", "Group.003", "Parametric space support"), ("t Index", "Group.003", "t index"), )),
            "Group.003": ("GeometryNodeGroup", (-149.29, 577.7), None, (("Clamped", "Group Input", "Clamped"), ("Control Geom", "Group Input", "CP"), ("Custom t", "Group Input", "Custom t"), ("Cyclic", "Group Input", "Cyclic"), ("Degree", "Group Input", "Degree"), ("Max Parameter", "Group Input", "Max Parameter"), ("Min Parameter", "Group Input", "Min Parameter"), ("Resolution", "Group Input", "Resolution"), ("Use Custom t", "Group Input", "Use Custom t"), )),
            "Group.005": ("GeometryNodeGroup", (723.94, 400.72), None, (("CP Count", "Group.003", "Virtual CP Count"), ("Degree", "Group Input", "Degree"), ("Knot", "Group Input", "Knot"), ("Max Parameter", "Group Input", "Max Parameter"), ("t", "Group.003", "t"), ("t Count", "Group.003", "t count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (310.71, 437.54), None, (("Value", "Group.003", "Virtual CP Count"), ("Value#1", "Group.003", "t count"), )),
            "Math": ("ShaderNodeMath", (1119.71, 347.31), None, (("Value", "Group.005", "N'"), ("Value#1", "Sample Index.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1119.71, 310.05), None, (("Value", "Group.005", "N''"), ("Value#1", "Sample Index.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (1119.71, 384.58), None, (("Value", "Group.005", "N"), ("Value#1", "Sample Index.002", "Value"), )),
            "Math.003": ("ShaderNodeMath", (1119.71, 272.78), None, (("Value", "Group.005", "N'''"), ("Value#1", "Sample Index.002", "Value"), )),
            "Math.004": ("ShaderNodeMath", (1119.71, 235.51), None, (("Value", "Group.005", "N''''"), ("Value#1", "Sample Index.002", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (30.03, -216.79), "Frame.002", ()),
            "Points": ("GeometryNodePoints", (476.87, 436.35), None, (("Count", "Integer Math.002", "Value"), )),
            "Reroute.003": ("NodeReroute", (35.21, -81.74), "Frame.001", ()),
            "Reroute.004": ("NodeReroute", (35.21, -238.74), "Frame.001", ()),
            "Reroute.005": ("NodeReroute", (73.13, -112.08), "Frame.001", ()),
            "Reroute.006": ("NodeReroute", (73.13, -262.95), "Frame.001", ()),
            "Reroute.007": ("NodeReroute", (73.13, -146.57), "Frame.001", ()),
            "Reroute.008": ("NodeReroute", (73.13, -297.43), "Frame.001", ()),
            "Reroute.010": ("NodeReroute", (73.13, -184.59), "Frame.001", ()),
            "Reroute.011": ("NodeReroute", (73.13, -330.33), "Frame.001", ()),
            "Reroute.012": ("NodeReroute", (55.01, -41.06), "Frame.001", ()),
            "Sample Index.002": ("GeometryNodeSampleIndex", (436.69, -36.18), "Frame.002", (("Geometry", "Group Input", "CP"), ("Index", "Group.003", "CP index"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (211.11, -205.36), "Frame.002", (("Switch", "Boolean Math", "Boolean"), ("True", "Named Attribute", "Attribute"), )),
        }