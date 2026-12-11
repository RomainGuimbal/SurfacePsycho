from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.NormalDistribution import NormalDistribution


class SPGraphStatistics(CustomGeometryGroup):
    _name = "SP - Graph Statistics"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_graph_statistics", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        attribute = tree.inputs.float("Attribute", 0.0, hide_value=True)
        range = tree.inputs.float("Range", 0.1, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=attribute)
        with g.Frame("Target"):
            transform_geometry = g.TransformGeometry(geometry=g.CurveLine(end=(0.0, 0.3, 0.0)), translation=g.CombineXYZ()).props(width=140.0)
        math_1 = range / 2.0
        reroute = g.Reroute(input=attribute_statistic.o.variance).props(width=19.0)
        reroute_1 = g.Reroute(input=math_1 * -1.0).props(width=19.0)
        reroute_2 = g.Reroute(input=math_1).props(width=19.0)
        reroute_3 = g.Reroute(input=attribute_statistic.o.mean).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=g.Value(0.00002).props(width=201.91).o.value / range).props(width=19.0)
        with g.Frame("Normal dist"):
            normal_distribution = NormalDistribution(x=g.SplineParameter().o.factor.map_range(to_min=reroute_1, to_max=reroute_2), Mean=reroute_3, Variance=reroute).props(width=223.48)
            combine_xyz = g.CombineXYZ(y=normal_distribution.o.value * reroute_5)
        with g.Frame():
            curve_line = g.CurveLine(start=(-0.5, 0.0, 0.0), end=(0.5, 0.0, 0.0))
            set_position = (
                g.ResampleCurve(curve=curve_line, count=64, keep_last_segment=False)
                >> g.SetSplineType.catmull_rom()
                >> g.SetPosition(offset=combine_xyz)
            )
            join_geometry = g.JoinGeometry((curve_line, set_position)).props(hide=True)
        value = g.Value(-0.03)
        with g.Frame():
            string = g.String("mm")
            join_strings = g.JoinStrings((g.String("Max :"), (attribute_statistic.o.max * 1000.0).to_string(5), string), delimiter=" ")
            string_to_curves = g.StringToCurves(string=join_strings, size=0.020000044, align_x="Right", pivot_point="Bottom Left").props(width=190.0)
            transform_geometry_1 = g.TransformGeometry(geometry=string_to_curves, translation=(0.5, 0.0, 0.0)).props(width=140.0)
            join_strings_1 = g.JoinStrings((g.String("Min :"), (attribute_statistic.o.min * 1000.0).to_string(5), string), delimiter=" ")
            string_to_curves_1 = g.StringToCurves(string=join_strings_1, size=0.02, pivot_point="Bottom Left").props(width=190.0)
            transform_geometry_2 = g.TransformGeometry(geometry=string_to_curves_1, translation=(-0.5, 0.0, 0.0)).props(width=140.0)
            transform_geometry_3 = g.TransformGeometry(geometry=g.JoinGeometry((transform_geometry_2, transform_geometry_1)).props(hide=True), translation=g.CombineXYZ(y=value)).props(width=140.0)
        with g.Frame("mean"):
            reroute_6 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            combine_xyz_1 = g.CombineXYZ(reroute_4.o.output.map_range(reroute_1, reroute_2, -0.5, 0.5, clamp=False))
            math_2 = NormalDistribution(x=reroute_6, Mean=reroute_6, Variance=reroute).props(width=223.48).o.value * reroute_5
            transform_geometry_4 = g.TransformGeometry(geometry=g.CurveLine(end=g.CombineXYZ(y=math_2)), translation=combine_xyz_1).props(width=140.0)
            join_strings_2 = g.JoinStrings(((reroute_4.o.output * 1000.0).to_string(5), g.String("mm")), delimiter=" ")
            string_to_curves_2 = g.StringToCurves(string=join_strings_2, size=0.02, align_x="Center", pivot_point="Bottom Left").props(width=190.0)
            transform_geometry_5 = g.TransformGeometry(geometry=string_to_curves_2, translation=(combine_xyz_1.o.vector + g.CombineXYZ(y=value)).props(hide=True)).props(width=140.0)
            join_geometry_1 = g.JoinGeometry((transform_geometry_4, transform_geometry_5)).props(hide=True)
        join_geometry_2 = g.JoinGeometry((join_geometry_1, transform_geometry_3, transform_geometry, join_geometry))

        join_geometry_2 >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-1045.41, -29.32), None, (("Attribute", "Group Input", "Attribute"), ("Geometry", "Group Input", "Geometry"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (853.75, -110.57), "Frame", (("Y", "Math.008", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (858.82, -215.25), "Frame.004", (("X", "Map Range.001", "Result"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (395.34, -220.74), "Frame.003", ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (1368.5, -494.45), "Frame.004", (("Y", "Math.009", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (1550.44, -648.72), "Frame.002", (("Y", "Value.001", "Value"), )),
            "Combine XYZ.005": ("ShaderNodeCombineXYZ", (1157.78, -240.46), "Frame.004", (("Y", "Value.001", "Value"), )),
            "Curve Line": ("GeometryNodeCurvePrimitiveLine", (30.23, -30.01), "Frame.001", ()),
            "Curve Line.001": ("GeometryNodeCurvePrimitiveLine", (30.02, -36.22), "Frame.003", ()),
            "Curve Line.002": ("GeometryNodeCurvePrimitiveLine", (1540.12, -435.96), "Frame.004", (("End", "Combine XYZ.003", "Vector"), )),
            "Frame": ("NodeFrame", (334.59, -557.44), None, ()),
            "Frame.001": ("NodeFrame", (756.0, -199.06), None, ()),
            "Frame.002": ("NodeFrame", (-644.29, 1125.53), None, ()),
            "Frame.003": ("NodeFrame", (-287.47, 144.56), None, ()),
            "Frame.004": ("NodeFrame", (-326.65, -893.08), None, ()),
            "Group": ("GeometryNodeGroup", (418.18, -84.7), "Frame", (("Mean", "Reroute.003", "Output"), ("Variance", "Reroute", "Output"), ("x", "Map Range", "Result"), )),
            "Group Input": ("NodeGroupInput", (-1490.56, -387.8), None, ()),
            "Group Output": ("NodeGroupOutput", (2571.2, 56.82), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (854.41, -493.7), "Frame.004", (("Mean", "Reroute.006", "Output"), ("Variance", "Reroute", "Output"), ("x", "Reroute.006", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (977.56, -81.72), "Frame.001", (("Geometry", "Curve Line", "Curve"), ("Geometry", "Set Position", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2349.7, 32.8), None, (("Geometry", "Join Geometry", "Geometry"), ("Geometry", "Join Geometry.003", "Geometry"), ("Geometry", "Transform Geometry.002", "Geometry"), ("Geometry", "Transform Geometry.004", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (1536.99, -298.84), "Frame.002", (("Geometry", "Transform Geometry", "Geometry"), ("Geometry", "Transform Geometry.001", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1954.96, -272.21), "Frame.004", (("Geometry", "Transform Geometry.003", "Geometry"), ("Geometry", "Transform Geometry.005", "Geometry"), )),
            "Join Strings": ("GeometryNodeStringJoin", (381.07, -207.95), "Frame.004", (("Strings", "String", "String"), ("Strings", "Value to String.002", "String"), )),
            "Join Strings.001": ("GeometryNodeStringJoin", (606.88, -380.33), "Frame.002", (("Strings", "String.001", "String"), ("Strings", "String.002", "String"), ("Strings", "Value to String.001", "String"), )),
            "Join Strings.002": ("GeometryNodeStringJoin", (661.32, -611.14), "Frame.002", (("Strings", "String.001", "String"), ("Strings", "String.003", "String"), ("Strings", "Value to String", "String"), )),
            "Map Range": ("ShaderNodeMapRange", (232.01, -36.2), "Frame", (("To Max", "Reroute.002", "Output"), ("To Min", "Reroute.001", "Output"), ("Value", "Spline Parameter", "Factor"), )),
            "Map Range.001": ("ShaderNodeMapRange", (308.71, -461.46), "Frame.004", (("From Max", "Reroute.002", "Output"), ("From Min", "Reroute.001", "Output"), ("Value", "Reroute.009", "Output"), )),
            "Math": ("ShaderNodeMath", (-886.64, -763.98), None, (("Value", "Group Input", "Range"), )),
            "Math.001": ("ShaderNodeMath", (-680.36, -634.83), None, (("Value", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-60.71, -688.81), None, (("Value", "Value", "Value"), ("Value#1", "Group Input", "Range"), )),
            "Math.003": ("ShaderNodeMath", (30.37, -161.34), "Frame.004", (("Value", "Reroute.009", "Output"), )),
            "Math.004": ("ShaderNodeMath", (30.36, -505.96), "Frame.002", (("Value", "Attribute Statistic", "Min"), )),
            "Math.005": ("ShaderNodeMath", (35.77, -660.94), "Frame.002", (("Value", "Attribute Statistic", "Max"), )),
            "Math.008": ("ShaderNodeMath", (670.13, -101.06), "Frame", (("Value", "Group", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.009": ("ShaderNodeMath", (1167.89, -523.87), "Frame.004", (("Value", "Group.001", "Value"), ("Value#1", "Reroute.005", "Output"), )),
            "Reroute": ("NodeReroute", (-242.4, -387.77), None, (("Input", "Attribute Statistic", "Variance"), )),
            "Reroute.001": ("NodeReroute", (-490.0, -826.69), None, (("Input", "Math.001", "Value"), )),
            "Reroute.002": ("NodeReroute", (-491.89, -852.1), None, (("Input", "Math", "Value"), )),
            "Reroute.003": ("NodeReroute", (-186.7, -541.67), None, (("Input", "Attribute Statistic", "Mean"), )),
            "Reroute.005": ("NodeReroute", (142.95, -747.81), None, (("Input", "Math.002", "Value"), )),
            "Reroute.006": ("NodeReroute", (816.35, -537.89), "Frame.004", (("Input", "Reroute.003", "Output"), )),
            "Reroute.009": ("NodeReroute", (-103.49, -926.28), None, (("Input", "Reroute.003", "Output"), )),
            "Resample Curve": ("GeometryNodeResampleCurve", (390.49, -136.59), "Frame.001", (("Curve", "Curve Line", "Curve"), )),
            "Set Position": ("GeometryNodeSetPosition", (750.19, -135.3), "Frame.001", (("Geometry", "Set Spline Type.002", "Curve"), ("Offset", "Combine XYZ", "Vector"), )),
            "Set Spline Type.002": ("GeometryNodeCurveSplineType", (570.42, -135.08), "Frame.001", (("Curve", "Resample Curve", "Curve"), )),
            "Spline Parameter": ("GeometryNodeSplineParameter", (30.42, -113.54), "Frame", ()),
            "String": ("FunctionNodeInputString", (189.5, -312.08), "Frame.004", ()),
            "String to Curves": ("GeometryNodeStringToCurves", (841.47, -424.66), "Frame.002", (("String", "Join Strings.002", "String"), )),
            "String to Curves.001": ("GeometryNodeStringToCurves", (849.84, -30.22), "Frame.002", (("String", "Join Strings.001", "String"), )),
            "String to Curves.002": ("GeometryNodeStringToCurves", (561.11, -36.29), "Frame.004", (("String", "Join Strings", "String"), )),
            "String.001": ("FunctionNodeInputString", (441.75, -774.92), "Frame.002", ()),
            "String.002": ("FunctionNodeInputString", (230.35, -345.86), "Frame.002", ()),
            "String.003": ("FunctionNodeInputString", (236.46, -573.61), "Frame.002", ()),
            "Transform Geometry": ("GeometryNodeTransform", (1209.31, -501.27), "Frame.002", (("Geometry", "String to Curves", "Curve Instances"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (1216.15, -96.42), "Frame.002", (("Geometry", "String to Curves.001", "Curve Instances"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (1756.77, -247.48), "Frame.002", (("Geometry", "Join Geometry.002", "Geometry"), ("Translation", "Combine XYZ.004", "Vector"), )),
            "Transform Geometry.003": ("GeometryNodeTransform", (1345.62, -95.32), "Frame.004", (("Geometry", "String to Curves.002", "Curve Instances"), ("Translation", "Vector Math", "Vector"), )),
            "Transform Geometry.004": ("GeometryNodeTransform", (644.89, -122.14), "Frame.003", (("Geometry", "Curve Line.001", "Curve"), ("Translation", "Combine XYZ.002", "Vector"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (1733.8, -305.34), "Frame.004", (("Geometry", "Curve Line.002", "Curve"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Value": ("ShaderNodeValue", (-320.98, -692.66), None, ()),
            "Value to String": ("FunctionNodeValueToString", (420.96, -608.24), "Frame.002", (("Value", "Math.005", "Value"), )),
            "Value to String.001": ("FunctionNodeValueToString", (413.95, -330.87), "Frame.002", (("Value", "Math.004", "Value"), )),
            "Value to String.002": ("FunctionNodeValueToString", (201.01, -170.97), "Frame.004", (("Value", "Math.003", "Value"), )),
            "Value.001": ("ShaderNodeValue", (-40.92, -575.17), None, ()),
            "Vector Math": ("ShaderNodeVectorMath", (1187.83, -201.16), "Frame.004", (("Vector", "Combine XYZ.001", "Vector"), ("Vector#1", "Combine XYZ.005", "Vector"), )),
        }