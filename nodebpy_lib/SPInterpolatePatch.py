from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolateNURBSPatchNonUniform import SPInterpolateNURBSPatchNonUniform
from nodebpy_lib.SPInterpolateNURBSPatchUniform import SPInterpolateNURBSPatchUniform
from nodebpy_lib.SPInterpolatePatchCustomParam import SPInterpolatePatchCustomParam
from nodebpy_lib.SPMoveUVMapToPointDomain import SPMoveUVMapToPointDomain
from nodebpy_lib.SPParametrizeGridPoints import SPParametrizeGridPoints
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree


class SPInterpolatePatch(CustomGeometryGroup):
    _name = "SP - Interpolate Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_interpolate_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        patch_type = tree.inputs.menu("Patch Type", "Bezier", expanded=True, optional_label=True)
        parametrization = tree.inputs.menu("Parametrization", "Uniform", optional_label=True, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 3, min_value=1, max_value=100, structure_type="SINGLE", force_non_field=True)
        clamp_u = tree.inputs.boolean("Clamp U", True, structure_type="SINGLE", force_non_field=True)
        clamp_v = tree.inputs.boolean("Clamp V", True, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chordal": 1, "UV Map": 2})
            boolean_math = (~menu_switch.o.uniform).props(hide=True)
            reroute = g.Reroute(input=geometry).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(reroute, g.NamedAttribute.boolean("Trim Contour").props(width=173.0).o.attribute)
            reroute_1 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
            sp_reorder_grid_index = SPReorderGridIndex(Geometry=SPMoveUVMapToPointDomain(Inverted=separate_geometry.o.inverted).props(width=220.0), **{"Orientation from Mesh": False}).props(width=240.0)
            combine_bundle = g.CombineBundle()
            combine_bundle.items.geometry(sp_reorder_grid_index.o.geometry, "Grid", structure_type="SINGLE")
            combine_bundle.items.integer(degree_u, "Degree U", structure_type="SINGLE")
            combine_bundle.items.integer(degree_v, "Degree V", structure_type="SINGLE")
            combine_bundle.items.integer(sp_reorder_grid_index.o.u_count, "U Count", structure_type="SINGLE")
            combine_bundle.items.integer(sp_reorder_grid_index.o.v_count, "V Count", structure_type="SINGLE")
            combine_bundle.items.boolean(clamp_u, "Clamped U", structure_type="SINGLE")
            combine_bundle.items.boolean(clamp_v, "Clamped V", structure_type="SINGLE")
            combine_bundle.items.boolean(cyclic_u, "Cyclic U", structure_type="SINGLE")
            combine_bundle.items.boolean(cyclic_v, "Cyclic V", structure_type="SINGLE")
            sp_limit_degree = SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}).props(width=152.95)
        reroute_2 = g.Reroute(input=menu_switch.o.uv_map).props(width=19.0)
        reroute_3 = g.Reroute(input=sp_reorder_grid_index.o.u_count).props(width=19.0)
        reroute_4 = g.Reroute(input=sp_reorder_grid_index.o.v_count).props(width=19.0)
        reroute_5 = g.Reroute(input=sp_reorder_grid_index.o.geometry).props(width=19.0)
        with g.Frame("Parametrization"):
            sp_parametrize_grid_points = SPParametrizeGridPoints(Grid=reroute_5, **{"U Count": reroute_3, "V Count": reroute_4}).props(width=200.0)
            sample_index = g.SampleIndex.point.vector(reroute_5, g.NamedAttribute.vector("UVMap").o.attribute, g.Index()).props(hide=True)
            switch = reroute_2.o.output.switch.vector(sp_parametrize_grid_points, sample_index)
        reroute_6 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("Bezier"):
            reroute_7 = g.Reroute(input=boolean_math).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            reroute_10 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=reroute_8, **{"U Count": reroute_10, "V Count": reroute_9}).props(width=240.0)
            sp_interpolate_patch_custom_param = SPInterpolatePatchCustomParam(Geometry=reroute_8, **{"U Count": reroute_10, "V Count": reroute_9, "U Parameter": reroute_6.o.output.x, "V Parameter": reroute_6.o.output.y}).props(width=240.0)
            switch_1 = reroute_7.o.output.switch.geometry(sp_interpolate_bezier_patch_uniform, sp_interpolate_patch_custom_param)
        with g.Frame("NURBS"):
            with g.Frame("Support geom"):
                set_position = (
                    SPGridMesh(**{"U Count": reroute_3, "V Count": reroute_4}).props(width=181.95)
                    >> g.SetPosition(position=reroute_6)
                )
            reroute_11 = g.Reroute(input=sp_limit_degree.o.geom_info).props(width=19.0)
            sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": reroute_11}).props(width=244.41)
            reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            sp_interpolate_nurbs_patch_uniform = SPInterpolateNURBSPatchUniform(**{"Geom Info": reroute_12, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}).props(width=280.0)
            sp_interpolate_nurbs_patch_non_uniform = SPInterpolateNURBSPatchNonUniform(**{"Geom Info": reroute_12, "Knot U": sp_prepare_patch_knots.o.knot_u, "Knot V": sp_prepare_patch_knots.o.knot_v, "UV Mesh": set_position, "Max U": sp_prepare_patch_knots.o.max_u, "Max V": sp_prepare_patch_knots.o.max_v}, Pivot=False).props(width=280.0)
            switch_2 = reroute_7.o.output.switch.geometry(sp_interpolate_nurbs_patch_uniform, sp_interpolate_nurbs_patch_non_uniform)
        menu_switch_1 = g.MenuSwitch.geometry(g.Reroute(input=patch_type).props(width=19.0), {"Bezier": switch_1, "NURBS": switch_2})
        (
            SPPassTrough(Geom=g.JoinGeometry((menu_switch_1, reroute_1)), All=reroute).props(width=223.34)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (429.64, -47.83), "Frame", (("Boolean", "Menu Switch.002", "Uniform"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (1234.6, -452.23), "Frame", (("Clamped U", "Group Input", "Clamp U"), ("Clamped V", "Group Input", "Clamp V"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Grid", "SP - Reorder Grid Index", "Geometry"), ("U Count", "SP - Reorder Grid Index", "U Count"), ("V Count", "SP - Reorder Grid Index", "V Count"), )),
            "Frame": ("NodeFrame", (-572.29, 508.24), None, ()),
            "Frame.001": ("NodeFrame", (1934.04, 589.8), None, ()),
            "Frame.002": ("NodeFrame", (1480.76, -5.26), None, ()),
            "Frame.003": ("NodeFrame", (909.0, 941.86), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -147.71), "Frame.002", ()),
            "Group": ("GeometryNodeGroup", (30.37, -35.82), "Frame.003", (("Grid", "Reroute.011", "Output"), ("U Count", "Reroute.009", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group Input": ("NodeGroupInput", (-880.82, 95.51), None, ()),
            "Group Output": ("NodeGroupOutput", (3922.9, 192.42), None, (("Geometry", "SP - Interpolation NURBS Patch.002", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (988.54, -103.97), "Frame.002", (("Geom Info", "Reroute.022", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), )),
            "Group.002": ("GeometryNodeGroup", (477.45, -181.26), "Frame", (("Inverted", "Separate Geometry.001", "Inverted"), )),
            "Group.003": ("GeometryNodeGroup", (30.2, -35.91), "Frame.005", (("U Count", "Reroute.009", "Output"), ("V Count", "Reroute.010", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (986.41, -308.8), "Frame.002", (("Geom Info", "Reroute.022", "Output"), ("Knot U", "Group.005", "Knot U"), ("Knot V", "Group.005", "Knot V"), ("Max U", "Group.005", "Max U"), ("Max V", "Group.005", "Max V"), ("UV Mesh", "Set Position", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (605.98, -264.81), "Frame.002", (("Geom Info", "Reroute.018", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1409.88, -472.2), "Frame", (("Geom Info", "Combine Bundle.001", "Bundle"), )),
            "Group.027": ("GeometryNodeGroup", (229.25, -54.2), "Frame.001", (("Geometry", "Reroute.003", "Output"), ("U Count", "Reroute.016", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Group.028": ("GeometryNodeGroup", (238.77, -219.25), "Frame.001", (("Geometry", "Reroute.003", "Output"), ("U Count", "Reroute.016", "Output"), ("U Parameter", "Separate XYZ", "X"), ("V Count", "Reroute.014", "Output"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Index": ("GeometryNodeInputIndex", (44.76, -356.24), "Frame.003", ()),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3455.08, 145.03), None, (("Geometry", "Menu Switch", "Output"), ("Geometry", "Reroute.013", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (3266.91, 72.05), None, (("Bezier", "Switch", "Output"), ("Menu", "Reroute.012", "Output"), ("NURBS", "Switch.003", "Output"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (67.58, -30.29), "Frame", (("Menu", "Group Input", "Parametrization"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (46.48, -222.81), "Frame.003", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (30.06, -242.89), "Frame", ()),
            "Reroute.003": ("NodeReroute", (39.33, -196.75), "Frame.001", (("Input", "Reroute.011", "Output"), )),
            "Reroute.009": ("NodeReroute", (789.01, 369.91), None, (("Input", "SP - Reorder Grid Index", "U Count"), )),
            "Reroute.010": ("NodeReroute", (793.39, 352.84), None, (("Input", "SP - Reorder Grid Index", "V Count"), )),
            "Reroute.011": ("NodeReroute", (779.41, 392.25), None, (("Input", "SP - Reorder Grid Index", "Geometry"), )),
            "Reroute.012": ("NodeReroute", (3206.48, 36.88), None, (("Input", "Group Input", "Patch Type"), )),
            "Reroute.013": ("NodeReroute", (503.32, -422.78), "Frame", (("Input", "Separate Geometry.001", "Selection"), )),
            "Reroute.014": ("NodeReroute", (38.7, -235.64), "Frame.001", (("Input", "Reroute.010", "Output"), )),
            "Reroute.015": ("NodeReroute", (184.96, -449.76), "Frame", (("Input", "Group Input", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (35.21, -218.74), "Frame.001", (("Input", "Reroute.009", "Output"), )),
            "Reroute.017": ("NodeReroute", (709.59, 739.67), None, (("Input", "Menu Switch.002", "UV Map"), )),
            "Reroute.018": ("NodeReroute", (566.46, -229.85), "Frame.002", (("Input", "Group.008", "Geom Info"), )),
            "Reroute.021": ("NodeReroute", (85.64, -135.27), "Frame.001", (("Input", "Boolean Math.001", "Boolean"), )),
            "Reroute.022": ("NodeReroute", (902.77, -233.12), "Frame.002", (("Input", "Reroute.018", "Output"), )),
            "Reroute.023": ("NodeReroute", (1463.89, 211.29), None, (("Input", "Switch.002", "Output"), )),
            "SP - Interpolation NURBS Patch.002": ("GeometryNodeGroup", (3673.74, 192.37), None, (("All", "Reroute.015", "Output"), ("Geom", "Join Geometry.001", "Geometry"), )),
            "SP - Reorder Grid Index": ("GeometryNodeGroup", (717.56, -99.34), "Frame", (("Geometry", "Group.002", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (229.42, -278.54), "Frame.003", (("Geometry", "Reroute.011", "Output"), ("Index", "Index", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (260.96, -277.53), "Frame", (("Geometry", "Reroute.015", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (46.95, -368.23), "Frame.001", (("Vector", "Reroute.023", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (286.87, -179.92), "Frame.005", (("Geometry", "Group.003", "Mesh"), ("Position", "Reroute.023", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (515.91, -35.94), "Frame.001", (("False", "Group.027", "Geometry"), ("Switch", "Reroute.021", "Output"), ("True", "Group.028", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (400.56, -117.19), "Frame.003", (("False", "Group", "UV"), ("Switch", "Reroute.017", "Output"), ("True", "Sample Index", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1390.14, -36.04), "Frame.002", (("False", "Group.001", "Geometry"), ("Switch", "Reroute.021", "Output"), ("True", "Group.004", "Geometry"), )),
        }