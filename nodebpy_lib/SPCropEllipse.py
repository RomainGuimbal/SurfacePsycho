import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEllipseArcInfo import SPEllipseArcInfo
from nodebpy_lib.SPEllipseInfo import SPEllipseInfo
from nodebpy_lib.evaluate.SPEvaluateEllipseAtParameter import SPEvaluateEllipseAtParameter
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint


class SPCropEllipse(CustomGeometryGroup):
    _name = "SP - Crop Ellipse"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_crop_ellipse", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_cp = tree.inputs.geometry("Curve CP")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        curve_cp_1 = tree.outputs.geometry("Curve CP")

        with g.Frame("Is full"):
            domain_size = g.DomainSize(curve_cp).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal(domain_size.o.point_count, 3)
        math_1 = (1.0 - end_1).props(hide=True)
        reroute = g.Reroute(input=compare.o.result).props(width=19.0)
        with g.Frame():
            boolean_math = g.Compare.float.equal(g.Reroute(input=end_1).props(width=19.0), 1.0, 0.0).o.result & g.Compare.float.equal(g.Reroute(input=end_2).props(width=19.0), 1.0, 0.0)
        reroute_1 = g.Reroute(input=compare.o.result).props(width=19.0)
        reroute_2 = g.Reroute(input=curve_cp).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        with g.Frame("Topology"):
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            with g.Frame("Full ellipse to arc"):
                index = g.Index()
                domain_size_1 = g.DomainSize(reroute_4).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                boolean_math_1 = g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, domain_size_1.o.point_count - 1)
                reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
                store_named_attribute = ((((g.RemoveNamedAttribute(geometry=reroute_5, name="Endpoints").props(width=170.0) >> g.ExtrudeMesh.vertices(selection=boolean_math_1)).props(hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True) >> g.StoreNamedAttribute.point.integer(name="Type", value=4)).props(width=140.0)
            switch = reroute_1.o.output.switch.geometry(reroute_5, store_named_attribute)
        with g.Frame("Positions"):
            position = g.Position()
            with g.Frame("Switch ends"):
                reroute_6 = g.Reroute(input=end_2).props(width=19.0)
                reroute_7 = g.Reroute(input=math_1).props(width=19.0)
                compare_1 = (reroute_7 > reroute_6).props(hide=True)
                switch_1 = compare_1.switch.float(reroute_7, reroute_6).props(hide=True)
                switch_2 = compare_1.switch.float(reroute_6, reroute_7).props(hide=True)
            reroute_8 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sp_ellipse_info = SPEllipseInfo(Input=reroute_8).props(width=256.72)
            sp_ellipse_arc_info = SPEllipseArcInfo(CP=reroute_8).props(width=252.5)
            reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            with g.Frame():
                sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": sp_ellipse_info.o.scaled_basis}).props(width=271.13)
                reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
                sample_index = g.SampleIndex.point.float(reroute_10, sp_ellipse_parameter_of_point).props(hide=True)
                sample_index_1 = g.SampleIndex.point.float(reroute_10, sp_ellipse_parameter_of_point, 2).props(hide=True)
                math_2 = (math.tau - (sample_index.o.value - sample_index_1).props(width=100.0, hide=True)).props(width=100.0, hide=True)
                switch_3 = (sample_index > sample_index_1).props(width=100.0, hide=True).switch.float((sample_index_1.o.value - sample_index).props(width=100.0, hide=True), math_2)
            with g.Frame():
                reroute_11 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_12 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
                switch_4 = reroute_11.o.output.switch.matrix(sp_ellipse_arc_info.o.scaled_basis, sp_ellipse_info.o.scaled_basis).props(hide=True)
                reroute_13 = g.Reroute(input=switch_4).props(width=19.0)
                switch_5 = reroute_12.o.output.switch.float(g.Reroute(input=sp_ellipse_arc_info.o.range_pseudo_angle).props(width=19.0), 6.28319).props(label="Range", hide=True)
                switch_6 = reroute_12.o.output.switch.float(sp_ellipse_arc_info.o.start_pseudo_angle, switch_3).props(hide=True)
                sp_evaluate_ellipse_at_parameter = SPEvaluateEllipseAtParameter(**{"Scaled Basis": reroute_13}, Parameter=switch_1.mul_add(switch_5, switch_6).props(hide=True)).props(width=237.55)
                sp_evaluate_ellipse_at_parameter_1 = SPEvaluateEllipseAtParameter(**{"Scaled Basis": reroute_13}, Parameter=switch_2.mul_add(switch_5, switch_6).props(hide=True)).props(width=239.5)
            index_switch = g.IndexSwitch.vector(g.Index(), (sp_evaluate_ellipse_at_parameter, position, position, position, sp_evaluate_ellipse_at_parameter_1))
            set_position = switch >> g.SetPosition(position=index_switch)
        boolean_math.switch.geometry(set_position, curve_cp) >> curve_cp_1
        viewer = g.Viewer()
        viewer.items.geometry(reroute_2, "Curve CP")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (260.66, -124.79), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (559.95, -178.46), "Frame", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare": ("FunctionNodeCompare", (78.06, -30.34), "Frame.001", (("A", "Reroute.010", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (76.71, -206.26), "Frame.001", (("A", "Reroute.007", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (255.64, -35.95), "Frame.005", (("A", "Domain Size", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (368.65, -160.15), "Frame", (("A", "Index.002", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (365.36, -320.36), "Frame", (("A", "Index.002", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (778.98, -91.12), "Frame.010", (("A", "Sample Index.010", "Value"), ("B", "Sample Index.014", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (133.18, -42.25), "Frame.006", (("A", "Reroute.031", "Output"), ("B", "Reroute.025", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (751.74, -303.08), "Frame", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (29.96, -157.93), "Frame.005", (("Geometry", "Group Input", "Curve CP"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.43, -358.68), "Frame", (("Geometry", "Reroute.013", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (757.81, -196.52), "Frame", (("Mesh", "Remove Named Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Frame": ("NodeFrame", (175.57, -101.79), "Frame.008", ()),
            "Frame.001": ("NodeFrame", (-662.79, 778.24), None, ()),
            "Frame.005": ("NodeFrame", (-667.59, 354.74), None, ()),
            "Frame.006": ("NodeFrame", (814.24, -56.45), "Frame.012", ()),
            "Frame.008": ("NodeFrame", (553.96, -899.96), None, ()),
            "Frame.010": ("NodeFrame", (371.34, -431.51), "Frame.012", ()),
            "Frame.011": ("NodeFrame", (1524.88, -43.45), "Frame.012", ()),
            "Frame.012": ("NodeFrame", (-33.57, -152.44), None, ()),
            "Group Input": ("NodeGroupInput", (-984.27, 75.29), None, ()),
            "Group Output": ("NodeGroupOutput", (3576.54, 0.02), None, (("Curve CP", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (584.7, -29.97), "Frame.011", (("Parameter", "Math.010", "Value"), ("Scaled Basis", "Reroute.022", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (586.82, -167.74), "Frame.011", (("Parameter", "Math.011", "Value"), ("Scaled Basis", "Reroute.022", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (82.81, -428.56), "Frame.012", (("Input", "Reroute.033", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (82.81, -124.38), "Frame.012", (("CP", "Reroute.033", "Output"), )),
            "Group.021": ("GeometryNodeGroup", (204.1, -68.15), "Frame.010", (("Scaled Basis", "Group.005", "Scaled Basis"), ("Vector", "Position.004", "Position"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (2633.86, -35.91), "Frame.012", (("0", "Group.001", "Vector"), ("1", "Position.002", "Position"), ("2", "Position.002", "Position"), ("3", "Position.002", "Position"), ("4", "Group.004", "Vector"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (2431.81, -55.46), "Frame.012", ()),
            "Index.002": ("GeometryNodeInputIndex", (189.94, -248.35), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (187.75, -328.17), "Frame", (("Value", "Domain Size.001", "Point Count"), )),
            "Math.004": ("ShaderNodeMath", (-577.12, -17.33), None, (("Value#1", "Group Input", "End 1"), )),
            "Math.010": ("ShaderNodeMath", (346.52, -124.21), "Frame.011", (("Value", "Switch.002", "Output"), ("Value#1", "Switch.013", "Output"), ("Value#2", "Switch.014", "Output"), )),
            "Math.011": ("ShaderNodeMath", (350.16, -172.74), "Frame.011", (("Value", "Switch.011", "Output"), ("Value#1", "Switch.013", "Output"), ("Value#2", "Switch.014", "Output"), )),
            "Math.012": ("ShaderNodeMath", (776.58, -125.38), "Frame.010", (("Value", "Sample Index.014", "Value"), ("Value#1", "Sample Index.010", "Value"), )),
            "Math.013": ("ShaderNodeMath", (893.22, -146.69), "Frame.010", (("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (775.83, -161.71), "Frame.010", (("Value", "Sample Index.010", "Value"), ("Value#1", "Sample Index.014", "Value"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (749.94, -251.44), "Frame", (("Mesh", "Extrude Mesh", "Mesh"), )),
            "Position.002": ("GeometryNodeInputPosition", (2429.93, -152.48), "Frame.012", ()),
            "Position.004": ("GeometryNodeInputPosition", (30.32, -86.07), "Frame.010", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (553.1, -67.58), "Frame", (("Geometry", "Reroute.003", "Output"), )),
            "Reroute": ("NodeReroute", (-69.03, -978.17), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.002": ("NodeReroute", (1376.98, 22.96), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.003": ("NodeReroute", (285.16, -41.06), "Frame", (("Input", "Reroute.013", "Output"), )),
            "Reroute.007": ("NodeReroute", (36.37, -229.11), "Frame.001", (("Input", "Group Input", "End 2"), )),
            "Reroute.010": ("NodeReroute", (35.21, -206.93), "Frame.001", (("Input", "Group Input", "End 1"), )),
            "Reroute.013": ("NodeReroute", (35.21, -83.25), "Frame.008", (("Input", "Reroute", "Output"), )),
            "Reroute.015": ("NodeReroute", (-56.34, -952.56), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.016": ("NodeReroute", (-414.81, -560.41), None, (("Input", "Group Input", "Curve CP"), )),
            "Reroute.022": ("NodeReroute", (536.05, -93.7), "Frame.011", (("Input", "Switch.003", "Output"), )),
            "Reroute.023": ("NodeReroute", (38.15, -253.68), "Frame.011", (("Input", "Reroute.032", "Output"), )),
            "Reroute.025": ("NodeReroute", (36.32, -96.17), "Frame.006", (("Input", "Group Input", "End 2"), )),
            "Reroute.028": ("NodeReroute", (777.82, -413.2), "Frame.012", (("Input", "Reroute.033", "Output"), )),
            "Reroute.029": ("NodeReroute", (36.58, -281.8), "Frame.011", (("Input", "Group.009", "Range (Pseudo Angle)"), )),
            "Reroute.030": ("NodeReroute", (510.09, -67.89), "Frame.010", (("Input", "Reroute.028", "Output"), )),
            "Reroute.031": ("NodeReroute", (35.21, -41.06), "Frame.006", (("Input", "Math.004", "Value"), )),
            "Reroute.032": ("NodeReroute", (35.21, -80.83), "Frame.011", (("Input", "Reroute.002", "Output"), )),
            "Reroute.033": ("NodeReroute", (35.21, -412.17), "Frame.012", (("Input", "Reroute.016", "Output"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (553.5, -89.68), "Frame.010", (("Geometry", "Reroute.030", "Output"), ("Value", "Group.021", "Parameter Angle"), )),
            "Sample Index.014": ("GeometryNodeSampleIndex", (553.5, -139.64), "Frame.010", (("Geometry", "Reroute.030", "Output"), ("Value", "Group.021", "Parameter Angle"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (2825.5, -245.48), "Frame.012", (("Geometry", "Switch.004", "Output"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (927.9, -159.33), "Frame", (("Geometry", "Curve to Mesh.001", "Mesh"), )),
            "Switch": ("GeometryNodeSwitch", (3376.89, 57.83), None, (("False", "Set Position.001", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input", "Curve CP"), )),
            "Switch.002": ("GeometryNodeSwitch", (132.28, -89.15), "Frame.006", (("False", "Reroute.031", "Output"), ("Switch", "Compare.008", "Result"), ("True", "Reroute.025", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (122.37, -81.77), "Frame.011", (("False", "Group.009", "Scaled Basis"), ("Switch", "Reroute.032", "Output"), ("True", "Group.005", "Scaled Basis"), )),
            "Switch.004": ("GeometryNodeSwitch", (1342.43, -35.82), "Frame.008", (("False", "Reroute.003", "Output"), ("Switch", "Reroute.015", "Output"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.011": ("GeometryNodeSwitch", (132.91, -128.12), "Frame.006", (("False", "Reroute.025", "Output"), ("Switch", "Compare.008", "Result"), ("True", "Reroute.031", "Output"), )),
            "Switch.012": ("GeometryNodeSwitch", (1013.79, -30.09), "Frame.010", (("False", "Math.012", "Value"), ("Switch", "Compare.006", "Result"), ("True", "Math.013", "Value"), )),
            "Switch.013": ("GeometryNodeSwitch", (123.26, -192.56), "Frame.011", (("False", "Reroute.029", "Output"), ("Switch", "Reroute.023", "Output"), )),
            "Switch.014": ("GeometryNodeSwitch", (123.33, -257.52), "Frame.011", (("False", "Group.009", "Start (Pseudo angle)"), ("Switch", "Reroute.023", "Output"), ("True", "Switch.012", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (-383.46, -300.87), None, (("Curve CP", "Reroute.016", "Output"), )),
        }