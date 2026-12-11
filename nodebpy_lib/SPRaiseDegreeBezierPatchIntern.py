from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPRaiseDegreeBezierPatchIntern(CustomGeometryGroup):
    _name = "SP - Raise Degree Bezier Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_raise_degree_bezier_patch_intern_", "show_modifier_manage_panel": False, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        u_count = tree.inputs.integer("U Count", 0, min_value=0)
        v_count = tree.inputs.integer("V Count", 0, min_value=0)
        u_v = tree.inputs.boolean("U|V", False)
        iterations = tree.inputs.integer("Iterations", 1, min_value=0, max_value=6, structure_type="SINGLE", force_non_field=True)
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True, subtype="TRANSLATION", default_input="POSITION")
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count_1 = tree.outputs.integer("U Count", min_value=0)
        v_count_1 = tree.outputs.integer("V Count")

        reroute = g.Reroute(input=iterations).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=u_v).props(width=19.0)
        sp_switch_u_and_v = SPSwitchUAndV(Enable=u_v, **{"U Count": v_count, "V Count": u_count}, Index=0).props(width=165.11)
        reroute_4 = g.Reroute(input=sp_switch_u_and_v.o.v_count).props(width=19.0)
        integer_math = (reroute_1.o.output + reroute_4).props(width=100.0, hide=True)
        with g.Frame():
            reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": integer_math})
            integer_math_1 = (g.Index().props(hide=True).o.index - (sp_grid_coordinates.o.index_v * reroute_5).props(hide=True)).props(hide=True)
            integer_math_2 = (sp_grid_coordinates.o.index_u - g.Reroute(input=reroute_4.o.output).props(width=19.0)).props(hide=True)
            with g.Frame("clamp"):
                integer_math_3 = integer_math_2.max(0).props(hide=True).min(reroute_5).props(hide=True)
            integer_math_4 = (integer_math_1 - integer_math_3).props(hide=True)
        reroute_6 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_7 = g.Reroute(input=sp_switch_u_and_v.o.u_count).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(geometry, position.point.at(sp_switch_u_and_v.o.index), integer_math_4).props(width=153.51)
        reroute_8 = g.Reroute(input=reroute_3.o.output.switch.integer(reroute_6, reroute_7)).props(width=19.0)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_3.o.output.switch.integer(reroute_7, reroute_6)).props(width=19.0)
        capture = g.CaptureAttribute.point(geometry=g.Grid(vertices_x=reroute_10, vertices_y=reroute_8))
        index_u = capture.items.integer(SPGridCoordinates(**{"U Count": integer_math}).o.index_u, "Index U")
        with g.Frame():
            index = g.Index()
            repeat_zone = g.RepeatZone(reroute_2)
            geometry_2 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
            value = repeat_zone.items.vector(sample_index, "Value")
            point_count = repeat_zone.items.integer(reroute_4, "Point Count")
            reroute_11 = g.Reroute(input=index_u.output).props(width=19.0)
            math_1 = (reroute_11.o.output / point_count.current).props(hide=True)
            vector_math = (value.current.point.at(index).props(hide=True) * (1.0 - math_1).props(hide=True)).props(hide=True)
            vector_math_1 = (value.current.point.at((index.o.index - 1).props(hide=True)).props(hide=True) * math_1).props(hide=True)
            switch = g.Compare.integer.equal(reroute_11, 0).o.result.switch.vector((vector_math + vector_math_1).props(hide=True), value.current)
            capture_1 = g.CaptureAttribute.point(geometry=geometry_2.current)
            value_1 = capture_1.items.vector(switch, "Value")
            capture_1.o.geometry >> geometry_2.next
            value_1.output >> value.next
            (point_count.current + 1).props(hide=True) >> point_count.next
        reroute_12 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        sp_switch_u_and_v_1 = SPSwitchUAndV(Enable=g.Reroute(input=reroute_3.o.output).props(width=19.0), **{"U Count": reroute_9, "V Count": reroute_12}, Index=g.Index()).props(width=165.11)
        set_position = (
            geometry_2.result
            >> g.SetPosition(position=value.result.point.at(sp_switch_u_and_v_1.o.index).props(hide=True))
        )
        with g.Frame("skip cond"):
            (
                g.Compare.integer.equal(iterations, 0).o.result.switch.geometry(set_position, geometry)
                >> geometry_1
            )

        reroute_9 >> u_count_1
        reroute_12 >> v_count_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-197.97, -224.08), None, (("Geometry", "Grid", "Mesh"), ("Index U", "SP - Grid Coordinates.001", "Index U"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1193.37, -65.52), "Frame", (("Geometry", "Repeat Input", "Geometry"), ("Value", "Switch.002", "Output"), )),
            "Compare": ("FunctionNodeCompare", (817.74, -427.24), "Frame", (("A", "Reroute.015", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.02, -36.15), "Frame.003", (("A", "Group Input", "Iterations"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-961.67, 37.66), None, (("Index", "SP - Switch U and V", "Index"), ("Value", "Group Input", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (477.38, -342.66), "Frame", (("Index", "Index.001", "Index"), ("Value", "Repeat Input", "Value"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (473.96, -391.64), "Frame", (("Index", "Integer Math.007", "Value"), ("Value", "Repeat Input", "Value"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (2123.88, -81.91), None, (("Index", "SP - Switch U and V.001", "Index"), ("Value", "Repeat Output", "Value"), )),
            "Frame": ("NodeFrame", (25.94, -2.12), None, ()),
            "Frame.001": ("NodeFrame", (393.88, -232.06), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-1566.53, -380.12), None, ()),
            "Frame.003": ("NodeFrame", (2368.59, 645.92), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (-628.23, 106.25), None, (("Vertices X", "Reroute.014", "Output"), ("Vertices Y", "Reroute.012", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2736.7, 534.19), None, ()),
            "Group Output": ("NodeGroupOutput", (2980.88, 219.23), None, (("Geometry", "Switch.003", "Output"), ("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.016", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (286.56, -39.72), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (131.25, -308.79), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (1633.61, -337.83), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-1652.09, 26.29), None, (("Value", "Reroute.001", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (283.38, -84.69), "Frame.002", (("Value", "SP - Grid Coordinates", "Index V"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (450.95, -87.88), "Frame.002", (("Value", "Index", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (203.09, -268.64), "Frame.002", (("Value", "SP - Grid Coordinates", "Index U"), ("Value#1", "Reroute.006", "Output"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.29, -40.12), "Frame.001", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (30.43, -80.02), "Frame.001", (("Value", "Integer Math.004", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (625.56, -136.33), "Frame.002", (("Value", "Integer Math.002", "Value"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (304.79, -381.78), "Frame", (("Value", "Index.001", "Index"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1194.77, -210.21), "Frame", (("Value", "Repeat Input", "Point Count"), )),
            "Math": ("ShaderNodeMath", (472.63, -252.17), "Frame", (("Value", "Reroute.015", "Output"), ("Value#1", "Repeat Input", "Point Count"), )),
            "Math.001": ("ShaderNodeMath", (474.04, -293.84), "Frame", (("Value#1", "Math", "Value"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (30.21, -50.48), "Frame", (("Geometry", "Capture Attribute", "Geometry"), ("Iterations", "Reroute.002", "Output"), ("Point Count", "Reroute.004", "Output"), ("Value", "Sample Index", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1411.47, -104.55), "Frame", (("Geometry", "Capture Attribute.001", "Geometry"), ("Point Count", "Integer Math.008", "Value"), ("Value", "Capture Attribute.001", "Value"), )),
            "Reroute": ("NodeReroute", (-1816.66, 381.73), None, (("Input", "Group Input", "Iterations"), )),
            "Reroute.001": ("NodeReroute", (-1712.55, 35.66), None, (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (-287.5, 395.28), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (-1823.5, -149.79), None, (("Input", "SP - Switch U and V", "V Count"), )),
            "Reroute.005": ("NodeReroute", (257.03, -111.1), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (43.4, -273.92), "Frame.002", (("Input", "Reroute.004", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1317.69, 159.86), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.009": ("NodeReroute", (-1283.41, 155.46), None, (("Input", "SP - Switch U and V", "U Count"), )),
            "Reroute.011": ("NodeReroute", (-1242.6, 461.48), None, (("Input", "Group Input", "U|V"), )),
            "Reroute.012": ("NodeReroute", (-872.4, 230.62), None, (("Input", "Switch", "Output"), )),
            "Reroute.013": ("NodeReroute", (1505.88, 218.63), None, (("Input", "Reroute.012", "Output"), )),
            "Reroute.014": ("NodeReroute", (-872.4, 206.42), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.015": ("NodeReroute", (304.02, -512.35), "Frame", (("Input", "Capture Attribute", "Index U"), )),
            "Reroute.016": ("NodeReroute", (1497.49, 198.88), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.017": ("NodeReroute", (1397.55, 453.8), None, (("Input", "Reroute.011", "Output"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (29.96, -29.95), "Frame.002", (("U Count", "Integer Math", "Value"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (-492.66, -359.73), None, (("U Count", "Integer Math", "Value"), )),
            "SP - Switch U and V": ("GeometryNodeGroup", (-2105.61, 165.12), None, (("Enable", "Group Input", "U|V"), ("U Count", "Group Input", "V Count"), ("V Count", "Group Input", "U Count"), )),
            "SP - Switch U and V.001": ("GeometryNodeGroup", (1833.78, -158.2), None, (("Enable", "Reroute.017", "Output"), ("Index", "Index.002", "Index"), ("U Count", "Reroute.013", "Output"), ("V Count", "Reroute.016", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-629.18, -105.59), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Integer Math.006", "Value"), ("Value", "Evaluate at Index", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (2291.16, 9.09), None, (("Geometry", "Repeat Output", "Geometry"), ("Position", "Evaluate at Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (-1181.21, 363.45), None, (("False", "Reroute.007", "Output"), ("Switch", "Reroute.011", "Output"), ("True", "Reroute.009", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (-1191.01, 206.34), None, (("False", "Reroute.009", "Output"), ("Switch", "Reroute.011", "Output"), ("True", "Reroute.007", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (1004.57, -298.04), "Frame", (("False", "Vector Math.002", "Vector"), ("Switch", "Compare", "Result"), ("True", "Repeat Input", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (198.14, -50.43), "Frame.003", (("False", "Set Position", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Group Input", "Geometry"), )),
            "Vector Math": ("ShaderNodeVectorMath", (658.87, -357.47), "Frame", (("Scale", "Math.001", "Value"), ("Vector", "Evaluate at Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (658.23, -400.57), "Frame", (("Scale", "Math", "Value"), ("Vector", "Evaluate at Index.002", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (822.81, -372.92), "Frame", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
        }