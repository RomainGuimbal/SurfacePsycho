from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitNURBSPatchFromKnotIntern import SPFitNURBSPatchFromKnotIntern
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree


class SPFitNURBSPatchIntern(CustomGeometryGroup):
    _name = "SP - Fit NURBS Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_fit_nurbs_patch_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        samples = tree.inputs.geometry("Samples")
        u_parameter = tree.inputs.float("U Parameter", 0.0)
        v_parameter = tree.inputs.float("V Parameter", 0.0)
        degree_u = tree.inputs.integer("Degree U", 0)
        degree_v = tree.inputs.integer("Degree V", 0)
        u_count = tree.inputs.integer("U Count", 0, structure_type="SINGLE", force_non_field=True)
        v_count = tree.inputs.integer("V Count", 0, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", True)
        clamped_v = tree.inputs.boolean("Clamped V", True)
        periodic_u = tree.inputs.boolean("Periodic U", False)
        periodic_v = tree.inputs.boolean("Periodic V", False)
        pivot = tree.inputs.boolean("Pivot", True, structure_type="SINGLE", force_non_field=True)
        grid = tree.outputs.geometry("Grid")

        with g.Frame("Grid"):
            set_shade_smooth = (
                SPGridMesh(**{"U Count": u_count, "V Count": v_count}).props(width=181.95)
                >> g.SetShadeSmooth.face()
            )
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(set_shade_smooth, "Grid", structure_type="SINGLE")
        combine_bundle.items.integer(degree_u, "Degree U", structure_type="SINGLE")
        combine_bundle.items.integer(degree_v, "Degree V", structure_type="SINGLE")
        combine_bundle.items.integer(u_count, "U Count", structure_type="SINGLE")
        combine_bundle.items.integer(v_count, "V Count", structure_type="SINGLE")
        combine_bundle.items.boolean(clamped_u, "Clamped U", structure_type="SINGLE")
        combine_bundle.items.boolean(clamped_v, "Clamped V", structure_type="SINGLE")
        combine_bundle.items.boolean(periodic_u, "Cyclic U", structure_type="SINGLE")
        combine_bundle.items.boolean(periodic_v, "Cyclic V", structure_type="SINGLE")
        sp_limit_degree = SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}).props(width=152.95)
        sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": sp_limit_degree}).props(width=222.8)
        separate_bundle = g.SeparateBundle(sp_limit_degree)
        grid_1 = separate_bundle.items.geometry("Grid")
        degree_u_1 = separate_bundle.items.integer("Degree U")
        degree_v_1 = separate_bundle.items.integer("Degree V")
        u_count_1 = separate_bundle.items.integer("U Count")
        v_count_1 = separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        (
            SPFitNURBSPatchFromKnotIntern(**{"Control Geom": grid_1.output, "Degree U": degree_u_1.output, "Degree V": degree_v_1.output, "U Count": u_count_1.output, "V Count": v_count_1.output, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v}, Samples=samples, **{"U Parameter": u_parameter, "V Parameter": v_parameter, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}, Pivot=pivot).props(width=300.0)
            >> grid
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle.001": ("NodeCombineBundle", (1036.53, -250.75), None, (("Clamped U", "Group Input", "Clamped U"), ("Clamped V", "Group Input", "Clamped V"), ("Cyclic U", "Group Input", "Periodic U"), ("Cyclic V", "Group Input", "Periodic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Grid", "Set Shade Smooth.001", "Mesh"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Frame": ("NodeFrame", (500.82, 273.74), None, ()),
            "Group Input": ("NodeGroupInput", (103.83, 164.56), None, ()),
            "Group Output": ("NodeGroupOutput", (2347.17, 140.5), None, (("Grid", "Group.002", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1889.19, 137.41), None, (("Control Geom", "Separate Bundle", "Grid"), ("Degree U", "Separate Bundle", "Degree U"), ("Degree V", "Separate Bundle", "Degree V"), ("Knot U", "Group.007", "Knot U"), ("Knot V", "Group.007", "Knot V"), ("Max U", "Group.007", "Max U"), ("Max V", "Group.007", "Max V"), ("Pivot", "Group Input", "Pivot"), ("Samples", "Group Input", "Samples"), ("U Count", "Separate Bundle", "U Count"), ("U Parameter", "Group Input", "U Parameter"), ("V Count", "Separate Bundle", "V Count"), ("V Parameter", "Group Input", "V Parameter"), )),
            "Group.007": ("GeometryNodeGroup", (1519.42, -181.97), None, (("Geom Info", "Group.008", "Geom Info"), )),
            "Group.008": ("GeometryNodeGroup", (1258.13, -298.32), None, (("Geom Info", "Combine Bundle.001", "Bundle"), )),
            "Group.009": ("GeometryNodeGroup", (30.37, -35.82), "Frame", (("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1535.72, 255.81), None, (("Bundle", "Group.008", "Geom Info"), )),
            "Set Shade Smooth.001": ("GeometryNodeSetShadeSmooth", (267.23, -38.7), "Frame", (("Mesh", "Group.009", "Mesh"), )),
        }