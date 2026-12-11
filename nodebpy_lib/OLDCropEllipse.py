import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.SPEllipseArcInfo import SPEllipseArcInfo
from nodebpy_lib.SPEllipseInfo import SPEllipseInfo
from nodebpy_lib.evaluate.SPEvaluateCircleAtParameter import SPEvaluateCircleAtParameter
from nodebpy_lib.evaluate.SPEvaluateEllipseAtParameter import SPEvaluateEllipseAtParameter
from nodebpy_lib.utils.SPArcRangeProportion import SPArcRangeProportion
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint


class OLDCropEllipse(CustomGeometryGroup):
    _name = "OLD Crop Ellipse"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_crop_ellipse", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_cp = tree.inputs.geometry("Curve CP")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        curve_cp_1 = tree.outputs.geometry("Curve CP")

        with g.Frame("Is full"):
            domain_size = g.DomainSize(curve_cp).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = g.Compare.integer.equal(domain_size.o.point_count, 3)
        sp_arc_info = SPArcInfo().props(width=189.2)
        sp_arc_range_proportion = SPArcRangeProportion(**{"Start Angle": sp_arc_info.o.start_angle}, Range=sp_arc_info.o.angle_range).props(width=230.81)
        _sp_evaluate_circle_at_parameter = SPEvaluateCircleAtParameter(**{"Scaled Basis": sp_arc_info.o.scaled_basis, "Parameter (pseudo angle)": sp_arc_range_proportion}).props(width=216.78)
        math_1 = (1.0 - end_1).props(hide=True)
        reroute = g.Reroute(input=compare.o.result).props(width=19.0)
        with g.Frame():
            boolean_math = g.Compare.float.equal(g.Reroute(input=end_1).props(width=19.0), 1.0, 0.0).o.result & g.Compare.float.equal(g.Reroute(input=end_2).props(width=19.0), 1.0, 0.0)
        reroute_1 = g.Reroute(input=compare.o.result).props(width=19.0)
        reroute_2 = g.Reroute(input=curve_cp).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        with g.Frame("Topology"):
            index = g.Index()
            reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_4).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            boolean_math_1 = g.Compare.integer.equal(index, 0).o.result | g.Compare.integer.equal(index, domain_size_1.o.point_count - 1)
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            curve_to_mesh = ((g.ExtrudeMesh.vertices(reroute_5, boolean_math_1).props(hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
            switch = reroute_1.o.output.switch.geometry(reroute_5, curve_to_mesh)
            g.Frame("Full ellipse").props(width=988.12, height=433.62)
        reroute_6 = g.Reroute(input=switch).props(width=19.0)
        with g.Frame("Positions"):
            position = g.Position()
            with g.Frame("Switch ends"):
                reroute_7 = g.Reroute(input=end_2).props(width=19.0)
                reroute_8 = g.Reroute(input=math_1).props(width=19.0)
                compare_1 = (reroute_8 > reroute_7).props(hide=True)
                switch_1 = compare_1.switch.float(reroute_8, reroute_7).props(hide=True)
                switch_2 = compare_1.switch.float(reroute_7, reroute_8).props(hide=True)
            reroute_9 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sp_ellipse_info = SPEllipseInfo(Input=reroute_9).props(width=256.72)
            sp_ellipse_arc_info = SPEllipseArcInfo(CP=reroute_9).props(width=252.5)
            reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            with g.Frame():
                sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": sp_ellipse_info.o.scaled_basis}).props(width=271.13)
                reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
                reroute_12 = g.Reroute(input=g.SampleIndex.point.float(reroute_11, sp_ellipse_parameter_of_point).props(hide=True).o.value).props(width=19.0)
                reroute_13 = g.Reroute(input=g.SampleIndex.point.float(reroute_11, sp_ellipse_parameter_of_point, 2).props(hide=True).o.value).props(width=19.0)
                math_2 = (math.tau - (reroute_12.o.output - reroute_13).props(width=100.0, hide=True)).props(hide=True)
                switch_3 = (reroute_12 > reroute_13).props(width=100.0, hide=True).switch.float((reroute_13.o.output - reroute_12).props(width=100.0, hide=True), math_2)
            with g.Frame():
                reroute_14 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_15 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
                switch_4 = reroute_14.o.output.switch.matrix(sp_ellipse_arc_info.o.scaled_basis, sp_ellipse_info.o.scaled_basis).props(hide=True)
                reroute_16 = g.Reroute(input=switch_4).props(width=19.0)
                switch_5 = reroute_15.o.output.switch.float(g.Reroute(input=sp_ellipse_arc_info.o.range_pseudo_angle).props(width=19.0), 6.28319).props(hide=True)
                switch_6 = reroute_15.o.output.switch.float(sp_ellipse_arc_info.o.start_pseudo_angle, switch_3).props(hide=True)
                sp_evaluate_ellipse_at_parameter = SPEvaluateEllipseAtParameter(**{"Scaled Basis": reroute_16}, Parameter=switch_1.mul_add(switch_5, switch_6).props(hide=True)).props(width=237.55)
                sp_evaluate_ellipse_at_parameter_1 = SPEvaluateEllipseAtParameter(**{"Scaled Basis": reroute_16}, Parameter=switch_2.mul_add(switch_5, switch_6).props(hide=True)).props(width=239.5)
            index_switch = g.IndexSwitch.vector(g.Index(), (sp_evaluate_ellipse_at_parameter, position, position, position, sp_evaluate_ellipse_at_parameter_1))
            set_position = reroute_6 >> g.SetPosition(position=index_switch)
        boolean_math.switch.geometry(set_position, curve_cp) >> curve_cp_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (260.66, -124.79), "Frame.001", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (723.34, -260.99), "Frame.008", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Compare": ("FunctionNodeCompare", (78.06, -30.35), "Frame.001", (("A", "Reroute.010", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (76.71, -206.26), "Frame.001", (("A", "Reroute.007", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (778.63, -91.85), "Frame.007", (("A", "Reroute.011", "Output"), ("B", "Reroute.006", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (255.77, -35.83), "Frame.005", (("A", "Domain Size", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (532.03, -242.67), "Frame.008", (("A", "Index.002", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (528.75, -402.89), "Frame.008", (("A", "Index.002", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.007": ("FunctionNodeCompare", (172.05, -42.25), "Frame.003", (("A", "Reroute.014", "Output"), ("B", "Reroute.008", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (915.12, -385.61), "Frame.008", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.09, -157.81), "Frame.005", (("Geometry", "Group Input", "Curve CP"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (193.81, -441.21), "Frame.008", (("Geometry", "Reroute.013", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (921.2, -279.05), "Frame.008", (("Mesh", "Reroute.003", "Output"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Frame": ("NodeFrame", (133.61, -176.55), "Frame.008", ()),
            "Frame.001": ("NodeFrame", (2742.54, 406.59), None, ()),
            "Frame.002": ("NodeFrame", (1632.21, -163.89), "Frame.009", ()),
            "Frame.003": ("NodeFrame", (575.74, -36.04), "Frame.009", ()),
            "Frame.005": ("NodeFrame", (-669.71, 378.56), None, ()),
            "Frame.007": ("NodeFrame", (482.96, -544.01), "Frame.009", ()),
            "Frame.008": ("NodeFrame", (598.41, -1052.96), None, ()),
            "Frame.009": ("NodeFrame", (-122.96, -110.34), None, ()),
            "Group": ("GeometryNodeGroup", (597.39, -30.42), "Frame.002", (("Parameter", "Math.002", "Value"), ("Scaled Basis", "Reroute.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1191.11, 85.81), None, ()),
            "Group Output": ("NodeGroupOutput", (3576.54, 0.02), None, (("Curve CP", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (2227.49, -1165.32), None, ()),
            "Group.002": ("GeometryNodeGroup", (599.52, -168.18), "Frame.002", (("Parameter", "Math.008", "Value"), ("Scaled Basis", "Reroute.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (56.13, -551.14), "Frame.009", (("Input", "Reroute.018", "Output"), )),
            "Group.004": ("GeometryNodeGroup", (2787.23, -1090.71), None, (("Parameter (pseudo angle)", "Group.005", "Parameter (pseudo angle)"), ("Scaled Basis", "Group.001", "Scaled Basis"), )),
            "Group.005": ("GeometryNodeGroup", (2475.47, -1306.21), None, (("Range", "Group.001", "Angle Range"), ("Start Angle", "Group.001", "Start Angle"), )),
            "Group.007": ("GeometryNodeGroup", (60.91, -245.91), "Frame.009", (("CP", "Reroute.018", "Output"), )),
            "Group.020": ("GeometryNodeGroup", (203.75, -68.88), "Frame.007", (("Scaled Basis", "Group.003", "Scaled Basis"), ("Vector", "Position.003", "Position"), )),
            "Index": ("GeometryNodeInputIndex", (2551.83, -176.35), "Frame.009", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (2753.89, -156.8), "Frame.009", (("0", "Group", "Vector"), ("1", "Position.001", "Position"), ("2", "Position.001", "Position"), ("3", "Position.001", "Position"), ("4", "Group.002", "Vector"), ("Index", "Index", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (353.33, -330.87), "Frame.008", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (351.14, -410.7), "Frame.008", (("Value", "Domain Size.001", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (359.22, -124.65), "Frame.002", (("Value", "Switch.001", "Output"), ("Value#1", "Switch.008", "Output"), ("Value#2", "Switch.009", "Output"), )),
            "Math.004": ("ShaderNodeMath", (-703.33, -5.06), None, (("Value#1", "Group Input", "End 1"), )),
            "Math.005": ("ShaderNodeMath", (776.23, -126.11), "Frame.007", (("Value", "Reroute.006", "Output"), ("Value#1", "Reroute.011", "Output"), )),
            "Math.006": ("ShaderNodeMath", (892.87, -147.42), "Frame.007", (("Value#1", "Math.007", "Value"), )),
            "Math.007": ("ShaderNodeMath", (775.48, -162.44), "Frame.007", (("Value", "Reroute.011", "Output"), ("Value#1", "Reroute.006", "Output"), )),
            "Math.008": ("ShaderNodeMath", (362.86, -173.18), "Frame.002", (("Value", "Switch.006", "Output"), ("Value#1", "Switch.008", "Output"), ("Value#2", "Switch.009", "Output"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (913.33, -333.97), "Frame.008", (("Mesh", "Extrude Mesh", "Mesh"), )),
            "Position.001": ("GeometryNodeInputPosition", (2549.95, -273.37), "Frame.009", ()),
            "Position.003": ("GeometryNodeInputPosition", (29.97, -86.81), "Frame.007", ()),
            "Reroute": ("NodeReroute", (-128.07, -1150.64), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.001": ("NodeReroute", (554.37, -105.4), "Frame.002", (("Input", "Switch.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (1250.99, 299.0), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.003": ("NodeReroute", (800.55, -135.78), "Frame.008", (("Input", "Reroute.013", "Output"), )),
            "Reroute.004": ("NodeReroute", (38.84, -282.25), "Frame.002", (("Input", "Group.007", "Range (Pseudo Angle)"), )),
            "Reroute.005": ("NodeReroute", (495.74, -67.35), "Frame.007", (("Input", "Reroute.012", "Output"), )),
            "Reroute.006": ("NodeReroute", (731.82, -154.78), "Frame.007", (("Input", "Sample Index.013", "Value"), )),
            "Reroute.007": ("NodeReroute", (36.37, -229.12), "Frame.001", (("Input", "Group Input", "End 2"), )),
            "Reroute.008": ("NodeReroute", (35.21, -144.81), "Frame.003", (("Input", "Group Input", "End 2"), )),
            "Reroute.009": ("NodeReroute", (35.21, -246.3), "Frame.002", (("Input", "Reroute.017", "Output"), )),
            "Reroute.010": ("NodeReroute", (35.21, -206.93), "Frame.001", (("Input", "Group Input", "End 1"), )),
            "Reroute.011": ("NodeReroute", (750.93, -95.16), "Frame.007", (("Input", "Sample Index.009", "Value"), )),
            "Reroute.012": ("NodeReroute", (865.61, -520.9), "Frame.009", (("Input", "Reroute.018", "Output"), )),
            "Reroute.013": ("NodeReroute", (35.21, -122.22), "Frame.008", (("Input", "Reroute", "Output"), )),
            "Reroute.014": ("NodeReroute", (74.08, -41.06), "Frame.003", (("Input", "Math.004", "Value"), )),
            "Reroute.015": ("NodeReroute", (-115.38, -1125.03), None, (("Input", "Compare.003", "Result"), )),
            "Reroute.016": ("NodeReroute", (-342.65, -868.14), None, (("Input", "Group Input", "Curve CP"), )),
            "Reroute.017": ("NodeReroute", (41.82, -63.02), "Frame.002", (("Input", "Reroute.002", "Output"), )),
            "Reroute.018": ("NodeReroute", (35.21, -541.98), "Frame.009", (("Input", "Reroute.016", "Output"), )),
            "Reroute.019": ("NodeReroute", (2596.35, -1085.73), None, (("Input", "Switch.004", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (555.23, -90.41), "Frame.007", (("Geometry", "Reroute.005", "Output"), ("Value", "Group.020", "Parameter Angle"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (551.07, -140.37), "Frame.007", (("Geometry", "Reroute.005", "Output"), ("Value", "Group.020", "Parameter Angle"), )),
            "Set Position": ("GeometryNodeSetPosition", (2982.72, -117.84), "Frame.009", (("Geometry", "Reroute.019", "Output"), ("Position", "Index Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (3376.89, 57.83), None, (("False", "Set Position", "Geometry"), ("Switch", "Boolean Math", "Boolean"), ("True", "Group Input", "Curve CP"), )),
            "Switch.001": ("GeometryNodeSwitch", (171.15, -89.15), "Frame.003", (("False", "Reroute.014", "Output"), ("Switch", "Compare.007", "Result"), ("True", "Reroute.008", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (135.06, -63.72), "Frame.002", (("False", "Group.007", "Scaled Basis"), ("Switch", "Reroute.017", "Output"), ("True", "Group.003", "Scaled Basis"), )),
            "Switch.004": ("GeometryNodeSwitch", (1208.66, -35.9), "Frame.008", (("False", "Reroute.003", "Output"), ("Switch", "Reroute.015", "Output"), ("True", "Curve to Mesh.001", "Mesh"), )),
            "Switch.006": ("GeometryNodeSwitch", (171.78, -128.12), "Frame.003", (("False", "Reroute.008", "Output"), ("Switch", "Compare.007", "Result"), ("True", "Reroute.014", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (1057.81, -30.23), "Frame.007", (("False", "Math.005", "Value"), ("Switch", "Compare.002", "Result"), ("True", "Math.006", "Value"), )),
            "Switch.008": ("GeometryNodeSwitch", (135.96, -193.0), "Frame.002", (("False", "Reroute.004", "Output"), ("Switch", "Reroute.009", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (136.03, -257.96), "Frame.002", (("False", "Group.007", "Start (Pseudo angle)"), ("Switch", "Reroute.009", "Output"), ("True", "Switch.007", "Output"), )),
        }