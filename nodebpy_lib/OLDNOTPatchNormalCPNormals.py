from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDBezierSegmentDerivative import OLDBezierSegmentDerivative
from nodebpy_lib.OLDEvaluateBezierPatchLoopOLDUV import OLDEvaluateBezierPatchLoopOLDUV
from nodebpy_lib.OLDNotPatchBezierDerivative import OLDNotPatchBezierDerivative
from nodebpy_lib.OLDPatchBoundComb import OLDPatchBoundComb
from nodebpy_lib.OLDResamplePatch import OLDResamplePatch
from nodebpy_lib.SPChangeDegreeBezierPatchIntern import SPChangeDegreeBezierPatchIntern
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class OLDNOTPatchNormalCPNormals(CustomGeometryGroup):
    _name = "OLD NOT Patch Normal (CP normals)"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_not_patch_normal_cp_normals_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        u_count = tree.inputs.integer("U Count", 4, min_value=0)
        v_count = tree.inputs.integer("V Count", 4, min_value=0)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, default_input="POSITION")
        normal = tree.outputs.vector("Normal")
        tangent_u = tree.outputs.vector("Tangent U")
        tangent_v = tree.outputs.vector("Tangent V")

        for_each = g.ForEachGeometryElementZone()
        for_each.generated_items.geometry(name="Geometry")
        sp_grid_mesh = SPGridMesh(**{"U Count": 16, "V Count": 16, "Max U": 0.0, "Max V": 0.0}).props(width=152.3)
        _old_patch_bound_comb = OLDPatchBoundComb()
        index = g.Index()
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": u_count}, Index=index).props(width=148.63)
        index_1 = g.Index()
        join_geometry = g.JoinGeometry((g.MeshLine(count=2, offset=(0.0, 1.0, 0.0)), g.MeshLine(count=2, offset=(1.0, 0.0, 0.0)), g.MeshLine(2))).props(hide=True)
        repeat_zone = g.RepeatZone(v_count)
        geometry = repeat_zone.items.geometry(control_geom, "Geometry")
        vector = repeat_zone.items.vector(name="Vector")
        math_1 = g.Math.multiply(repeat_zone.iteration, u_count)
        reroute = g.Reroute(input=control_geom).props(width=19.0)
        reroute_1 = g.Reroute(input=v_count).props(label="V Count", width=19.0)
        reroute_2 = g.Reroute(input=u_count).props(label="U count", width=19.0)
        old_not_patch_bezier_derivative = OLDNotPatchBezierDerivative(Input=g.Position(), **{"U Count": reroute_2, "V Count": reroute_1}).props(width=277.14)
        reroute_3 = g.Reroute(input=u_count).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=control_geom).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=u_count).props(width=19.0)
        repeat_zone_1 = g.RepeatZone(reroute_8)
        repeat_zone_1.output.node.inspection_index = 2
        geometry_1 = repeat_zone_1.items.geometry(reroute_5, "Geometry")
        vector_1 = repeat_zone_1.items.vector(name="Vector")
        math_2 = (g.Math.multiply(reroute_8, g.Index()).o.value + repeat_zone_1.iteration).props(hide=True)
        reroute_9 = g.Reroute(input=g.Reroute(input=v_count).props(width=19.0).o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_switch_u_and_v = SPSwitchUAndV(**{"U Count": reroute_4, "V Count": reroute_10}, Index=g.Index()).props(width=165.11)
        evaluate_at_index = g.Position().o.position.point.at(sp_switch_u_and_v.o.index)
        sp_switch_u_and_v_1 = SPSwitchUAndV(**{"U Count": sp_switch_u_and_v.o.u_count, "V Count": sp_switch_u_and_v.o.v_count}, Index=sp_switch_u_and_v.o.index).props(width=165.11)
        old_not_patch_bezier_derivative_1 = OLDNotPatchBezierDerivative(Input=evaluate_at_index, **{"U Count": sp_switch_u_and_v.o.v_count, "V Count": sp_switch_u_and_v.o.u_count}).props(width=277.14)
        _old_not_patch_bezier_derivative_2 = OLDNotPatchBezierDerivative(Input=evaluate_at_index, **{"U Count": sp_switch_u_and_v.o.v_count, "V Count": sp_switch_u_and_v.o.u_count}).props(width=277.14)
        reroute_11 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        _reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_13 = g.Reroute(input=g.Reroute(input=reroute_10.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Partial Derivative V"):
            position_1 = g.Position()
            reroute_14 = g.Reroute(input=(reroute_13.o.output - 1).props(label="Degree")).props(label="U Degree", width=19.0)
            reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
            vector_math = (position_1.o.position.point.at(g.Index().o.index + reroute_13) - position_1).props(label="P_i+1 - P_i")
            reroute_16 = g.Reroute(input=(vector_math * reroute_15).props(label="*n")).props(width=19.0)
        _integer_math = SPGridCoordinates(**{"U Count": reroute_13}, Index=g.Index()).o.index_v * reroute_13
        _reroute_17 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_18 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
        reroute_19 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
        grid = g.Grid(vertices_x=g.Reroute(input=reroute_18.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_19.o.output).props(width=19.0))
        sample_index = g.SampleIndex.point.vector(control_geom, position, index)
        old_bezier_segment_derivative = OLDBezierSegmentDerivative(Input=sample_index.o.value.point.at((index.o.index + math_1).props(hide=True)), **{"CP count": reroute_3}).props(width=277.14)
        old_bezier_segment_derivative_1 = OLDBezierSegmentDerivative(Input=sample_index.o.value.point.at(math_2), **{"CP count": reroute_9}).props(width=277.14)
        sp_evaluate_bezier_segment = SPEvaluateBezierSegment(**{"Control Geometry": reroute_5, "CP Count": old_bezier_segment_derivative_1.o.cp_count_1}, Resolution=reroute_9.o.output - 1, Position=old_bezier_segment_derivative_1.o.vector).props(width=278.1)
        sp_evaluate_bezier_segment_1 = SPEvaluateBezierSegment(**{"Control Geometry": control_geom, "CP Count": old_bezier_segment_derivative.o.cp_count_1}, Resolution=reroute_3.o.output - 1, Position=old_bezier_segment_derivative.o.vector).props(width=278.1)
        old_not_patch_bezier_derivative_3 = OLDNotPatchBezierDerivative(Input=sample_index, **{"U Count": u_count, "V Count": v_count}).props(width=277.14)
        with g.Frame("make parallel per row and put it last"):
            _sp_change_degree_bezier_patch_intern = SPChangeDegreeBezierPatchIntern().props(width=318.15)
            _old_resample_patch = OLDResamplePatch(Mesh=reroute, CP=old_not_patch_bezier_derivative_3.o.vector, **{"CP Count": old_not_patch_bezier_derivative_3.o.cp_count_1, "Resampled Count": -1}).props(width=278.1)
        _old_not_patch_bezier_derivative_4 = OLDNotPatchBezierDerivative(Input=sample_index, **{"U Count": reroute_2, "V Count": reroute_1}).props(width=277.14)
        sample_index_1 = (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute_7, "CP Count": old_not_patch_bezier_derivative_1.o.cp_count_1}, Resolution=35, Position=old_not_patch_bezier_derivative_1.o.vector)
            >> g.SampleIndex.point.vector(value=g.Position(), index=sp_switch_u_and_v_1.o.index)
        )
        sample_index_2 = (
            SPEvaluateBezierSegment(**{"Control Geometry": reroute_7, "CP Count": old_not_patch_bezier_derivative.o.cp_count_1}, Resolution=35, Position=old_not_patch_bezier_derivative.o.vector)
            >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
        )
        switch = g.Compare.integer.equal(repeat_zone.iteration, sp_grid_coordinates.o.index_v).o.result.switch.vector(vector.current, sp_evaluate_bezier_segment_1.o.value.point.at(g.Index().o.index - math_1))
        geometry.current >> geometry.next
        switch >> vector.next
        sample_index_3 = (
            geometry.result
            >> g.SampleIndex.point.vector(value=vector.result, index=index_1)
        )
        switch_1 = g.Compare.integer.equal(repeat_zone_1.iteration, sp_grid_coordinates.o.index_u).o.result.switch.vector(vector_1.current, sp_evaluate_bezier_segment.o.value.point.at(g.Index().o.index // reroute_8))
        geometry_1.current >> geometry_1.next
        switch_1 >> vector_1.next
        sample_index_4 = (
            geometry_1.result
            >> g.SampleIndex.point.vector(value=vector_1.result, index=index_1)
        )
        sample_index_5 = (
            g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
            >> g.SampleIndex.point.vector(value=reroute_16, index=g.Index())
        )
        old_evaluate_bezier_patch_loop_old_uv = OLDEvaluateBezierPatchLoopOLDUV(**{"Control Grid": g.SetPosition(geometry=grid, position=sample_index_5), "U Count": reroute_19, "V Count": reroute_18, "UV Space Geometry": sp_grid_mesh}).props(width=224.88)
        join_geometry_1 = g.JoinGeometry((old_evaluate_bezier_patch_loop_old_uv, g.TransformGeometry(geometry=join_geometry, scale=(13.0, 13.0, 13.0)).props(width=140.0))).props(hide=True)
        sample_index_3.o.value.normalize().props(hide=True) >> tangent_u
        sample_index_4.o.value.normalize().props(hide=True) >> tangent_v
        _vector_math_1 = sample_index_3.o.value.cross(sample_index_4).normalize().props(hide=True)
        sample_index_1.o.value.cross(sample_index_2).normalize().props(hide=True) >> normal
        viewer = g.Viewer()
        viewer.items.geometry(join_geometry_1, "Geometry")
        viewer.items.integer(reroute_15, "Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (135.79, 878.76), None, (("A", "Repeat Input.002", "Iteration"), ("B", "Group.011", "Index V"), )),
            "Compare.003": ("FunctionNodeCompare", (179.18, -144.86), None, (("A", "Repeat Input.003", "Iteration"), ("B", "Group.011", "Index U"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1277.11, -1598.97), None, (("Index", "Group.002", "Index"), ("Value", "Position.001", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1597.05, 727.87), None, (("Index", "Math.011", "Value"), ("Value", "Group.015", "Value"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (734.38, -35.77), "Frame.001", (("Index", "Integer Math.001", "Value"), ("Value", "Position.002", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (1663.74, -355.27), None, (("Index", "Integer Math", "Value"), ("Value", "Group.014", "Value"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (612.69, 452.14), None, (("Index", "Math.012", "Value"), ("Value", "Sample Index.001", "Value"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (627.42, -602.85), None, (("Index", "Math.014", "Value"), ("Value", "Sample Index.001", "Value"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (1227.83, -955.13), None, ()),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2135.69, -934.75), None, ()),
            "Frame": ("NodeFrame", (1219.76, 248.86), None, ()),
            "Frame.001": ("NodeFrame", (1098.0, -2515.2), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (2819.1, -2037.23), None, (("Vertices X", "Reroute.025", "Output"), ("Vertices Y", "Reroute.024", "Output"), )),
            "Group": ("GeometryNodeGroup", (1204.36, -3199.35), None, (("Index", "Index.002", "Index"), ("U Count", "Reroute.012", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1158.18, 428.98), None, ()),
            "Group Output": ("NodeGroupOutput", (3174.73, 491.94), None, (("Normal", "Vector Math.043", "Vector"), ("Tangent U", "Vector Math.038", "Vector"), ("Tangent V", "Vector Math.039", "Vector"), )),
            "Group.001": ("GeometryNodeGroup", (3286.09, -2672.98), None, ()),
            "Group.002": ("GeometryNodeGroup", (1081.4, -1489.92), None, (("Index", "Index.003", "Index"), ("U Count", "Reroute.004", "Output"), ("V Count", "Reroute.014", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (30.13, -42.67), "Frame", (("CP", "Group.018", "Vector"), ("CP Count", "Group.018", "CP count -1"), ("Mesh", "Reroute", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1744.51, -1347.23), None, (("Index", "Group.002", "Index"), ("U Count", "Group.002", "U Count"), ("V Count", "Group.002", "V Count"), )),
            "Group.006": ("GeometryNodeGroup", (1968.37, -1202.62), None, (("CP Count", "Group.021", "CP count -1"), ("Control Geometry", "Reroute.005", "Output"), ("Position", "Group.021", "Vector"), )),
            "Group.007": ("GeometryNodeGroup", (839.1, 487.12), None, (("CP count", "Reroute.003", "Output"), ("Input", "Evaluate at Index.006", "Value"), )),
            "Group.008": ("GeometryNodeGroup", (1906.57, -1649.09), None, (("CP Count", "Group.020", "CP count -1"), ("Control Geometry", "Reroute.005", "Output"), ("Position", "Group.020", "Vector"), )),
            "Group.009": ("GeometryNodeGroup", (-658.24, -651.34), None, ()),
            "Group.010": ("GeometryNodeGroup", (368.65, -35.86), "Frame", ()),
            "Group.011": ("GeometryNodeGroup", (-648.49, 562.27), None, (("Index", "Index.005", "Index"), ("U Count", "Group Input", "U Count"), )),
            "Group.012": ("GeometryNodeGroup", (960.96, -532.23), None, (("CP count", "Reroute.010", "Output"), ("Input", "Evaluate at Index.007", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (1364.51, -504.33), None, (("CP Count", "Group.012", "CP count -1"), ("Control Geometry", "Reroute.007", "Output"), ("Position", "Group.012", "Vector"), ("Resolution", "Integer Math.004", "Value"), )),
            "Group.015": ("GeometryNodeGroup", (1215.0, 619.6), None, (("CP Count", "Group.007", "CP count -1"), ("Control Geometry", "Group Input", "Control Geom"), ("Position", "Group.007", "Vector"), ("Resolution", "Integer Math.005", "Value"), )),
            "Group.018": ("GeometryNodeGroup", (571.65, 161.36), None, (("Input", "Sample Index.001", "Value"), ("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Group.019": ("GeometryNodeGroup", (372.16, -1195.91), None, (("Input", "Sample Index.001", "Value"), ("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (1257.39, -1843.4), None, (("Input", "Position", "Position"), ("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.001", "Output"), )),
            "Group.021": ("GeometryNodeGroup", (1441.85, -1535.92), None, (("Input", "Evaluate at Index", "Value"), ("U Count", "Group.002", "V Count"), ("V Count", "Group.002", "U Count"), )),
            "Group.022": ("GeometryNodeGroup", (594.93, -2408.31), None, (("Input", "Evaluate at Index", "Value"), ("U Count", "Group.002", "V Count"), ("V Count", "Group.002", "U Count"), )),
            "Group.023": ("GeometryNodeGroup", (3637.86, -2533.94), None, (("Control Grid", "Set Position", "Geometry"), ("U Count", "Reroute.021", "Output"), ("UV Space Geometry", "Group.001", "Mesh"), ("V Count", "Reroute.022", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (1893.76, -1943.21), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (906.78, -3341.36), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (878.89, -1644.12), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (321.86, -322.67), "Frame.001", ()),
            "Index.005": ("GeometryNodeInputIndex", (-857.79, 304.44), None, ()),
            "Index.006": ("GeometryNodeInputIndex", (1238.61, 795.78), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (-192.91, -689.67), None, ()),
            "Index.008": ("GeometryNodeInputIndex", (2148.28, 397.48), None, ()),
            "Index.009": ("GeometryNodeInputIndex", (1287.85, -341.68), None, ()),
            "Index.010": ("GeometryNodeInputIndex", (2878.76, -2478.87), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1459.0, -316.92), None, (("Value", "Index.009", "Index"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (516.37, -326.3), "Frame.001", (("Value", "Index.004", "Index"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (337.39, -189.06), "Frame.001", (("Value", "Reroute.012", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1417.07, -3133.16), None, (("Value", "Group", "Index V"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (985.81, -748.64), None, (("Value", "Reroute.010", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (995.24, 320.71), None, (("Value", "Reroute.003", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3504.51, -3162.16), None, (("Geometry", "Mesh Line", "Mesh"), ("Geometry", "Mesh Line.001", "Mesh"), ("Geometry", "Mesh Line.002", "Mesh"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (4198.53, -2931.77), None, (("Geometry", "Group.023", "Geometry"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math.006": ("ShaderNodeMath", (128.74, 710.94), None, (("Value", "Repeat Input.002", "Iteration"), ("Value#1", "Group Input", "U Count"), )),
            "Math.011": ("ShaderNodeMath", (1415.5, 814.09), None, (("Value", "Index.006", "Index"), ("Value#1", "Math.006", "Value"), )),
            "Math.012": ("ShaderNodeMath", (351.54, 442.03), None, (("Value", "Index.005", "Index"), ("Value#1", "Math.006", "Value"), )),
            "Math.014": ("ShaderNodeMath", (274.87, -584.52), None, (("Value", "Math.015", "Value"), ("Value#1", "Repeat Input.003", "Iteration"), )),
            "Math.015": ("ShaderNodeMath", (-2.54, -588.17), None, (("Value", "Reroute.008", "Output"), ("Value#1", "Index.007", "Index"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (2831.86, -3007.25), None, ()),
            "Mesh Line.001": ("GeometryNodeMeshLine", (2838.59, -3288.21), None, ()),
            "Mesh Line.002": ("GeometryNodeMeshLine", (2835.53, -3579.58), None, ()),
            "Position": ("GeometryNodeInputPosition", (1081.25, -1859.16), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (1099.11, -1719.72), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (30.13, -67.03), "Frame.001", ()),
            "Position.003": ("GeometryNodeInputPosition", (1944.52, -1440.8), None, ()),
            "Position.004": ("GeometryNodeInputPosition", (1896.07, -1882.14), None, ()),
            "Repeat Input.002": ("GeometryNodeRepeatInput", (-368.64, 1014.75), None, (("Geometry", "Group Input", "Control Geom"), ("Iterations", "Group Input", "V Count"), )),
            "Repeat Input.003": ("GeometryNodeRepeatInput", (-301.95, -68.4), None, (("Geometry", "Reroute.007", "Output"), ("Iterations", "Reroute.008", "Output"), )),
            "Repeat Output.002": ("GeometryNodeRepeatOutput", (2057.55, 1014.09), None, (("Geometry", "Repeat Input.002", "Geometry"), ("Vector", "Switch.002", "Output"), )),
            "Repeat Output.003": ("GeometryNodeRepeatOutput", (2091.66, -75.42), None, (("Geometry", "Repeat Input.003", "Geometry"), ("Vector", "Switch.003", "Output"), )),
            "Reroute": ("NodeReroute", (973.94, 166.86), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.001": ("NodeReroute", (-989.25, -1714.47), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.002": ("NodeReroute", (-949.24, -1683.64), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.003": ("NodeReroute", (768.74, 542.84), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.004": ("NodeReroute", (533.47, -1671.64), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.005": ("NodeReroute", (1632.3, -1486.01), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.006": ("NodeReroute", (938.96, -1295.91), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.007": ("NodeReroute", (-494.55, -264.65), None, (("Input", "Group Input", "Control Geom"), )),
            "Reroute.008": ("NodeReroute", (-534.75, -276.37), None, (("Input", "Group Input", "U Count"), )),
            "Reroute.009": ("NodeReroute", (-545.29, -305.47), None, (("Input", "Group Input", "V Count"), )),
            "Reroute.010": ("NodeReroute", (887.22, -554.23), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.011": ("NodeReroute", (1098.69, -2912.93), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.012": ("NodeReroute", (1113.25, -2899.28), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.013": ("NodeReroute", (1040.41, -335.37), "Frame.001", (("Input", "Reroute.023", "Output"), )),
            "Reroute.014": ("NodeReroute", (528.1, -1650.84), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.015": ("NodeReroute", (1409.61, -2125.37), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.016": ("NodeReroute", (916.61, -2355.59), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.017": ("NodeReroute", (923.08, -2335.6), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.018": ("NodeReroute", (971.26, -2347.22), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.019": ("NodeReroute", (2916.14, -2388.38), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.020": ("NodeReroute", (1310.72, -189.24), "Frame.001", (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.021": ("NodeReroute", (2560.4, -2595.88), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.022": ("NodeReroute", (2565.36, -2626.09), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.023": ("NodeReroute", (560.12, -240.45), "Frame.001", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.024": ("NodeReroute", (2791.14, -2160.91), None, (("Input", "Reroute.021", "Output"), )),
            "Reroute.025": ("NodeReroute", (2798.11, -2177.66), None, (("Input", "Reroute.022", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (3080.39, -2344.71), None, (("Geometry", "Reroute.019", "Output"), ("Index", "Index.010", "Index"), ("Value", "Reroute.020", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-664.67, 263.02), None, (("Geometry", "Group Input", "Control Geom"), ("Index", "Index.005", "Index"), ("Value", "Group Input", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (2342.65, 598.95), None, (("Geometry", "Repeat Output.002", "Geometry"), ("Index", "Index.008", "Index"), ("Value", "Repeat Output.002", "Vector"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (2342.69, 388.85), None, (("Geometry", "Repeat Output.003", "Geometry"), ("Index", "Index.008", "Index"), ("Value", "Repeat Output.003", "Vector"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (2194.17, -1309.04), None, (("Geometry", "Group.006", "Meshed Bezier Segment"), ("Index", "Group.005", "Index"), ("Value", "Position.003", "Position"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (2109.97, -1648.83), None, (("Geometry", "Group.008", "Meshed Bezier Segment"), ("Index", "Index", "Index"), ("Value", "Position.004", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (3285.09, -2257.99), None, (("Geometry", "Grid", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (1774.54, 899.1), None, (("False", "Repeat Input.002", "Vector"), ("Switch", "Compare.002", "Result"), ("True", "Evaluate at Index.001", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1841.23, -184.05), None, (("False", "Repeat Input.003", "Vector"), ("Switch", "Compare.003", "Result"), ("True", "Evaluate at Index.003", "Value"), )),
            "Transform Geometry": ("GeometryNodeTransform", (3745.28, -3108.01), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (918.23, -157.99), "Frame.001", (("Vector", "Evaluate at Index.002", "Value"), ("Vector#1", "Position.002", "Position"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1105.04, -161.67), "Frame.001", (("Scale", "Reroute.013", "Output"), ("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.038": ("ShaderNodeVectorMath", (2802.49, 466.27), None, (("Vector", "Sample Index.004", "Value"), )),
            "Vector Math.039": ("ShaderNodeVectorMath", (2804.55, 398.47), None, (("Vector", "Sample Index.005", "Value"), )),
            "Vector Math.040": ("ShaderNodeVectorMath", (2577.54, 544.91), None, (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Sample Index.005", "Value"), )),
            "Vector Math.041": ("ShaderNodeVectorMath", (2919.07, 526.47), None, (("Vector", "Vector Math.040", "Vector"), )),
            "Vector Math.042": ("ShaderNodeVectorMath", (2422.61, -1530.7), None, (("Vector", "Sample Index.008", "Value"), ("Vector#1", "Sample Index.009", "Value"), )),
            "Vector Math.043": ("ShaderNodeVectorMath", (2602.88, -1536.11), None, (("Vector", "Vector Math.042", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (4471.46, -2946.07), None, (("Geometry", "Join Geometry.001", "Geometry"), ("Value", "Reroute.013", "Output"), )),
        }