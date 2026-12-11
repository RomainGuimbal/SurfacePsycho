from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFundamentalFormCoefficientsNURBSPatch import SPFundamentalFormCoefficientsNURBSPatch
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives


class SPSetNURBSPatchNormals(CustomGeometryGroup):
    _name = "SP - Set NURBS Patch Normals"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_set_nurbs_patch_normals", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        flip = tree.inputs.boolean("Flip", False, structure_type="SINGLE", force_non_field=True)
        input = tree.inputs.boolean("Input", False)
        geom_info = tree.inputs.bundle("Geom Info")
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        uv_evaluation_points = tree.inputs.geometry("UV Evaluation Points")
        max_u = tree.inputs.float("Max U", 0.0, min_value=-10_000.0, max_value=10_000.0)
        max_v = tree.inputs.float("Max V", 0.0, min_value=-10_000.0, max_value=10_000.0)
        output = tree.outputs.geometry("Output")

        sp_fundamental_form_coefficients_nurbs_patch = SPFundamentalFormCoefficientsNURBSPatch(**{"Geom Info": geom_info, "Knot U": knot_u, "Knot V": knot_v, "UV Evaluation Points": uv_evaluation_points, "Max U": max_u, "Max V": max_v}).props(width=320.82)
        sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_fundamental_form_coefficients_nurbs_patch.o.su, Suu=sp_fundamental_form_coefficients_nurbs_patch.o.suu, Suv=sp_fundamental_form_coefficients_nurbs_patch.o.suv, Svv=sp_fundamental_form_coefficients_nurbs_patch.o.svv, Sv=sp_fundamental_form_coefficients_nurbs_patch.o.sv).props(width=280.0)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        separate_bundle.items.integer("Degree U")
        separate_bundle.items.integer("Degree V")
        separate_bundle.items.integer("U Count")
        separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        separate_bundle_1 = g.SeparateBundle(sp_fundamental_forms_from_derivatives.o.fundamental_forms)
        separate_bundle_1.items.float("E")
        separate_bundle_1.items.float("F")
        separate_bundle_1.items.float("G")
        separate_bundle_1.items.float("L")
        separate_bundle_1.items.float("M")
        separate_bundle_1.items.float("N")
        normal = separate_bundle_1.items.vector("Normal")
        separate_bundle_1.items.vector("U Derivative")
        separate_bundle_1.items.vector("V Derivative")
        set_shade_smooth = (
            geometry
            >> g.FlipFaces(selection=flip)
            >> g.SetShadeSmooth.face(shade_smooth=grid.output >> g.SampleIndex.point.boolean(value=g.IsFaceSmooth().props(hide=True)))
        )
        reroute = g.Reroute(input=set_shade_smooth.o.mesh).props(width=19.0)
        set_mesh_normal = g.SetMeshNormal.free(reroute, (normal.output * flip.switch.float(1.0, -1.0)).props(hide=True)).props(hide=True)
        (
            input.switch.geometry(reroute, set_mesh_normal).props(width=100.0, hide=True)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Flip Faces": ("GeometryNodeFlipFaces", (-228.66, 167.61), None, (("Mesh", "Group Input", "Geometry"), ("Selection", "Group Input", "Flip"), )),
            "Group": ("GeometryNodeGroup", (-459.58, -414.21), None, (("Geom Info", "Group Input", "Geom Info"), ("Knot U", "Group Input", "Knot U"), ("Knot V", "Group Input", "Knot V"), ("Max U", "Group Input", "Max U"), ("Max V", "Group Input", "Max V"), ("UV Evaluation Points", "Group Input", "UV Evaluation Points"), )),
            "Group Input": ("NodeGroupInput", (-833.11, -94.37), None, ()),
            "Group Output": ("NodeGroupOutput", (852.81, -160.1), None, (("Output", "Switch.002", "Output"), )),
            "Group.934": ("GeometryNodeGroup", (-97.56, -487.27), None, (("Su", "Group", "Su"), ("Suu", "Group", "Suu"), ("Suv", "Group", "Suv"), ("Sv", "Group", "Sv"), ("Svv", "Group", "Svv"), )),
            "Is Shade Smooth": ("GeometryNodeInputShadeSmooth", (-403.36, -33.97), None, ()),
            "Reroute.039": ("NodeReroute", (472.01, -193.58), None, (("Input", "Set Shade Smooth", "Mesh"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-236.62, 54.96), None, (("Geometry", "Separate Bundle", "Grid"), ("Value", "Is Shade Smooth", "Smooth"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-429.0, -79.47), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (202.71, -482.14), None, (("Bundle", "Group.934", "Fundamental Forms"), )),
            "Set Mesh Normal": ("GeometryNodeSetMeshNormal", (493.61, -220.1), None, (("Custom Normal", "Vector Math", "Vector"), ("Mesh", "Reroute.039", "Output"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (4.16, 157.89), None, (("Mesh", "Flip Faces", "Mesh"), ("Shade Smooth", "Sample Index", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (693.03, -185.19), None, (("False", "Reroute.039", "Output"), ("Switch", "Group Input", "Input"), ("True", "Set Mesh Normal", "Mesh"), )),
            "Switch.004": ("GeometryNodeSwitch", (118.32, -260.21), None, (("Switch", "Group Input", "Flip"), )),
            "Vector Math": ("ShaderNodeVectorMath", (446.95, -296.27), None, (("Scale", "Switch.004", "Output"), ("Vector", "Separate Bundle.001", "Normal"), )),
        }