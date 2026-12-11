from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CheckEndpointsDistanceForTolerance import CheckEndpointsDistanceForTolerance
from nodebpy_lib.SPBezierClippingIntern import SPBezierClippingIntern


class SPBezierClippingSingleIntersection(CustomGeometryGroup):
    _name = "SP - Bezier Clipping single intersection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_bezier_clipping_single_intersection", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve_1 = tree.inputs.geometry("Curve 1")
        curve_2 = tree.inputs.geometry("Curve 2")
        iterations = tree.inputs.integer("Iterations", 0)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0)
        curve_1_1 = tree.outputs.geometry("Curve 1")
        curve_2_1 = tree.outputs.geometry("Curve 2")
        intersects = tree.outputs.boolean("Intersects")
        achieved_tolerance = tree.outputs.boolean("Achieved tolerance")
        curve_1_range = tree.outputs.float("Curve 1 Range")
        curve_1_min = tree.outputs.float("Curve 1 Min")
        curve_1_max = tree.outputs.float("Curve 1 Max")
        curve_2_range = tree.outputs.float("Curve 2 Range")
        curve_2_min = tree.outputs.float("Curve 2 Min")
        curve_2_max = tree.outputs.float("Curve 2 Max")

        reroute = g.Reroute(input=g.Reroute(input=tolerance_exponent).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_1 = g.Reroute(input=curve_1).props(width=19.0)
            domain_size = g.DomainSize(reroute_1).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh = ((g.TransformGeometry(geometry=reroute_1, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute_2 = g.Reroute(input=g.Reroute(input=domain_size.o.edge_count).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            reroute_3 = g.Reroute(input=curve_2).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_3).props(hide_outputs=["Point Count", "Face Count", "Face Corner Count"])
            curve_to_mesh_1 = ((g.TransformGeometry(geometry=reroute_3, scale=(1.0, 1.0, 0.0)).props(width=140.0, hide=True) >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute_4 = g.Reroute(input=g.Reroute(input=domain_size_1.o.edge_count).props(width=19.0).o.output).props(width=19.0)
        repeat_zone = g.RepeatZone(iterations)
        no_intersection = repeat_zone.items.boolean(name="No intersection")
        achieved_tolerance_1 = repeat_zone.items.boolean(name="Achieved tolerance")
        curve_1_2 = repeat_zone.items.geometry(curve_to_mesh, "Curve 1")
        curve_2_2 = repeat_zone.items.geometry(curve_to_mesh_1, "Curve 2")
        curve_1_range_1 = repeat_zone.items.float(1.0, "Curve 1 Range")
        curve_1_min_1 = repeat_zone.items.float(name="Curve 1 Min")
        curve_1_max_1 = repeat_zone.items.float(1.0, "Curve 1 Max")
        curve_2_range_1 = repeat_zone.items.float(1.0, "Curve 2 Range")
        curve_2_min_1 = repeat_zone.items.float(name="Curve 2 Min")
        curve_2_max_1 = repeat_zone.items.float(1.0, "Curve 2 Max")
        reroute_5 = g.Reroute(input=no_intersection.current).props(width=19.0)
        with g.Frame("Clip"):
            reroute_6 = g.Reroute(input=curve_1_2.current).props(width=19.0)
            sp_bezier_clipping_intern = SPBezierClippingIntern(**{"To Clip": g.Reroute(input=curve_2_2.current).props(width=19.0), "Which Clips": reroute_6})
            sp_bezier_clipping_intern_1 = SPBezierClippingIntern(**{"To Clip": reroute_6, "Which Clips": sp_bezier_clipping_intern})
        with g.Frame():
            reroute_7 = g.Reroute(input=curve_1_range_1.current).props(width=19.0)
            reroute_8 = g.Reroute(input=sp_bezier_clipping_intern_1.o.min).props(width=19.0)
            math_1 = ((reroute_8.o.output * reroute_7).props(width=100.0, hide=True) + g.Reroute(input=curve_1_min_1.current).props(width=19.0)).props(hide=True)
            reroute_9 = g.Reroute(input=sp_bezier_clipping_intern_1.o.max).props(width=19.0)
            math_2 = ((reroute_9.o.output - reroute_8).props(width=100.0, hide=True) * reroute_7).props(hide=True)
            math_3 = ((reroute_9.o.output - 1.0).props(width=100.0, hide=True) * reroute_7).props(width=100.0, hide=True)
            math_4 = (g.Reroute(input=curve_1_max_1.current).props(width=19.0).o.output + math_3).props(hide=True)
        with g.Frame():
            reroute_10 = g.Reroute(input=curve_2_range_1.current).props(width=19.0)
            reroute_11 = g.Reroute(input=sp_bezier_clipping_intern.o.min).props(width=19.0)
            math_5 = ((reroute_11.o.output * reroute_10).props(width=100.0, hide=True) + g.Reroute(input=curve_2_min_1.current).props(width=19.0)).props(hide=True)
            reroute_12 = g.Reroute(input=sp_bezier_clipping_intern.o.max).props(width=19.0)
            math_6 = ((reroute_12.o.output - reroute_11).props(width=100.0, hide=True) * reroute_10).props(hide=True)
            math_7 = ((reroute_12.o.output - 1.0).props(width=100.0, hide=True) * reroute_10).props(width=100.0, hide=True)
            math_8 = (g.Reroute(input=curve_2_max_1.current).props(width=19.0).o.output + math_7).props(hide=True)
        with g.Frame("Solved and no intersection"):
            boolean_math = (sp_bezier_clipping_intern_1.o.no_intersection | (sp_bezier_clipping_intern.o.no_intersection | reroute_5).props(hide=True)).props(hide=True)
        reroute_13 = g.Reroute(input=math_1).props(width=19.0)
        reroute_14 = g.Reroute(input=math_4).props(width=19.0)
        reroute_15 = g.Reroute(input=math_2).props(width=19.0)
        reroute_16 = g.Reroute(input=sp_bezier_clipping_intern.o.clipped).props(width=19.0)
        reroute_17 = g.Reroute(input=math_5).props(width=19.0)
        reroute_18 = g.Reroute(input=math_8).props(width=19.0)
        reroute_19 = g.Reroute(input=math_6).props(width=19.0)
        reroute_20 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
        reroute_21 = g.Reroute(input=g.Reroute(input=curve_1_min_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_22 = g.Reroute(input=g.Reroute(input=curve_1_max_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_23 = g.Reroute(input=g.Reroute(input=no_intersection.current).props(width=19.0).o.output).props(width=19.0)
        reroute_24 = g.Reroute(input=g.Reroute(input=curve_1_range_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_25 = g.Reroute(input=g.Reroute(input=curve_2_max_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_26 = g.Reroute(input=g.Reroute(input=curve_2_min_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_27 = g.Reroute(input=g.Reroute(input=curve_2_range_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_28 = g.Reroute(input=g.Reroute(input=curve_1_2.current).props(width=19.0).o.output).props(width=19.0)
        reroute_29 = g.Reroute(input=g.Reroute(input=curve_2_2.current).props(width=19.0).o.output).props(width=19.0)
        reroute_30 = g.Reroute(input=g.Reroute(input=achieved_tolerance_1.current).props(width=19.0).o.output).props(width=19.0)
        reroute_31 = g.Reroute(input=boolean_math).props(width=19.0)
        switch = sp_bezier_clipping_intern.o.no_intersection.switch.geometry(sp_bezier_clipping_intern_1, curve_1_2.current).props(hide=True)
        reroute_32 = g.Reroute(input=switch).props(width=19.0)
        check_endpoints_distance_for_tolerance = CheckEndpointsDistanceForTolerance(**{"Tolerance Exponent": reroute}, _named_links=[("Input", reroute_32), ("Input", reroute_16), ("Last Index", reroute_2), ("Last Index", reroute_4)]).props(width=259.01, hide=True)
        boolean_math_1 = (g.Reroute(input=achieved_tolerance_1.current).props(width=19.0).o.output | check_endpoints_distance_for_tolerance).props(width=100.0, hide=True)
        reroute_33 = g.Reroute(input=reroute_32.o.output).props(width=19.0)
        reroute_34 = g.Reroute(input=boolean_math_1).props(width=19.0)
        with g.Frame("Skip"):
            boolean_math_2 = (reroute_23.o.output | reroute_30).props(hide=True)
            switch_1 = boolean_math_2.switch.float(reroute_15, reroute_24).props(hide=True)
            switch_2 = boolean_math_2.switch.geometry(reroute_20, reroute_29).props(hide=True)
            switch_3 = boolean_math_2.switch.geometry(reroute_33, reroute_28).props(hide=True)
            switch_4 = boolean_math_2.switch.float(reroute_13, reroute_21).props(hide=True)
            switch_5 = boolean_math_2.switch.float(reroute_14, reroute_22).props(hide=True)
            switch_6 = boolean_math_2.switch.float(reroute_19, reroute_27).props(hide=True)
            switch_7 = boolean_math_2.switch.float(reroute_17, reroute_26).props(hide=True)
            switch_8 = boolean_math_2.switch.float(reroute_18, reroute_25).props(hide=True)
            switch_9 = boolean_math_2.switch.boolean(reroute_31, reroute_23).props(hide=True)
            switch_10 = boolean_math_2.switch.boolean(reroute_34, reroute_30).props(hide=True)
        switch_9 >> no_intersection.next
        switch_10 >> achieved_tolerance_1.next
        switch_3 >> curve_1_2.next
        switch_2 >> curve_2_2.next
        switch_1 >> curve_1_range_1.next
        switch_4 >> curve_1_min_1.next
        switch_5 >> curve_1_max_1.next
        switch_6 >> curve_2_range_1.next
        switch_7 >> curve_2_min_1.next
        switch_8 >> curve_2_max_1.next
        (~no_intersection.result).props(hide=True) >> intersects

        curve_1_2.result >> curve_1_1
        curve_2_2.result >> curve_2_1
        achieved_tolerance_1.result >> achieved_tolerance
        curve_1_range_1.result >> curve_1_range
        curve_1_min_1.result >> curve_1_min
        curve_1_max_1.result >> curve_1_max
        curve_2_range_1.result >> curve_2_range
        curve_2_min_1.result >> curve_2_min
        curve_2_max_1.result >> curve_2_max

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (30.21, -45.69), "Frame.003", (("Boolean", "Group.002", "No Intersection"), ("Boolean#1", "Reroute.019", "Output"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (186.69, -40.25), "Frame.003", (("Boolean", "Group.003", "No Intersection"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (30.04, -147.76), "Frame.004", (("Boolean", "Reroute.040", "Output"), ("Boolean#1", "Reroute.048", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (2170.82, -3.9), None, (("Boolean", "Repeat Output", "No intersection"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (735.94, 2.06), None, (("Boolean", "Reroute.035", "Output"), ("Boolean#1", "Group", "Boolean"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (81.25, -117.43), "Frame", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Curve to Mesh.002": ("GeometryNodeCurveToMesh", (72.33, -117.2), "Frame.002", (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (75.33, -162.18), "Frame", (("Geometry", "Reroute.028", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (76.09, -177.91), "Frame.002", (("Geometry", "Reroute.027", "Output"), )),
            "Frame": ("NodeFrame", (-1529.66, -566.42), None, ()),
            "Frame.002": ("NodeFrame", (-1528.69, -241.89), None, ()),
            "Frame.003": ("NodeFrame", (496.06, 128.47), None, ()),
            "Frame.004": ("NodeFrame", (1450.06, -35.91), None, ()),
            "Frame.005": ("NodeFrame", (-784.53, 433.62), None, ()),
            "Frame.009": ("NodeFrame", (-104.97, -65.86), None, ()),
            "Frame.010": ("NodeFrame", (-101.76, -310.83), None, ()),
            "Group": ("GeometryNodeGroup", (391.31, -19.37), None, (("Input", "Reroute.017", "Output"), ("Input#1", "Reroute.016", "Output"), ("Last Index", "Reroute.011", "Output"), ("Last Index#1", "Reroute.008", "Output"), ("Tolerance Exponent", "Reroute.010", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1756.82, -217.53), None, ()),
            "Group Output": ("NodeGroupOutput", (2340.16, 44.09), None, (("Achieved tolerance", "Repeat Output", "Achieved tolerance"), ("Curve 1", "Repeat Output", "Curve 1"), ("Curve 1 Max", "Repeat Output", "Curve 1 Max"), ("Curve 1 Min", "Repeat Output", "Curve 1 Min"), ("Curve 1 Range", "Repeat Output", "Curve 1 Range"), ("Curve 2", "Repeat Output", "Curve 2"), ("Curve 2 Max", "Repeat Output", "Curve 2 Max"), ("Curve 2 Min", "Repeat Output", "Curve 2 Min"), ("Curve 2 Range", "Repeat Output", "Curve 2 Range"), ("Intersects", "Boolean Math.003", "Boolean"), )),
            "Group.002": ("GeometryNodeGroup", (120.23, -36.1), "Frame.005", (("To Clip", "Reroute.034", "Output"), ("Which Clips", "Reroute.037", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (337.55, -98.65), "Frame.005", (("To Clip", "Reroute.037", "Output"), ("Which Clips", "Group.002", "Clipped"), )),
            "Math": ("ShaderNodeMath", (269.09, -86.95), "Frame.009", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.001": ("ShaderNodeMath", (269.78, -121.97), "Frame.009", (("Value", "Math.004", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Math.003": ("ShaderNodeMath", (132.6, -34.39), "Frame.009", (("Value", "Reroute.014", "Output"), ("Value#1", "Reroute.013", "Output"), )),
            "Math.004": ("ShaderNodeMath", (132.52, -67.89), "Frame.009", (("Value", "Reroute.013", "Output"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.005": ("ShaderNodeMath", (270.25, -158.13), "Frame.009", (("Value", "Reroute.021", "Output"), ("Value#1", "Math.006", "Value"), )),
            "Math.006": ("ShaderNodeMath", (91.92, -171.2), "Frame.009", (("Value", "Math.007", "Value"), ("Value#1", "Reroute.018", "Output"), )),
            "Math.007": ("ShaderNodeMath", (92.63, -135.99), "Frame.009", (("Value", "Reroute.014", "Output"), )),
            "Math.009": ("ShaderNodeMath", (273.33, -86.4), "Frame.010", (("Value", "Math.011", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.010": ("ShaderNodeMath", (273.14, -121.23), "Frame.010", (("Value", "Math.012", "Value"), ("Value#1", "Reroute.024", "Output"), )),
            "Math.011": ("ShaderNodeMath", (121.01, -39.13), "Frame.010", (("Value", "Reroute.023", "Output"), ("Value#1", "Reroute.022", "Output"), )),
            "Math.012": ("ShaderNodeMath", (121.69, -72.51), "Frame.010", (("Value", "Reroute.022", "Output"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.013": ("ShaderNodeMath", (270.95, -156.61), "Frame.010", (("Value", "Reroute.026", "Output"), ("Value#1", "Math.014", "Value"), )),
            "Math.014": ("ShaderNodeMath", (92.53, -173.22), "Frame.010", (("Value", "Math.015", "Value"), ("Value#1", "Reroute.025", "Output"), )),
            "Math.015": ("ShaderNodeMath", (90.07, -139.23), "Frame.010", (("Value", "Reroute.023", "Output"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (81.25, -82.92), "Frame", (("Mesh", "Transform Geometry.005", "Geometry"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (72.33, -82.69), "Frame.002", (("Mesh", "Transform Geometry.006", "Geometry"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1192.32, 97.91), None, (("Curve 1", "Curve to Mesh.002", "Mesh"), ("Curve 2", "Curve to Mesh.001", "Mesh"), ("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1983.69, 23.28), None, (("Achieved tolerance", "Switch.010", "Output"), ("Curve 1", "Switch", "Output"), ("Curve 1 Max", "Switch.005", "Output"), ("Curve 1 Min", "Switch.004", "Output"), ("Curve 1 Range", "Switch.001", "Output"), ("Curve 2", "Switch.002", "Output"), ("Curve 2 Max", "Switch.008", "Output"), ("Curve 2 Min", "Switch.007", "Output"), ("Curve 2 Range", "Switch.006", "Output"), ("No intersection", "Switch.009", "Output"), )),
            "Reroute": ("NodeReroute", (-1106.99, -429.35), None, (("Input", "Domain Size.002", "Edge Count"), )),
            "Reroute.001": ("NodeReroute", (-1106.99, -441.2), None, (("Input", "Domain Size.001", "Edge Count"), )),
            "Reroute.002": ("NodeReroute", (-1106.99, -453.06), None, (("Input", "Group Input", "Tolerance Exponent"), )),
            "Reroute.003": ("NodeReroute", (1310.57, -263.76), None, (("Input", "Math.010", "Value"), )),
            "Reroute.004": ("NodeReroute", (1310.57, -291.09), None, (("Input", "Math.013", "Value"), )),
            "Reroute.005": ("NodeReroute", (1310.57, -236.43), None, (("Input", "Math.009", "Value"), )),
            "Reroute.006": ("NodeReroute", (1310.57, -209.1), None, (("Input", "Math.005", "Value"), )),
            "Reroute.007": ("NodeReroute", (1310.57, -154.44), None, (("Input", "Math", "Value"), )),
            "Reroute.008": ("NodeReroute", (-558.01, -47.7), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.009": ("NodeReroute", (1310.57, -181.77), None, (("Input", "Math.001", "Value"), )),
            "Reroute.010": ("NodeReroute", (-557.83, -59.21), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.011": ("NodeReroute", (-559.96, -36.61), None, (("Input", "Reroute", "Output"), )),
            "Reroute.013": ("NodeReroute", (79.38, -58.96), "Frame.009", (("Input", "Group.003", "Min"), )),
            "Reroute.014": ("NodeReroute", (58.58, -38.12), "Frame.009", (("Input", "Group.003", "Max"), )),
            "Reroute.015": ("NodeReroute", (36.45, -101.73), "Frame.009", (("Input", "Repeat Input", "Curve 1 Min"), )),
            "Reroute.016": ("NodeReroute", (337.52, 254.05), None, (("Input", "Group.002", "Clipped"), )),
            "Reroute.017": ("NodeReroute", (338.29, 277.56), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.018": ("NodeReroute", (36.17, -77.01), "Frame.009", (("Input", "Repeat Input", "Curve 1 Range"), )),
            "Reroute.019": ("NodeReroute", (451.23, 41.45), None, (("Input", "Repeat Input", "No intersection"), )),
            "Reroute.021": ("NodeReroute", (35.21, -123.02), "Frame.009", (("Input", "Repeat Input", "Curve 1 Max"), )),
            "Reroute.022": ("NodeReroute", (79.38, -56.05), "Frame.010", (("Input", "Group.002", "Min"), )),
            "Reroute.023": ("NodeReroute", (58.58, -35.21), "Frame.010", (("Input", "Group.002", "Max"), )),
            "Reroute.024": ("NodeReroute", (36.45, -98.81), "Frame.010", (("Input", "Repeat Input", "Curve 2 Min"), )),
            "Reroute.025": ("NodeReroute", (36.17, -74.1), "Frame.010", (("Input", "Repeat Input", "Curve 2 Range"), )),
            "Reroute.026": ("NodeReroute", (35.21, -120.11), "Frame.010", (("Input", "Repeat Input", "Curve 2 Max"), )),
            "Reroute.027": ("NodeReroute", (35.21, -176.85), "Frame.002", (("Input", "Group Input", "Curve 1"), )),
            "Reroute.028": ("NodeReroute", (35.21, -127.49), "Frame", (("Input", "Group Input", "Curve 2"), )),
            "Reroute.030": ("NodeReroute", (1311.22, -121.92), None, (("Input", "Reroute.016", "Output"), )),
            "Reroute.033": ("NodeReroute", (1311.22, -94.59), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.034": ("NodeReroute", (42.98, -306.25), "Frame.005", (("Input", "Repeat Input", "Curve 2"), )),
            "Reroute.035": ("NodeReroute", (450.89, 20.34), None, (("Input", "Repeat Input", "Achieved tolerance"), )),
            "Reroute.036": ("NodeReroute", (1315.71, -64.78), None, (("Input", "Boolean Math.004", "Boolean"), )),
            "Reroute.037": ("NodeReroute", (35.21, -289.42), "Frame.005", (("Input", "Repeat Input", "Curve 1"), )),
            "Reroute.038": ("NodeReroute", (1213.47, -750.31), None, (("Input", "Reroute.055", "Output"), )),
            "Reroute.039": ("NodeReroute", (1213.47, -701.4), None, (("Input", "Reroute.049", "Output"), )),
            "Reroute.040": ("NodeReroute", (1213.47, -579.12), None, (("Input", "Reroute.051", "Output"), )),
            "Reroute.041": ("NodeReroute", (1213.47, -676.94), None, (("Input", "Reroute.052", "Output"), )),
            "Reroute.043": ("NodeReroute", (1213.47, -799.22), None, (("Input", "Reroute.053", "Output"), )),
            "Reroute.044": ("NodeReroute", (1213.47, -652.48), None, (("Input", "Reroute.057", "Output"), )),
            "Reroute.045": ("NodeReroute", (1213.47, -774.76), None, (("Input", "Reroute.054", "Output"), )),
            "Reroute.046": ("NodeReroute", (1213.47, -725.85), None, (("Input", "Reroute.050", "Output"), )),
            "Reroute.047": ("NodeReroute", (1213.47, -628.03), None, (("Input", "Reroute.056", "Output"), )),
            "Reroute.048": ("NodeReroute", (1213.47, -603.57), None, (("Input", "Reroute.058", "Output"), )),
            "Reroute.049": ("NodeReroute", (-499.61, -697.59), None, (("Input", "Repeat Input", "Curve 1 Min"), )),
            "Reroute.050": ("NodeReroute", (-504.8, -723.96), None, (("Input", "Repeat Input", "Curve 1 Max"), )),
            "Reroute.051": ("NodeReroute", (-461.17, -578.52), None, (("Input", "Repeat Input", "No intersection"), )),
            "Reroute.052": ("NodeReroute", (-494.67, -670.72), None, (("Input", "Repeat Input", "Curve 1 Range"), )),
            "Reroute.053": ("NodeReroute", (-521.17, -800.89), None, (("Input", "Repeat Input", "Curve 2 Max"), )),
            "Reroute.054": ("NodeReroute", (-515.5, -775.73), None, (("Input", "Repeat Input", "Curve 2 Min"), )),
            "Reroute.055": ("NodeReroute", (-510.1, -750.0), None, (("Input", "Repeat Input", "Curve 2 Range"), )),
            "Reroute.056": ("NodeReroute", (-476.87, -621.23), None, (("Input", "Repeat Input", "Curve 1"), )),
            "Reroute.057": ("NodeReroute", (-484.05, -645.99), None, (("Input", "Repeat Input", "Curve 2"), )),
            "Reroute.058": ("NodeReroute", (-468.23, -602.89), None, (("Input", "Repeat Input", "Achieved tolerance"), )),
            "Reroute.059": ("NodeReroute", (1315.71, -37.45), None, (("Input", "Boolean Math.001", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (264.28, -124.84), "Frame.004", (("False", "Reroute.033", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.047", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (264.28, -202.03), "Frame.004", (("False", "Reroute.007", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.041", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (264.28, -163.43), "Frame.004", (("False", "Reroute.030", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.044", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (44.18, 260.88), None, (("False", "Group.003", "Clipped"), ("Switch", "Group.002", "No Intersection"), ("True", "Repeat Input", "Curve 1"), )),
            "Switch.004": ("GeometryNodeSwitch", (264.28, -240.62), "Frame.004", (("False", "Reroute.009", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.039", "Output"), )),
            "Switch.005": ("GeometryNodeSwitch", (264.28, -279.22), "Frame.004", (("False", "Reroute.006", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.046", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (264.28, -317.81), "Frame.004", (("False", "Reroute.005", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.038", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (264.28, -356.41), "Frame.004", (("False", "Reroute.003", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.045", "Output"), )),
            "Switch.008": ("GeometryNodeSwitch", (264.28, -395.0), "Frame.004", (("False", "Reroute.004", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.043", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (261.77, -45.0), "Frame.004", (("False", "Reroute.059", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.040", "Output"), )),
            "Switch.010": ("GeometryNodeSwitch", (264.57, -83.53), "Frame.004", (("False", "Reroute.036", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.048", "Output"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (81.25, -49.4), "Frame", (("Geometry", "Reroute.028", "Output"), )),
            "Transform Geometry.006": ("GeometryNodeTransform", (72.33, -49.17), "Frame.002", (("Geometry", "Reroute.027", "Output"), )),
        }