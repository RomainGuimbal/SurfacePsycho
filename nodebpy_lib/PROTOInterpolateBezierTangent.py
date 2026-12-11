from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierSegmentTangent import SPInterpolateBezierSegmentTangent
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples


class PROTOInterpolateBezierTangent(CustomGeometryGroup):
    _name = "PROTO interpolate bezier tangent"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.proto_interpolate_bezier_tangent", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        input = tree.inputs.vector("Input", (0.0, 0.0, 0.0), structure_type="SINGLE", force_non_field=True)
        input_1 = tree.inputs.vector("Input", (0.0, 0.0, 0.0), structure_type="SINGLE", force_non_field=True)
        menu = tree.inputs.menu("Menu", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=menu).props(width=19.0)
        reroute_1 = g.Reroute(input=input_1).props(width=19.0)
        reroute_2 = g.Reroute(input=input).props(width=19.0)
        reroute_3 = g.Reroute(input=(geometry >> g.MeshToCurve() >> g.CurveToMesh()).o.mesh).props(width=19.0)
        domain_size = g.DomainSize(reroute_3).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        integer_math = (domain_size.o.point_count - 1).props(hide=True)
        with g.Frame("Parameter"):
            index = g.Index()
            menu_switch = g.MenuSwitch.integer(reroute, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
            sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": reroute_3}, Method=menu_switch.o.output).props(width=285.56)
            switch = (index > integer_math).switch.integer((index > 1).switch.integer(index, index.o.index - 1), index.o.index - 2)
            evaluate_at_index = sp_parametrize_segment_samples.o.t_k.point.at(switch)
        with g.Frame("Viewer"):
            with g.Frame():
                reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                sample_index = g.SampleIndex.point.vector(reroute_3, g.Position())
                reroute_5 = g.Reroute(input=reroute_4.o.output + sample_index).props(width=19.0)
                _linear_gizmo = g.LinearGizmo(value=(reroute_4.o.output.x,), position=reroute_5, direction=(1.0, 0.0, 0.0), color_id="X").props(pin_gizmo=True)
                _linear_gizmo_1 = g.LinearGizmo(value=(reroute_4.o.output.y,), position=reroute_5, direction=(0.0, 1.0, 0.0), color_id="Y").props(pin_gizmo=True)
                mesh_line = g.MeshLine.end_points(2, sample_index, reroute_5)
            with g.Frame():
                reroute_6 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                sample_index_1 = g.SampleIndex.point.vector(reroute_3, g.Position(), integer_math)
                reroute_7 = g.Reroute(input=reroute_6.o.output + sample_index_1).props(width=19.0)
                _linear_gizmo_2 = g.LinearGizmo(value=(reroute_6.o.output.x,), position=reroute_7, direction=(1.0, 0.0, 0.0), color_id="X")
                _linear_gizmo_3 = g.LinearGizmo(value=(reroute_6.o.output.y,), position=reroute_7, direction=(0.0, 1.0, 0.0), color_id="Y")
                mesh_line_1 = g.MeshLine.end_points(2, sample_index_1, reroute_7)
            geometry_to_instance = g.GeometryToInstance(mesh_line, mesh_line_1)
        with g.Frame():
            reroute_8 = g.Reroute(input=integer_math).props(width=19.0)
            reroute_9 = g.Reroute(input=g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output * reroute_8).props(width=19.0)
            reroute_10 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output * reroute_8).props(width=19.0)
        sp_interpolate_bezier_segment_tangent = SPInterpolateBezierSegmentTangent(Geometry=reroute_3, **{"Derivative at 0": reroute_9, "Derivative at 1": reroute_10, "Use Custom Parameter": True}, Parameter=evaluate_at_index, **{"Is Symmetric": sp_parametrize_segment_samples.o.is_symmetric}).props(width=305.84)
        join_geometry = g.JoinGeometry((sp_interpolate_bezier_segment_tangent, geometry_to_instance))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (339.11, -398.02), "Frame", (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (348.65, -224.68), "Frame", (("A", "Index", "Index"), ("B", "Integer Math.020", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-375.42, 123.43), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (218.23, 84.33), None, (("Geometry", "Reroute.003", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (931.08, -469.16), "Frame", (("Index", "Switch.001", "Output"), ("Value", "Group.003", "t_k"), )),
            "Frame": ("NodeFrame", (937.59, 937.51), None, ()),
            "Frame.001": ("NodeFrame", (644.82, -263.08), None, ()),
            "Frame.002": ("NodeFrame", (807.74, 70.41), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -610.98), "Frame.001", ()),
            "Frame.006": ("NodeFrame", (69.88, -36.04), "Frame.001", ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1264.11, -377.64), "Frame.001", (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), )),
            "Group Input": ("NodeGroupInput", (-759.53, -48.04), None, ()),
            "Group Output": ("NodeGroupOutput", (2866.38, -111.61), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (263.59, -55.9), "Frame", (("Method", "Menu Switch.001", "Output"), ("Segment CP", "Reroute.003", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (2223.59, -38.38), None, (("Derivative at 0", "Reroute.009", "Output"), ("Derivative at 1", "Reroute.008", "Output"), ("Geometry", "Reroute.003", "Output"), ("Is Symmetric", "Group.003", "Is Symmetric"), ("Parameter", "Evaluate at Index", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (30.38, -624.03), "Frame", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (337.29, -556.34), "Frame", (("Value", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (336.96, -692.98), "Frame", (("Value", "Index", "Index"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (383.6, 62.4), None, (("Value", "Domain Size", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2664.19, -124.87), None, (("Geometry", "Geometry to Instance", "Instances"), ("Geometry", "Group.004", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (705.81, -40.09), "Frame.005", (("Position", "Reroute.013", "Output"), ("Value", "Separate XYZ", "X"), )),
            "Linear Gizmo.001": ("GeometryNodeGizmoLinear", (698.12, -293.34), "Frame.005", (("Position", "Reroute.013", "Output"), ("Value", "Separate XYZ", "Y"), )),
            "Linear Gizmo.002": ("GeometryNodeGizmoLinear", (667.69, -30.33), "Frame.006", (("Position", "Reroute.014", "Output"), ("Value", "Separate XYZ.001", "X"), )),
            "Linear Gizmo.003": ("GeometryNodeGizmoLinear", (660.0, -283.59), "Frame.006", (("Position", "Reroute.014", "Output"), ("Value", "Separate XYZ.001", "Y"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (65.6, -235.84), "Frame", (("Menu", "Reroute", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (849.93, -150.92), "Frame.006", (("Offset", "Reroute.014", "Output"), ("Start Location", "Sample Index", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (902.18, -127.58), "Frame.005", (("Offset", "Reroute.013", "Output"), ("Start Location", "Sample Index.001", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-554.26, 108.58), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (29.95, -365.68), "Frame.006", ()),
            "Position.001": ("GeometryNodeInputPosition", (29.92, -328.31), "Frame.005", ()),
            "Reroute": ("NodeReroute", (-184.74, -154.77), None, (("Input", "Group Input", "Menu"), )),
            "Reroute.001": ("NodeReroute", (-184.74, -131.31), None, (("Input", "Group Input", "Input#1"), )),
            "Reroute.002": ("NodeReroute", (-184.74, -107.85), None, (("Input", "Group Input", "Input"), )),
            "Reroute.003": ("NodeReroute", (-183.38, -86.08), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.004": ("NodeReroute", (43.95, -112.81), "Frame.002", (("Input", "Integer Math.020", "Value"), )),
            "Reroute.005": ("NodeReroute", (37.01, -192.74), "Frame.002", (("Input", "Reroute.002", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -217.3), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.008": ("NodeReroute", (299.7, -219.43), "Frame.002", (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.009": ("NodeReroute", (302.65, -198.38), "Frame.002", (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.012": ("NodeReroute", (405.46, -192.66), "Frame.005", (("Input", "Reroute.001", "Output"), )),
            "Reroute.013": ("NodeReroute", (629.8, -163.3), "Frame.005", (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.014": ("NodeReroute", (591.68, -153.54), "Frame.006", (("Input", "Vector Math", "Vector"), )),
            "Reroute.015": ("NodeReroute", (367.34, -182.9), "Frame.006", (("Input", "Reroute.002", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (219.11, -202.63), "Frame.006", (("Geometry", "Reroute.003", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (251.61, -226.78), "Frame.005", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.020", "Value"), ("Value", "Position.001", "Position"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (471.25, -238.23), "Frame.005", (("Vector", "Reroute.012", "Output"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (433.13, -228.48), "Frame.006", (("Vector", "Reroute.015", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (530.19, -552.54), "Frame", (("False", "Index", "Index"), ("Switch", "Compare", "Result"), ("True", "Integer Math.001", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (716.87, -624.8), "Frame", (("False", "Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Integer Math.002", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (422.91, -81.98), "Frame.006", (("Vector", "Reroute.015", "Output"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (449.06, -30.21), "Frame.005", (("Vector", "Reroute.012", "Output"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (126.91, -30.3), "Frame.002", (("Scale", "Reroute.004", "Output"), ("Vector", "Reroute.005", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (118.35, -165.59), "Frame.002", (("Scale", "Reroute.004", "Output"), ("Vector", "Reroute.006", "Output"), )),
        }