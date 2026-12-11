from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPWireInfo import SPWireInfo


class SPContinuitiesBetweenSegments(CustomGeometryGroup):
    _name = "SP - Continuities between Segments"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_continuities_between_segments", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        align_to = tree.inputs.menu("Align to", "Mean", optional_label=True)
        method = tree.inputs.menu("Method", "Length", optional_label=True)
        influence = tree.inputs.float("Influence", 1.0, min_value=0.0, max_value=1.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Influence"):
            domain_size = g.DomainSize(geometry).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": geometry}).props(width=224.0)
            sp_wire_info = SPWireInfo(**{"Is Closed": sp_is_wire_closed}).props(width=329.88)
            boolean_math = (~sp_wire_info.o.is_chain_end).props(hide=True)
            boolean_math_1 = sp_wire_info.o.is_endpoint & boolean_math
            _boolean_math_2 = sp_is_wire_closed.o.is_closed | boolean_math
            index = g.Index()
            integer_math = g.IntegerMath.multiply(g.Index(), boolean_math_1).props(hide=True)
            integer_math_1 = ((index.o.index - 1).props(hide=True) % domain_size.o.point_count).props(hide=True)
            evaluate_at_index = boolean_math_1.point.at(integer_math_1)
            integer_math_2 = ((index.o.index + 1).props(hide=True) % domain_size.o.point_count).props(hide=True)
            evaluate_at_index_1 = boolean_math_1.point.at(integer_math_2)
            boolean_math_3 = ((boolean_math_1 | evaluate_at_index).props(hide=True) | evaluate_at_index_1).props(hide=True)
            reroute = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            switch = evaluate_at_index.switch.integer(boolean_math_1.switch.integer(true=integer_math), integer_math.o.value.point.at(integer_math_1))
            switch_1 = evaluate_at_index_1.switch.integer(switch, integer_math.o.value.point.at(integer_math_2))
            integer_math_3 = ((switch_1 + 1).props(hide=True) % reroute).props(hide=True)
            integer_math_4 = ((switch_1 - 1).props(hide=True) % reroute).props(hide=True)
            viewer = g.Viewer()
            viewer.items.geometry(geometry, "Geometry")
            viewer.items.boolean(boolean_math_1, "Value")
        with g.Frame("sample attributes"):
            curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry))
            sample_index = g.SampleIndex.point.vector(curve_to_mesh, g.Position(), g.Index())
        menu_switch = g.MenuSwitch.boolean(method, {"Length": False, "Closest": True})
        reroute_1 = g.Reroute(input=switch_1).props(width=19.0)
        reroute_2 = g.Reroute(input=integer_math_3).props(width=19.0)
        reroute_3 = g.Reroute(input=integer_math_4).props(width=19.0)
        with g.Frame("Handles vectors"):
            reroute_4 = g.Reroute(input=sample_index.o.value).props(width=19.0)
            evaluate_at_index_2 = reroute_4.o.output.point.at(reroute_1)
            reroute_5 = g.Reroute(input=evaluate_at_index_2).props(width=19.0)
            vector_math = reroute_4.o.output.point.at(reroute_3) - evaluate_at_index_2
            vector_math_1 = evaluate_at_index_2 - reroute_4.o.output.point.at(reroute_2)
        with g.Frame("Projection direction"):
            menu_switch_1 = g.MenuSwitch.integer(align_to, {"Mean": 1, "Left": 0, "Right": 2})
            vector_math_2 = g.Mix.vector(0.5, vector_math, vector_math_1).o.result_vector.normalize().props(hide=True)
            switch_2 = g.Compare.integer.equal(menu_switch_1.o.output, 0).o.result.switch.vector(vector_math_2, vector_math.normalize().props(hide=True))
            switch_3 = g.Compare.integer.equal(menu_switch_1.o.output, 2).o.result.switch.vector(switch_2, vector_math_1.normalize().props(hide=True))
        with g.Frame("2nd handle"):
            reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=vector_math_1).props(width=19.0)
            switch_4 = menu_switch.o.output.switch.float(reroute_7.o.output.length().props(hide=True), reroute_7.o.output.dot(switch_3).props(hide=True)).props(hide=True)
            vector_math_3 = ((switch_3 * (switch_4 * -1.0).props(label="*-1", hide=True)).props(hide=True) + reroute_6).props(hide=True)
        with g.Frame("1st handle"):
            reroute_8 = g.Reroute(input=vector_math).props(width=19.0)
            switch_5 = menu_switch.o.output.switch.float(reroute_8.o.output.length().props(hide=True), reroute_8.o.output.dot(switch_3).props(hide=True)).props(hide=True)
            vector_math_4 = ((switch_3 * switch_5).props(hide=True) + reroute_6).props(hide=True)
        with g.Frame("replace positions"):
            index_1 = g.Index()
            switch_6 = g.Compare.integer.equal(index_1, reroute_3).o.result.switch.vector(g.Position(), vector_math_4)
            switch_7 = g.Compare.integer.equal(index_1, reroute_2).o.result.switch.vector(switch_6, vector_math_3)
        set_position = g.SetPosition(geometry=curve_to_mesh, selection=boolean_math_3, position=g.Mix.vector(influence, g.Position(), switch_7, clamp_factor=False).o.result_vector)
        SPPassTrough(Geom=set_position, All=geometry).props(width=160.0) >> geometry_1
        _warning = g.Warning.info(message="G1 Continuity")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (673.89, -250.25), "Frame.008", (("Boolean", "Group.001", "Is Endpoint"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1378.77, -657.48), "Frame.008", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Evaluate at Index", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1379.86, -693.96), "Frame.008", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Evaluate at Index.001", "Value"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (393.29, -376.12), "Frame.008", (("Boolean", "Group.001", "Is Chain End"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (507.83, -162.65), "Frame.008", (("Boolean", "Group", "Is Closed"), ("Boolean#1", "Boolean Math.003", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (413.59, -36.05), "Frame", (("A", "Menu Switch", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (573.56, -45.2), "Frame", (("A", "Menu Switch", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (407.34, -45.32), "Frame.006", (("A", "Index.002", "Index"), ("B", "Reroute.009", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (238.95, -35.99), "Frame.006", (("A", "Index.002", "Index"), ("B", "Reroute.010", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (193.45, -261.63), "Frame.007", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (760.13, -85.91), "Frame.008", (("Geometry", "Group Input", "Geometry"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1200.19, -525.44), "Frame.008", (("Index", "Integer Math.007", "Value"), ("Value", "Boolean Math", "Boolean"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (1200.89, -703.26), "Frame.008", (("Index", "Integer Math.008", "Value"), ("Value", "Boolean Math", "Boolean"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (117.7, -346.04), "Frame.001", (("Index", "Reroute.009", "Output"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (113.81, -36.09), "Frame.001", (("Index", "Reroute.010", "Output"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (116.59, -189.2), "Frame.001", (("Index", "Reroute.001", "Output"), ("Value", "Reroute.002", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (1199.74, -190.08), "Frame.008", (("Index", "Integer Math.007", "Value"), ("Value", "Integer Math", "Value"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (1197.91, -344.32), "Frame.008", (("Index", "Integer Math.008", "Value"), ("Value", "Integer Math", "Value"), )),
            "Frame": ("NodeFrame", (58.76, 217.62), None, ()),
            "Frame.001": ("NodeFrame", (-522.38, 52.98), None, ()),
            "Frame.003": ("NodeFrame", (895.89, -85.73), None, ()),
            "Frame.004": ("NodeFrame", (952.6, 286.76), None, ()),
            "Frame.006": ("NodeFrame", (1581.88, 249.92), None, ()),
            "Frame.007": ("NodeFrame", (-1549.06, -219.79), None, ()),
            "Frame.008": ("NodeFrame", (-2697.35, -796.73), None, ()),
            "Group": ("GeometryNodeGroup", (100.36, -95.06), "Frame.008", (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-2683.22, -536.63), None, ()),
            "Group Output": ("NodeGroupOutput", (2938.09, -464.54), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (30.0, -247.12), "Frame.008", (("Is Closed", "Group", "Is Closed"), )),
            "Index": ("GeometryNodeInputIndex", (536.8, -573.56), "Frame.008", ()),
            "Index.001": ("GeometryNodeInputIndex", (181.57, -168.53), "Frame.007", ()),
            "Index.002": ("GeometryNodeInputIndex", (32.55, -183.36), "Frame.006", ()),
            "Index.003": ("GeometryNodeInputIndex", (745.5, -126.68), "Frame.008", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (996.42, -165.95), "Frame.008", (("Value", "Index.003", "Index"), ("Value#1", "Boolean Math", "Boolean"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (722.54, -562.7), "Frame.008", (("Value", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (723.25, -596.52), "Frame.008", (("Value", "Index", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1815.53, -223.62), "Frame.008", (("Value", "Switch.008", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1823.86, -183.56), "Frame.008", (("Value", "Switch.008", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (2003.25, -187.44), "Frame.008", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (2002.36, -225.45), "Frame.008", (("Value", "Integer Math.003", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (890.92, -563.33), "Frame.008", (("Value", "Integer Math.001", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (890.03, -601.34), "Frame.008", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (486.55, -124.94), "Frame.003", (("Value", "Switch.004", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (224.49, -41.89), "Frame", (("Menu", "Group Input", "Align to"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (696.84, -545.25), None, (("Menu", "Group Input", "Method"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (30.0, -266.43), "Frame.007", (("Mesh", "Group Input", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (30.14, -248.55), "Frame", (("A#1", "Vector Math", "Vector"), ("B#1", "Vector Math.001", "Vector"), )),
            "Mix.001": ("ShaderNodeMix", (2179.27, -291.57), None, (("A#1", "Position.002", "Position"), ("B#1", "Switch.005", "Output"), ("Factor", "Group Input", "Influence"), )),
            "Position": ("GeometryNodeInputPosition", (177.91, -101.36), "Frame.007", ()),
            "Position.001": ("GeometryNodeInputPosition", (30.39, -268.59), "Frame.006", ()),
            "Position.002": ("GeometryNodeInputPosition", (1951.56, -300.12), None, ()),
            "Reroute": ("NodeReroute", (370.44, -372.73), "Frame.001", (("Input", "Evaluate at Index.004", "Value"), )),
            "Reroute.001": ("NodeReroute", (-716.06, -699.29), None, (("Input", "Switch.008", "Output"), )),
            "Reroute.002": ("NodeReroute", (35.21, -270.43), "Frame.001", (("Input", "Sample Index", "Value"), )),
            "Reroute.003": ("NodeReroute", (35.21, -75.21), "Frame.004", (("Input", "Vector Math", "Vector"), )),
            "Reroute.004": ("NodeReroute", (35.21, -126.86), "Frame.003", (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.005": ("NodeReroute", (1975.28, -135.55), "Frame.008", (("Input", "Domain Size.001", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (412.98, -41.06), "Frame.003", (("Input", "Reroute", "Output"), )),
            "Reroute.009": ("NodeReroute", (-443.13, -582.59), None, (("Input", "Integer Math.005", "Value"), )),
            "Reroute.010": ("NodeReroute", (-540.83, 80.85), None, (("Input", "Integer Math.006", "Value"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (2707.15, -556.91), None, (("All", "Group Input", "Geometry"), ("Geom", "Set Position.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (380.06, -56.19), "Frame.007", (("Geometry", "Curve to Mesh.001", "Mesh"), ("Index", "Index.001", "Index"), ("Value", "Position", "Position"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2469.37, -456.57), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Position", "Mix.001", "Result#1"), ("Selection", "Boolean Math.002", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (258.89, -67.09), "Frame.004", (("False", "Vector Math.006", "Value"), ("Switch", "Menu Switch.001", "Output"), ("True", "Vector Math.007", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (233.79, -196.23), "Frame.006", (("False", "Position.001", "Position"), ("Switch", "Compare.005", "Result"), ("True", "Vector Math.011", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (410.36, -196.59), "Frame", (("False", "Vector Math.002", "Vector"), ("Switch", "Compare.002", "Result"), ("True", "Vector Math.004", "Vector"), )),
            "Switch.003": ("GeometryNodeSwitch", (579.0, -200.89), "Frame", (("False", "Switch.002", "Output"), ("Switch", "Compare.003", "Result"), ("True", "Vector Math.005", "Vector"), )),
            "Switch.004": ("GeometryNodeSwitch", (296.95, -126.34), "Frame.003", (("False", "Vector Math.008", "Value"), ("Switch", "Menu Switch.001", "Output"), ("True", "Vector Math.009", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (409.89, -208.54), "Frame.006", (("False", "Switch.001", "Output"), ("Switch", "Compare.004", "Result"), ("True", "Vector Math.012", "Vector"), )),
            "Switch.006": ("GeometryNodeSwitch", (1204.42, -36.26), "Frame.008", (("Switch", "Boolean Math", "Boolean"), ("True", "Integer Math", "Value"), )),
            "Switch.007": ("GeometryNodeSwitch", (1462.98, -101.94), "Frame.008", (("False", "Switch.006", "Output"), ("Switch", "Evaluate at Index", "Value"), ("True", "Evaluate at Index.005", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (1627.14, -180.26), "Frame.008", (("False", "Switch.007", "Output"), ("Switch", "Evaluate at Index.001", "Value"), ("True", "Evaluate at Index.006", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (360.85, -64.39), "Frame.001", (("Vector", "Evaluate at Index.003", "Value"), ("Vector#1", "Evaluate at Index.004", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (362.02, -199.27), "Frame.001", (("Vector", "Evaluate at Index.004", "Value"), ("Vector#1", "Evaluate at Index.002", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (223.16, -311.3), "Frame", (("Vector", "Mix", "Result#1"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (428.83, -39.86), "Frame.004", (("Scale", "Switch", "Output"), ("Vector", "Switch.003", "Output"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (217.23, -260.21), "Frame", (("Vector", "Vector Math", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (212.8, -368.25), "Frame", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (79.87, -49.38), "Frame.004", (("Vector", "Reroute.003", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (70.09, -87.02), "Frame.004", (("Vector", "Reroute.003", "Output"), ("Vector#1", "Switch.003", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (111.62, -101.31), "Frame.003", (("Vector", "Reroute.004", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (112.05, -143.1), "Frame.003", (("Vector", "Reroute.004", "Output"), ("Vector#1", "Switch.003", "Output"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (490.31, -83.52), "Frame.003", (("Scale", "Math.002", "Value"), ("Vector", "Switch.003", "Output"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (425.55, -83.17), "Frame.004", (("Vector", "Vector Math.003", "Vector"), ("Vector#1", "Reroute.007", "Output"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (489.71, -42.36), "Frame.003", (("Vector", "Vector Math.010", "Vector"), ("Vector#1", "Reroute.007", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (979.58, -225.01), "Frame.008", (("Geometry", "Group Input", "Geometry"), ("Value", "Boolean Math", "Boolean"), )),
            "Warning": ("GeometryNodeWarning", (-1842.94, -655.88), None, ()),
        }