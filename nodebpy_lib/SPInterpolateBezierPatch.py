from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolatePatchCustomParam import SPInterpolatePatchCustomParam
from nodebpy_lib.SPParametrizeGridPoints import SPParametrizeGridPoints
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPInterpolateBezierPatch(CustomGeometryGroup):
    _name = "SP - Interpolate Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_interpolation_bezier_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        menu = tree.inputs.menu("Menu", "Chordal", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(menu, {"Uniform": 0, "Chordal": 1, "UV Map": 2})
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted})
        sp_parametrize_grid_points = SPParametrizeGridPoints(Grid=separate_geometry.o.inverted, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=200.0)
        reroute = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=reroute, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=240.0)
        sp_interpolate_patch_custom_param = SPInterpolatePatchCustomParam(Geometry=reroute, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count, "U Parameter": sp_parametrize_grid_points.o.uv.x, "V Parameter": sp_parametrize_grid_points.o.uv.y}).props(width=240.0)
        switch = (menu_switch.o.chordal | menu_switch.o.uv_map).props(hide=True).switch.geometry(sp_interpolate_bezier_patch_uniform, sp_interpolate_patch_custom_param)
        join_geometry = g.JoinGeometry((switch, separate_geometry.o.selection))
        _switch_1 = menu_switch.o.uv_map.switch.float()

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (2380.35, 260.47), None, (("Boolean", "Menu Switch", "Chordal"), ("Boolean#1", "Menu Switch", "UV Map"), )),
            "Group": ("GeometryNodeGroup", (1787.99, -249.0), None, (("Grid", "Separate Geometry.001", "Inverted"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group Input": ("NodeGroupInput", (1047.44, 87.01), None, ()),
            "Group Output": ("NodeGroupOutput", (3080.8, -94.78), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (1508.78, -145.55), None, (("Mesh Grid", "Separate Geometry.001", "Inverted"), )),
            "Group.027": ("GeometryNodeGroup", (2339.62, 138.0), None, (("Geometry", "Reroute.003", "Output"), ("U Count", "Group.003", "U Count"), ("V Count", "Group.003", "V Count"), )),
            "Group.028": ("GeometryNodeGroup", (2337.53, -25.21), None, (("Geometry", "Reroute.003", "Output"), ("U Count", "Group.003", "U Count"), ("U Parameter", "Separate XYZ", "X"), ("V Count", "Group.003", "V Count"), ("V Parameter", "Separate XYZ", "Y"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2902.2, -97.16), None, (("Geometry", "Separate Geometry.001", "Selection"), ("Geometry", "Switch", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1611.94, 402.83), None, (("Menu", "Group Input", "Menu"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1090.98, -214.7), None, ()),
            "Reroute.003": ("NodeReroute", (2189.43, 23.35), None, (("Input", "Separate Geometry.001", "Inverted"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1287.68, -60.06), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (2139.86, -181.57), None, (("Vector", "Group", "UV"), )),
            "Switch": ("GeometryNodeSwitch", (2705.75, 158.47), None, (("False", "Group.027", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group.028", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1963.54, 480.17), None, (("Switch", "Menu Switch", "UV Map"), )),
        }