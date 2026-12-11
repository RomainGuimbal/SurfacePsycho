from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCountOfCrown import SPCountOfCrown
from nodebpy_lib.SPCrownControlALTNormal import SPCrownControlALTNormal
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.SPGridCornersPosition import SPGridCornersPosition
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPQueenSurface(CustomGeometryGroup):
    _name = "SP - Queen Surface"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        with tree.inputs.panel("Ratio"):
            ratio_u = tree.inputs.vector("Ratio U", (0.1, 0.1), dimensions=2, min_value=-1.0, max_value=1.0)
            ratio_v = tree.inputs.vector("Ratio V", (0.1, 0.1), dimensions=2, min_value=-1.0, max_value=1.0)
        with tree.inputs.panel("Bias"):
            bias_u = tree.inputs.vector("Bias U", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0)
            bias_v = tree.inputs.vector("Bias V", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0)
        with tree.inputs.panel("Spread"):
            spread_u = tree.inputs.vector("Spread U", (0.0, 0.0), dimensions=2, min_value=0.0, max_value=1.0)
            spread_v = tree.inputs.vector("Spread V", (0.0, 0.0), dimensions=2, min_value=0.0, max_value=1.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted})
        sp_grid_corners_position = SPGridCornersPosition(CP=geometry, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count})
        combine_list = g.CombineList(item_0=sp_grid_corners_position.o.corner_0, item_1=sp_grid_corners_position.o.corner_1, item_2=sp_grid_corners_position.o.corner_2, item_3=sp_grid_corners_position.o.corner_3, data_type="VECTOR")
        construct_curves = g.ConstructCurves(positions=combine_list, curve_offsets=g.CombineList(item_0=0, item_4=4, data_type="INT"))
        with g.Frame():
            reroute = g.Reroute(input=sp_grid_corners_position.o.corner_1).props(width=19.0)
            reroute_1 = g.Reroute(input=sp_grid_corners_position.o.corner_2).props(width=19.0)
            reroute_2 = g.Reroute(input=sp_grid_corners_position.o.corner_0).props(width=19.0)
            reroute_3 = g.Reroute(input=sp_grid_corners_position.o.corner_3).props(width=19.0)
        sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=construct_curves)
        with g.Frame():
            sp_count_of_crown = SPCountOfCrown(Ratio=ratio_u.x, Spread=spread_u.x).props(width=195.33)
            sp_count_of_crown_1 = SPCountOfCrown(Ratio=ratio_u.y, Spread=spread_u.y).props(width=201.02)
            boolean_math = sp_count_of_crown.o.has_spread | sp_count_of_crown_1.o.has_spread
            integer_math = sp_count_of_crown.o.value.max(sp_count_of_crown_1.o.value)
            sp_count_of_crown_2 = SPCountOfCrown(Ratio=ratio_v.y, Spread=spread_v.y).props(width=192.07)
            sp_count_of_crown_3 = SPCountOfCrown(Ratio=ratio_v.x, Spread=spread_v.x).props(width=186.38)
            boolean_math_1 = sp_count_of_crown_3.o.has_spread | sp_count_of_crown_2.o.has_spread
            integer_math_1 = sp_count_of_crown_3.o.value.max(sp_count_of_crown_2.o.value)
        with g.Frame():
            with g.Frame():
                reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_5 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            with g.Frame():
                reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_9 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                reroute_10 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
                reroute_11 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_12 = g.Reroute(input=sp_mean_plane_of_curve.o.normal).props(width=19.0)
            sp_crown_control_alt_normal = SPCrownControlALTNormal(**{"End 1": reroute_10, "End 2": reroute_8}, Normal=reroute_12, Ratio=ratio_u.x, Bias=bias_u.x, Spread=spread_u.x, Config=integer_math, Input=boolean_math).props(width=180.0)
            sp_crown_control_alt_normal_1 = SPCrownControlALTNormal(**{"End 1": reroute_9, "End 2": reroute_11}, Normal=reroute_12, Ratio=ratio_u.y, Bias=bias_u.y, Spread=spread_u.y, Config=integer_math, Input=boolean_math).props(width=180.0)
            sp_crown_control_alt_normal_2 = SPCrownControlALTNormal(**{"End 1": reroute_4, "End 2": reroute_5}, Normal=reroute_12, Ratio=ratio_v.x, Bias=bias_v.x, Spread=spread_v.x, Config=integer_math_1, Input=boolean_math_1).props(width=180.0)
            sp_crown_control_alt_normal_3 = SPCrownControlALTNormal(**{"End 1": reroute_7, "End 2": reroute_6}, Normal=reroute_12, Ratio=ratio_v.y, Bias=bias_v.y, Spread=spread_v.y, Config=integer_math_1, Input=boolean_math_1).props(width=180.0)
        integer_math_2 = integer_math + 2
        reroute_13 = g.Reroute(input=integer_math_2).props(width=19.0)
        integer_math_3 = integer_math_1 + 2
        reroute_14 = g.Reroute(input=integer_math_3).props(width=19.0)
        with g.Frame("Corners"):
            reroute_15 = g.Reroute(input=g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=g.Reroute(input=reroute_3.o.output).props(width=19.0).o.output).props(width=19.0)
            uv_map = SPGridUVMap(**{"U Count": reroute_13, "V Count": reroute_14}).o.uv_map
            mix = uv_map.x.mix.vector(g.Reroute(input=reroute_2.o.output).props(width=19.0), g.Reroute(input=reroute.o.output).props(width=19.0))
            mix_1 = uv_map.y.mix.vector(mix, uv_map.x.mix.vector(reroute_16, reroute_15))
        with g.Frame():
            reroute_17 = g.Reroute(input=reroute_13.o.output).props(width=19.0)
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_17})
            integer_math_4 = ((reroute_17.o.output - 1).props(width=133.9, hide=True) - sp_grid_coordinates.o.index_u).props(hide=True)
            integer_math_5 = (g.Reroute(input=reroute_14.o.output).props(width=19.0).o.output - 1).props(width=133.9, hide=True)
            integer_math_6 = (integer_math_5 - sp_grid_coordinates.o.index_v).props(hide=True)
        with g.Frame("Su"):
            mix_2 = uv_map.y.mix.vector(sp_crown_control_alt_normal.o.position.point.at(sp_grid_coordinates.o.index_u), sp_crown_control_alt_normal_1.o.position.point.at(integer_math_4))
        with g.Frame("Sv"):
            mix_3 = uv_map.x.mix.vector(sp_crown_control_alt_normal_3.o.position.point.at(integer_math_6), sp_crown_control_alt_normal_2.o.position.point.at(sp_grid_coordinates.o.index_v))
        with g.Frame("Gordon Su + Sv - S_corners"):
            vector_math = ((mix_2 + mix_3).props(hide=True) - mix_1).props(hide=True)
        set_position = (
            SPGridMesh(**{"U Count": integer_math_2, "V Count": integer_math_3})
            >> g.SetPosition(position=vector_math)
        )
        (
            SPPassTrough(Geom=g.JoinGeometry((set_position, separate_geometry.o.selection)), All=geometry).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (307.99, -215.38), "Frame.004", (("Boolean", "Group.002", "Has Spread"), ("Boolean#1", "Group.003", "Has Spread"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (302.73, -617.31), "Frame.004", (("Boolean", "Group.001", "Has Spread"), ("Boolean#1", "Group", "Has Spread"), )),
            "Combine List": ("GeometryNodeCombineList", (-627.61, -122.9), None, (("0", "SP - Crown Control [Intern].004", "Corner 0"), ("1", "SP - Crown Control [Intern].004", "Corner 1"), ("2", "SP - Crown Control [Intern].004", "Corner 2"), ("3", "SP - Crown Control [Intern].004", "Corner 3"), )),
            "Combine List.001": ("GeometryNodeCombineList", (-446.18, -222.87), None, ()),
            "Construct Curves": ("GeometryNodeConstructCurves", (-262.94, -161.55), None, (("Curve Offsets", "Combine List.001", "List"), ("Positions", "Combine List", "List"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (30.25, -40.14), "Frame.010", (("Index", "Integer Math.016", "Value"), ("Value", "SP - Crown Control [Intern].006", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (30.25, -36.23), "Frame.008", (("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), ("Value", "SP - Crown Control [Intern]", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (30.25, -163.4), "Frame.008", (("Index", "Integer Math.018", "Value"), ("Value", "SP - Crown Control [Intern].003", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (30.25, -169.85), "Frame.010", (("Index", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), ("Value", "SP - Crown Control [Intern].005", "Position"), )),
            "Frame": ("NodeFrame", (-988.41, -912.71), None, ()),
            "Frame.001": ("NodeFrame", (2301.88, -945.71), None, ()),
            "Frame.002": ("NodeFrame", (1284.35, -454.2), None, ()),
            "Frame.003": ("NodeFrame", (1139.54, -1203.04), None, ()),
            "Frame.004": ("NodeFrame", (-634.76, -897.35), None, ()),
            "Frame.005": ("NodeFrame", (111.92, -964.59), None, ()),
            "Frame.006": ("NodeFrame", (-54.9, -625.56), None, ()),
            "Frame.007": ("NodeFrame", (38.74, -600.32), "Frame.005", ()),
            "Frame.008": ("NodeFrame", (1734.35, -1003.73), None, ()),
            "Frame.009": ("NodeFrame", (30.18, -30.18), "Frame.005", ()),
            "Frame.010": ("NodeFrame", (1734.35, -1332.49), None, ()),
            "Group": ("GeometryNodeGroup", (29.95, -552.83), "Frame.004", (("Ratio", "Separate XYZ.002", "Y"), ("Spread", "Separate XYZ.004", "Y"), )),
            "Group Input": ("NodeGroupInput", (-1556.01, -860.69), None, ()),
            "Group Output": ("NodeGroupOutput", (3544.89, -427.17), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (35.65, -386.19), "Frame.004", (("Ratio", "Separate XYZ.002", "X"), ("Spread", "Separate XYZ.004", "X"), )),
            "Group.002": ("GeometryNodeGroup", (39.53, -30.41), "Frame.004", (("Ratio", "Separate XYZ.001", "X"), ("Spread", "Separate XYZ.003", "X"), )),
            "Group.003": ("GeometryNodeGroup", (33.83, -188.92), "Frame.004", (("Ratio", "Separate XYZ.001", "Y"), ("Spread", "Separate XYZ.003", "Y"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (309.38, -484.8), "Frame.004", (("Value", "Group.001", "Value"), ("Value#1", "Group", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (324.68, -432.73), None, (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (308.65, -77.57), "Frame.004", (("Value", "Group.002", "Value"), ("Value#1", "Group.003", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (335.14, -300.81), None, (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (249.79, -206.52), "Frame.003", (("Value", "Integer Math.017", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index V"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (253.7, -167.11), "Frame.003", (("Value", "Reroute.007", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (236.61, -73.73), "Frame.003", (("Value", "Integer Math.019", "Value"), ("Value#1", "SP - Raise or Lower Degree Bezier Patch.007", "Index U"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (240.52, -34.32), "Frame.003", (("Value", "Reroute.008", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3095.28, -375.19), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Set Position", "Geometry"), )),
            "Mix": ("ShaderNodeMix", (267.77, -47.7), "Frame.008", (("A#1", "Evaluate at Index.001", "Value"), ("B#1", "Evaluate at Index.002", "Value"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.001": ("ShaderNodeMix", (260.81, -35.97), "Frame.010", (("A#1", "Evaluate at Index", "Value"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.002": ("ShaderNodeMix", (469.07, -88.3), "Frame.002", (("A#1", "Reroute.013", "Output"), ("B#1", "Reroute", "Output"), ("Factor", "Separate XYZ", "X"), )),
            "Mix.003": ("ShaderNodeMix", (691.21, -98.72), "Frame.002", (("A#1", "Mix.002", "Result#1"), ("B#1", "Mix.004", "Result#1"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.004": ("ShaderNodeMix", (472.32, -293.44), "Frame.002", (("A#1", "Reroute.009", "Output"), ("B#1", "Reroute.014", "Output"), ("Factor", "Separate XYZ", "X"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1661.32, -420.85), None, ()),
            "Reroute": ("NodeReroute", (360.96, -302.61), "Frame.002", (("Input", "Reroute.020", "Output"), )),
            "Reroute.001": ("NodeReroute", (127.7, -285.38), "Frame.005", (("Input", "SP - Crown Control [Intern].001", "Normal"), )),
            "Reroute.002": ("NodeReroute", (55.61, -57.48), "Frame.007", (("Input", "Reroute.024", "Output"), )),
            "Reroute.003": ("NodeReroute", (65.81, -35.21), "Frame.007", (("Input", "Reroute.020", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -102.03), "Frame.007", (("Input", "Reroute.026", "Output"), )),
            "Reroute.005": ("NodeReroute", (934.49, -930.5), None, (("Input", "Integer Math.003", "Value"), )),
            "Reroute.006": ("NodeReroute", (933.9, -960.13), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.007": ("NodeReroute", (35.21, -172.97), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.008": ("NodeReroute", (50.4, -153.35), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.009": ("NodeReroute", (344.95, -363.84), "Frame.002", (("Input", "Reroute.012", "Output"), )),
            "Reroute.010": ("NodeReroute", (45.41, -79.76), "Frame.007", (("Input", "Reroute.025", "Output"), )),
            "Reroute.011": ("NodeReroute", (35.21, -104.34), "Frame.009", (("Input", "Reroute.026", "Output"), )),
            "Reroute.012": ("NodeReroute", (279.16, -402.33), "Frame.002", (("Input", "Reroute.026", "Output"), )),
            "Reroute.013": ("NodeReroute", (366.48, -256.53), "Frame.002", (("Input", "Reroute.025", "Output"), )),
            "Reroute.014": ("NodeReroute", (329.47, -405.91), "Frame.002", (("Input", "Reroute.015", "Output"), )),
            "Reroute.015": ("NodeReroute", (291.42, -359.87), "Frame.002", (("Input", "Reroute.024", "Output"), )),
            "Reroute.016": ("NodeReroute", (51.84, -58.25), "Frame.009", (("Input", "Reroute.020", "Output"), )),
            "Reroute.017": ("NodeReroute", (60.16, -35.21), "Frame.009", (("Input", "Reroute.025", "Output"), )),
            "Reroute.019": ("NodeReroute", (43.53, -81.29), "Frame.009", (("Input", "Reroute.024", "Output"), )),
            "Reroute.020": ("NodeReroute", (47.99, -70.26), "Frame.006", (("Input", "SP - Crown Control [Intern].004", "Corner 1"), )),
            "Reroute.024": ("NodeReroute", (43.87, -120.25), "Frame.006", (("Input", "SP - Crown Control [Intern].004", "Corner 2"), )),
            "Reroute.025": ("NodeReroute", (46.58, -35.21), "Frame.006", (("Input", "SP - Crown Control [Intern].004", "Corner 0"), )),
            "Reroute.026": ("NodeReroute", (35.21, -161.7), "Frame.006", (("Input", "SP - Crown Control [Intern].004", "Corner 3"), )),
            "SP - Crown Control [Intern]": ("GeometryNodeGroup", (171.78, -49.39), "Frame.005", (("Bias", "Separate XYZ.005", "X"), ("Config", "Integer Math.002", "Value"), ("End 1", "Reroute.017", "Output"), ("End 2", "Reroute.016", "Output"), ("Input", "Boolean Math", "Boolean"), ("Normal", "Reroute.001", "Output"), ("Ratio", "Separate XYZ.001", "X"), ("Spread", "Separate XYZ.003", "X"), )),
            "SP - Crown Control [Intern].001": ("GeometryNodeGroup", (-90.96, -183.4), None, (("Geometry", "Construct Curves", "Curves"), )),
            "SP - Crown Control [Intern].002": ("GeometryNodeGroup", (965.52, -310.22), None, (("U Count", "Integer Math.003", "Value"), ("V Count", "Integer Math.001", "Value"), )),
            "SP - Crown Control [Intern].003": ("GeometryNodeGroup", (162.44, -354.42), "Frame.005", (("Bias", "Separate XYZ.005", "Y"), ("Config", "Integer Math.002", "Value"), ("End 1", "Reroute.019", "Output"), ("End 2", "Reroute.011", "Output"), ("Input", "Boolean Math", "Boolean"), ("Normal", "Reroute.001", "Output"), ("Ratio", "Separate XYZ.001", "Y"), ("Spread", "Separate XYZ.003", "Y"), )),
            "SP - Crown Control [Intern].004": ("GeometryNodeGroup", (-919.37, -204.96), None, (("CP", "Group Input", "Geometry"), ("U Count", "SP - Crown Control [Intern].008", "U Count"), ("V Count", "SP - Crown Control [Intern].008", "V Count"), )),
            "SP - Crown Control [Intern].005": ("GeometryNodeGroup", (169.34, -649.81), "Frame.005", (("Bias", "Separate XYZ.006", "X"), ("Config", "Integer Math", "Value"), ("End 1", "Reroute.003", "Output"), ("End 2", "Reroute.002", "Output"), ("Input", "Boolean Math.001", "Boolean"), ("Normal", "Reroute.001", "Output"), ("Ratio", "Separate XYZ.002", "X"), ("Spread", "Separate XYZ.004", "X"), )),
            "SP - Crown Control [Intern].006": ("GeometryNodeGroup", (170.61, -934.72), "Frame.005", (("Bias", "Separate XYZ.006", "Y"), ("Config", "Integer Math", "Value"), ("End 1", "Reroute.004", "Output"), ("End 2", "Reroute.010", "Output"), ("Input", "Boolean Math.001", "Boolean"), ("Normal", "Reroute.001", "Output"), ("Ratio", "Separate XYZ.002", "Y"), ("Spread", "Separate XYZ.004", "Y"), )),
            "SP - Crown Control [Intern].008": ("GeometryNodeGroup", (-1097.7, -369.65), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (3314.64, -415.96), None, (("All", "Group Input", "Geometry"), ("Geom", "Join Geometry", "Geometry"), )),
            "SP - Raise or Lower Degree Bezier Patch.007": ("GeometryNodeGroup", (74.96, -76.97), "Frame.003", (("U Count", "Reroute.008", "Output"), )),
            "SP - Raise or Lower Degree Bezier Patch.009": ("GeometryNodeGroup", (30.26, -36.28), "Frame.002", (("U Count", "Reroute.005", "Output"), ("V Count", "Reroute.006", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1339.77, -396.87), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (240.6, -68.02), "Frame.002", (("Vector", "SP - Raise or Lower Degree Bezier Patch.009", "UV Map"), )),
            "Separate XYZ.001": ("ShaderNodeSeparateXYZ", (30.3, -30.21), "Frame", (("Vector", "Group Input", "Ratio U"), )),
            "Separate XYZ.002": ("ShaderNodeSeparateXYZ", (30.3, -149.21), "Frame", (("Vector", "Group Input", "Ratio V"), )),
            "Separate XYZ.003": ("ShaderNodeSeparateXYZ", (30.3, -523.41), "Frame", (("Vector", "Group Input", "Spread U"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (30.3, -642.41), "Frame", (("Vector", "Group Input", "Spread V"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (33.26, -268.21), "Frame", (("Vector", "Group Input", "Bias U"), )),
            "Separate XYZ.006": ("ShaderNodeSeparateXYZ", (33.26, -387.21), "Frame", (("Vector", "Group Input", "Bias V"), )),
            "Set Position": ("GeometryNodeSetPosition", (2863.67, -337.92), None, (("Geometry", "SP - Crown Control [Intern].002", "Mesh"), ("Position", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (30.2, -40.07), "Frame.001", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Mix.003", "Result#1"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (33.31, -83.46), "Frame.001", (("Vector", "Mix", "Result#1"), ("Vector#1", "Mix.001", "Result#1"), )),
        }