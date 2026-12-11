from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierPatchDerivatives import SPBezierPatchDerivatives
from nodebpy_lib.SPBezierPatchPartialDerivativeCP import SPBezierPatchPartialDerivativeCP
from nodebpy_lib.SPEvaluateBezierPatch import SPEvaluateBezierPatch
from nodebpy_lib.SPFundamentalFormsFromDerivatives import SPFundamentalFormsFromDerivatives
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPDisplaceBezierPatchControlGrid(CustomGeometryGroup):
    _name = "SP - Displace Bezier Patch Control Grid"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_displace_bezier_patch_control_grid", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance = tree.inputs.float("Distance", 1.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        direction = tree.inputs.menu("Direction", "Normal", expanded=True, optional_label=True)
        custom = tree.inputs.vector("Custom", (0.0, 0.0, 1.0), description="Becomes the output value if it is chosen by the menu input")
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=g.Reroute(input=distance).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=geometry).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.25)
        with g.Frame():
            sp_bezier_patch_partial_derivative_cp = SPBezierPatchPartialDerivativeCP(**{"Control Geom": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=244.78)
            vector_math = sp_bezier_patch_partial_derivative_cp.o.partial_derivative_u_cp.cross(sp_bezier_patch_partial_derivative_cp.o.partial_derivative_v_cp)
        with g.Frame():
            with g.Frame("Sample Midpoint and its normal"):
                points_to_vertices = g.PointsToVertices(g.Points(position=(0.5, 0.5, 0.0), radius=0.1))
                position = g.Position()
                reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                reroute_3 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
                reroute_4 = g.Reroute(input=sp_retrieve_grid_size.o.v_count).props(width=19.0)
                sample_index = (
                    SPEvaluateBezierPatch(**{"Control Grid": reroute_2, "U Count": reroute_3, "V Count": reroute_4, "UV Mesh": points_to_vertices}).props(width=180.0)
                    >> g.SampleIndex.point.vector(value=position)
                )
                sample_index_1 = (
                    SPEvaluateBezierPatch(**{"Control Grid": g.SetPosition(geometry=reroute_2, position=vector_math).props(hide=True), "U Count": reroute_3, "V Count": reroute_4, "UV Mesh": points_to_vertices}).props(width=180.0)
                    >> g.SampleIndex.point.vector(value=position)
                )
            reroute_5 = g.Reroute(input=reroute.o.output).props(width=19.0)
            _linear_gizmo = g.LinearGizmo(value=(reroute_5,), position=sample_index.o.value + sample_index_1.o.value.normalize() * reroute_5, direction=sample_index_1)
        sp_bezier_patch_derivatives = SPBezierPatchDerivatives(**{"Control Geom": separate_geometry.o.inverted, "U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=244.78)
        sp_fundamental_forms_from_derivatives = SPFundamentalFormsFromDerivatives(Su=sp_bezier_patch_derivatives.o.su, Suu=sp_bezier_patch_derivatives.o.suu, Suv=sp_bezier_patch_derivatives.o.suv, Svv=sp_bezier_patch_derivatives.o.svv, Sv=sp_bezier_patch_derivatives.o.sv).props(width=268.62)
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
        vector_math_1 = g.MenuSwitch.vector(direction, {"Normal": vector_math, "Custom": custom}).o.output.normalize().props(hide=True)
        set_position = (g.Reroute(input=separate_geometry.o.inverted).props(width=19.0) >> g.SetPosition(offset=vector_math_1 * reroute)).props(hide_inputs=["Selection", "Position"])
        join_geometry = g.JoinGeometry((set_position, separate_geometry.o.selection))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (202.42, -731.12), None, ()),
            "Frame.001": ("NodeFrame", (-588.18, -57.18), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -43.04), "Frame", ()),
            "Group": ("GeometryNodeGroup", (-945.21, -486.44), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group Input": ("NodeGroupInput", (-1641.34, -270.41), None, ()),
            "Group Output": ("NodeGroupOutput", (1217.43, 14.89), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.012": ("GeometryNodeGroup", (30.33, -30.39), "Frame.001", (("Control Geom", "Separate Geometry", "Inverted"), ("U Count", "Group", "U Count"), ("V Count", "Group", "V Count"), )),
            "Group.013": ("GeometryNodeGroup", (406.95, -94.65), "Frame.002", (("Control Grid", "Reroute.001", "Output"), ("U Count", "Reroute.002", "Output"), ("UV Mesh", "Points to Vertices", "Mesh"), ("V Count", "Reroute.006", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (400.9, -362.43), "Frame.002", (("Control Grid", "Set Position.001", "Geometry"), ("U Count", "Reroute.002", "Output"), ("UV Mesh", "Points to Vertices", "Mesh"), ("V Count", "Reroute.006", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (-538.79, 329.18), None, (("Control Geom", "Separate Geometry", "Inverted"), ("U Count", "Group", "U Count"), ("V Count", "Group", "V Count"), )),
            "Group.017": ("GeometryNodeGroup", (-255.45, 477.39), None, (("Su", "Group.015", "Su"), ("Suu", "Group.015", "Suu"), ("Suv", "Group.015", "Suv"), ("Sv", "Group.015", "Sv"), ("Svv", "Group.015", "Svv"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1021.45, 54.87), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Set Position", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (1372.27, -30.33), "Frame", (("Direction", "Sample Index.001", "Value"), ("Position", "Vector Math.001", "Vector"), ("Value", "Reroute.004", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (47.99, -270.72), None, (("Custom", "Group Input", "Custom"), ("Menu", "Group Input", "Direction"), ("Normal", "Vector Math.004", "Vector"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1421.03, 114.13), None, ()),
            "Points": ("GeometryNodePoints", (48.03, -443.2), "Frame.002", ()),
            "Points to Vertices": ("GeometryNodePointsToVertices", (218.29, -474.86), "Frame.002", (("Points", "Points", "Points"), )),
            "Position": ("GeometryNodeInputPosition", (480.33, -271.99), "Frame.002", ()),
            "Reroute": ("NodeReroute", (54.17, -833.5), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.06), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (87.48, -307.32), "Frame.002", (("Input", "Group", "U Count"), )),
            "Reroute.003": ("NodeReroute", (-926.33, -811.52), None, (("Input", "Group Input", "Distance"), )),
            "Reroute.004": ("NodeReroute", (940.19, -127.1), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (-917.55, -795.36), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (79.32, -326.86), "Frame.002", (("Input", "Group", "V Count"), )),
            "Reroute.007": ("NodeReroute", (683.34, 3.54), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (648.57, -44.37), "Frame.002", (("Geometry", "Group.013", "3D Mesh"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (642.82, -277.09), "Frame.002", (("Geometry", "Group.014", "3D Mesh"), ("Value", "Position", "Position"), )),
            "Separate Bundle": ("NodeSeparateBundle", (57.65, 413.35), None, (("Bundle", "Group.017", "Fundamental Forms"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1202.09, 91.96), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (798.55, 108.12), None, (("Geometry", "Reroute.007", "Output"), ("Offset", "Vector Math", "Vector"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (101.42, -197.48), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Position", "Vector Math.004", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (410.89, -340.3), None, (("Scale", "Reroute", "Output"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1212.59, -219.05), "Frame", (("Vector", "Sample Index", "Value"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1034.84, -333.63), "Frame", (("Scale", "Reroute.004", "Output"), ("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (867.08, -372.05), "Frame", (("Vector", "Sample Index.001", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (311.07, -77.99), "Frame.001", (("Vector", "Group.012", "Partial Derivative U CP"), ("Vector#1", "Group.012", "Partial Derivative V CP"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (222.73, -313.95), None, (("Vector", "Menu Switch", "Output"), )),
        }