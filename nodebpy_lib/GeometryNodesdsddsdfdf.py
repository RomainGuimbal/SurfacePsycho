from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class GeometryNodesdsddsdfdf(CustomGeometryGroup):
    _name = "Geometry Nodesdsddsdfdf"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.geometry_nodes_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        vertices_x = tree.inputs.integer("Vertices X", 32, description="Number of vertices in the X direction", min_value=2, max_value=1000)
        menu = tree.inputs.menu("Menu", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_grid_mesh = SPGridMesh(**{"U Count": vertices_x, "V Count": vertices_x}).props(width=234.19)
        reroute = g.Reroute(input=geometry).props(width=19.0)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": geometry})
        reroute_1 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": reroute, "U Count": reroute_1, "V Count": reroute_2, "UV Mesh": sp_grid_mesh}).props(width=250.83)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": reroute, "U Count": reroute_1, "V Count": reroute_2, "UV Space Geometry": sp_grid_mesh}).props(width=224.88)
        menu_switch = g.MenuSwitch.vector(menu, {"Su": sp_bezier_patch_derivatives.o.su, "Suu": sp_bezier_patch_derivatives.o.suu, "Suv": sp_bezier_patch_derivatives.o.suv, "Svv": sp_bezier_patch_derivatives.o.svv, "Sv": sp_bezier_patch_derivatives.o.sv})
        extrude_mesh = g.ExtrudeMesh.vertices(sp_evaluate_bezier_patch_loop, offset=menu_switch.o.output, offset_scale=0.2)
        set_position = g.SetPosition(geometry=sp_evaluate_bezier_patch_loop, position=sp_bezier_patch_derivatives.o.su)
        set_position_1 = g.SetPosition(geometry=sp_evaluate_bezier_patch_loop, position=sp_bezier_patch_derivatives.o.sv)
        set_position_2 = g.SetPosition(geometry=sp_evaluate_bezier_patch_loop, position=sp_bezier_patch_derivatives.o.suu)
        _join_geometry = g.JoinGeometry((sp_evaluate_bezier_patch_loop, set_position, set_position_1, set_position_2))
        _set_position_3 = g.SetPosition(geometry=sp_evaluate_bezier_patch_loop, position=sp_bezier_patch_derivatives.o.suv)
        viewer = g.Viewer()
        viewer.items.geometry(extrude_mesh.o.mesh, "Geometry")
        viewer.items.float(name="Value")

        extrude_mesh >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (733.37, 70.39), None, (("Mesh", "Group.019", "Geometry"), ("Offset", "Menu Switch", "Output"), )),
            "Group": ("GeometryNodeGroup", (14.31, -294.4), None, (("Control Geom", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Mesh", "Group.002", "Mesh"), ("V Count", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-634.7, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1065.62, -43.46), None, (("Geometry", "Extrude Mesh", "Mesh"), )),
            "Group.002": ("GeometryNodeGroup", (-388.74, -317.3), None, (("U Count", "Group Input", "Vertices X"), ("V Count", "Group Input", "Vertices X"), )),
            "Group.019": ("GeometryNodeGroup", (32.15, -68.68), None, (("Control Grid", "Reroute.002", "Output"), ("U Count", "Reroute.001", "Output"), ("UV Space Geometry", "Group.002", "Mesh"), ("V Count", "Reroute.004", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (767.38, -152.82), None, (("Geometry", "Group.019", "Geometry"), ("Geometry", "Set Position.001", "Geometry"), ("Geometry", "Set Position.002", "Geometry"), ("Geometry", "Set Position.003", "Geometry"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (397.35, 114.81), None, (("Menu", "Group Input", "Menu"), ("Su", "Group", "Su"), ("Suu", "Group", "Suu"), ("Suv", "Group", "Suv"), ("Sv", "Group", "Sv"), ("Svv", "Group", "Svv"), )),
            "Reroute.001": ("NodeReroute", (-195.17, -179.89), None, (("Input", "SP - Retrieve Grid Size", "U Count"), )),
            "Reroute.002": ("NodeReroute", (-191.28, -157.04), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (-199.37, -202.79), None, (("Input", "SP - Retrieve Grid Size", "V Count"), )),
            "SP - Retrieve Grid Size": ("GeometryNodeGroup", (-392.09, -146.94), None, (("Mesh Grid", "Group Input", "Geometry"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (388.57, -171.82), None, (("Geometry", "Group.019", "Geometry"), ("Position", "Group", "Su"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (388.57, -365.99), None, (("Geometry", "Group.019", "Geometry"), ("Position", "Group", "Sv"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (388.57, -560.17), None, (("Geometry", "Group.019", "Geometry"), ("Position", "Group", "Suu"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (388.57, -754.35), None, (("Geometry", "Group.019", "Geometry"), ("Position", "Group", "Suv"), )),
            "Viewer": ("GeometryNodeViewer", (895.97, 150.88), None, (("Geometry", "Extrude Mesh", "Mesh"), )),
        }