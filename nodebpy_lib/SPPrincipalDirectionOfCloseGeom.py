from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPFundamentalFormCoefficientsNURBSPatch import SPFundamentalFormCoefficientsNURBSPatch
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.SPPrincipalCurvaturesFromFundamentalForms import SPPrincipalCurvaturesFromFundamentalForms


class SPPrincipalDirectionOfCloseGeom(CustomGeometryGroup):
    _name = "SP - Principal Direction of Close Geom"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_principal_direction_of_close_geom", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        meshed_uv = tree.inputs.geometry("Meshed UV")
        meshed_3d = tree.inputs.geometry("Meshed 3D")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        flipped_normal = tree.inputs.boolean("Flipped Normal", False, structure_type="SINGLE", force_non_field=True)
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        type = tree.inputs.integer("Type", 0, min_value=0, max_value=6)
        edge = tree.outputs.geometry("Edge")
        normal = tree.outputs.vector("Normal")
        max_principal_direction = tree.outputs.vector("Max Principal Direction")
        min_principal_direction = tree.outputs.vector("Min Principal Direction")
        max_curvature = tree.outputs.float("Max Curvature")
        min_curvature = tree.outputs.float("Min Curvature")
        fundamental_forms = tree.outputs.bundle("Fundamental Forms")

        reroute = g.Reroute(input=meshed_uv).props(width=19.0)
        reroute_1 = g.Reroute(input=flipped_normal).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        sp_fundamental_form_coefficients_nurbs_patch = SPFundamentalFormCoefficientsNURBSPatch(**{"Geom Info": geom_info, "Knot U": knot_u, "Knot V": knot_v, "UV Evaluation Points": reroute, "Flipped Normal": reroute_2, "Max U": max_u, "Max V": max_v}).props(width=320.82)
        sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_fundamental_form_coefficients_nurbs_patch.o.su, Suu=sp_fundamental_form_coefficients_nurbs_patch.o.suu, Suv=sp_fundamental_form_coefficients_nurbs_patch.o.suv, Svv=sp_fundamental_form_coefficients_nurbs_patch.o.svv, Sv=sp_fundamental_form_coefficients_nurbs_patch.o.sv).props(width=268.62)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Mesh": reroute}).props(width=244.78)
        sp_fundamental_forms_from_derivatives_1 = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv, **{"Flipped Normal": reroute_2}).props(width=268.62)
        index_switch = g.IndexSwitch.bundle(type, (None, None, None, None, None, sp_fundamental_forms_from_derivatives_1.o.fundamental_forms, sp_fundamental_forms_from_derivatives.o.fundamental_forms))
        sp_principal_curvatures_from_fundamental_forms = SPPrincipalCurvaturesFromFundamentalForms(**{"Fundamental Forms": index_switch}).props(width=340.72)
        reroute_3 = g.Reroute(input=sp_principal_curvatures_from_fundamental_forms.o.normal).props(width=19.0)
        (
            reroute_1.o.output.switch.vector(reroute_3, ((0.0, 0.0, 0.0) - reroute_3).props(hide=True))
            >> normal
        )

        meshed_3d >> edge
        (
            sp_principal_curvatures_from_fundamental_forms.o.max_principal_direction
            >> max_principal_direction
        )
        (
            sp_principal_curvatures_from_fundamental_forms.o.min_principal_direction
            >> min_principal_direction
        )
        sp_principal_curvatures_from_fundamental_forms.o.max_curvature >> max_curvature
        sp_principal_curvatures_from_fundamental_forms.o.min_curvature >> min_curvature
        index_switch >> fundamental_forms

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (152.62, -557.68), None, (("Flipped Normal", "Reroute.003", "Output"), ("Geom Info", "Group Input", "Geom Info"), ("Knot U", "Group Input", "Knot U"), ("Knot V", "Group Input", "Knot V"), ("Max U", "Group Input", "Max U"), ("Max V", "Group Input", "Max V"), ("UV Evaluation Points", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-801.62, 62.62), None, ()),
            "Group Output": ("NodeGroupOutput", (2537.45, 122.3), None, (("Edge", "Group Input", "Meshed 3D"), ("Fundamental Forms", "Index Switch", "Output"), ("Max Curvature", "Group.004", "Max Curvature"), ("Max Principal Direction", "Group.004", "Max Principal Direction"), ("Min Curvature", "Group.004", "Min Curvature"), ("Min Principal Direction", "Group.004", "Min Principal Direction"), ("Normal", "Switch.001", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (1430.08, -130.06), None, (("Fundamental Forms", "Index Switch", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (202.09, -141.68), None, (("Control Geom", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Mesh", "Reroute", "Output"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.017": ("GeometryNodeGroup", (530.44, -66.51), None, (("Flipped Normal", "Reroute.003", "Output"), ("Su", "Group.015", "Su"), ("Suu", "Group.015", "Suu"), ("Suv", "Group.015", "Suv"), ("Sv", "Group.015", "Sv"), ("Svv", "Group.015", "Svv"), )),
            "Group.018": ("GeometryNodeGroup", (535.97, -556.11), None, (("Su", "Group", "Su"), ("Suu", "Group", "Suu"), ("Suv", "Group", "Suv"), ("Sv", "Group", "Sv"), ("Svv", "Group", "Svv"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1125.6, -36.36), None, (("5", "Group.017", "Fundamental Forms"), ("6", "Group.018", "Fundamental Forms"), ("Index", "Group Input", "Type"), )),
            "Reroute": ("NodeReroute", (68.04, -483.94), None, (("Input", "Group Input", "Meshed UV"), )),
            "Reroute.001": ("NodeReroute", (1852.31, -29.48), None, (("Input", "Group.004", "Normal"), )),
            "Reroute.002": ("NodeReroute", (-244.2, -68.81), None, (("Input", "Group Input", "Flipped Normal"), )),
            "Reroute.003": ("NodeReroute", (-32.55, -502.55), None, (("Input", "Reroute.002", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-18.0, -157.38), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Switch.001": ("GeometryNodeSwitch", (2041.41, 76.93), None, (("False", "Reroute.001", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1870.79, -55.06), None, (("Vector#1", "Reroute.001", "Output"), )),
        }