from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.SPSegmentCorrectedNormals import SPSegmentCorrectedNormals
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPRaiseDegreeBezierSegment import SPRaiseDegreeBezierSegment
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex
from nodebpy_lib.utils.math_utils.SPAngleBetweenVectors import SPAngleBetweenVectors
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPPatchTangentToBezierSegment(CustomGeometryGroup):
    _name = "SP - Patch Tangent to Bezier Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_patch_tangent_to_bezier_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        target_geometry = tree.inputs.geometry("Target Geometry")
        flip_tangent = tree.inputs.boolean("Flip Tangent", False)
        self_count = tree.inputs.integer("Self Count", 0)
        continuity_level = tree.inputs.integer("Continuity Level", 0)
        angle_bias = tree.inputs.float("Angle Bias", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        with tree.inputs.panel("Prolongate"):
            prolongate_if_straight = tree.inputs.boolean("Prolongate if Straight", True, structure_type="SINGLE", force_non_field=True)
            wires = tree.inputs.geometry("Wires")
            index_in_curve = tree.inputs.integer("Index in curve", 0, description="For Prolongate")
        with tree.inputs.panel("FlatPatch"):
            is_flat_patch = tree.inputs.boolean("Is Flat Patch", False, structure_type="SINGLE", force_non_field=True)
            oriented = tree.inputs.boolean("Oriented", False, structure_type="SINGLE", force_non_field=True)
            orient_normal = tree.inputs.vector("Orient Normal", (0.0, 0.0, 0.0))
        geom_info = tree.outputs.bundle("Geom Info")

        reroute = g.Reroute(input=target_geometry).props(width=19.0)
        with g.Frame("Degree adjust"):
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            domain_size = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_raise_degree_bezier_segment = SPRaiseDegreeBezierSegment(Geometry=reroute_1, Iterations=0 - (domain_size.o.point_count - self_count).props(hide=True).min(0)).props(width=246.29)
            domain_size_1 = g.DomainSize(sp_raise_degree_bezier_segment).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute_2 = g.Reroute(input=sp_raise_degree_bezier_segment.o.geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=domain_size_1.o.point_count).props(width=19.0)
        reroute_4 = g.Reroute(input=oriented).props(width=19.0)
        reroute_5 = g.Reroute(input=prolongate_if_straight).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        reroute_8 = g.Reroute(input=g.Reroute(input=sp_raise_degree_bezier_segment.o.geometry).props(width=19.0).o.output).props(width=19.0)
        reroute_9 = g.Reroute(input=domain_size_1.o.point_count).props(width=19.0)
        with g.Frame():
            math_1 = (g.Index().o.index / (reroute_9.o.output - 1).props(hide=True)).props(hide=True)
        sp_segment_corrected_normals = SPSegmentCorrectedNormals(**{"Segment CP": reroute_7, "Parameter Support": reroute_7}, Parameter=math_1, **{"Segment Info": SPSegmentInfo(**{"Segment CP": reroute_2}).props(width=180.0)}, Axis=g.Reroute(input=orient_normal).props(width=19.0), **{"Is FlatPatch": g.Reroute(input=is_flat_patch).props(width=19.0), "Offset Angle": angle_bias}).props(width=258.69)
        reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
        with g.Frame():
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": g.Reroute(input=reroute_10.o.output).props(width=19.0)}, Index=g.Index())
        with g.Frame("V distance"):
            reroute_11 = g.Reroute(input=g.Reroute(input=continuity_level).props(width=19.0).o.output).props(width=19.0)
            integer_math = reroute_11.o.output.max(1)
            integer_math_1 = (integer_math + 1).props(hide=True)
            boolean_math = (g.Reroute(input=reroute_4.o.output).props(label="Orient", width=19.0).o.output ^ g.Reroute(input=flip_tangent).props(width=19.0)).props(hide=True)
            math_2 = (g.Index().props(hide=True).o.index // reroute_10).props(hide=True) / integer_math * boolean_math.switch.integer(1, -1)
            math_3 = math_2 / reroute_11
        with g.Frame("segment pos"):
            sample_index = g.SampleIndex.point.vector(reroute_8, g.Position(), sp_grid_coordinates.o.index_u)
        reroute_12 = g.Reroute(input=integer_math_1).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
        reroute_14 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
        reroute_15 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
        with g.Frame("Aligned to neigbors (straight segment only)"):
            with g.Frame():
                position = g.Position()
                reroute_16 = g.Reroute(input=wires).props(width=19.0)
                domain_size_2 = g.DomainSize(reroute_16).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_17 = g.Reroute(input=index_in_curve).props(width=19.0)
                reroute_18 = g.Reroute(input=domain_size_2.o.point_count).props(width=19.0)
                index_switch = g.IndexSwitch.integer(g.Index(), (((reroute_17.o.output - 1).props(hide=True) % reroute_18).props(hide=True), ((reroute_17.o.output + 1).props(hide=True) % reroute_18).props(hide=True)))
                vector_math = (g.SampleIndex.point.vector(reroute_16, position, index_switch).o.value - position).normalize().props(hide=True)
                reroute_19 = g.Reroute(input=vector_math).props(label="Side vectors", width=19.0)
            with g.Frame():
                position_1 = g.Position()
                reroute_20 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                reroute_21 = g.Reroute(input=reroute_15.o.output).props(width=19.0)
                vector_math_1 = (position_1.o.position.point.at() - position_1.o.position.point.at(1)).normalize()
                reroute_22 = g.Reroute(input=reroute_19.o.output).props(width=19.0)
                sp_angle_between_vectors = SPAngleBetweenVectors(_named_links=[("Vector", reroute_22), ("Vector", vector_math_1)]).props(width=205.39)
                math_4 = (abs(1.0 / sp_angle_between_vectors.o.angle.sin().props(hide=True)).props(hide=True) * -1.0).props(label="*-1", hide=True)
                sample_index_1 = g.SampleIndex.point.vector(reroute_20, reroute_22.o.output * math_4, reroute_21)
        reroute_23 = g.Reroute(input=reroute_14.o.output).props(width=19.0)
        sample_index_2 = g.SampleIndex.point.vector(reroute_8, sp_segment_corrected_normals, sp_grid_coordinates.o.index_u)
        with g.Frame("Impossible if neighbor is aligned"):
            sample_index_3 = g.SampleIndex.point.boolean(reroute_20, abs(reroute_22.o.output.dot(vector_math_1)).props(hide=True) != 1.0, reroute_21)
        with g.Frame():
            reroute_24 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            switch = (g.Compare.integer.equal(reroute_3, 2).o.result & sample_index_3).props(hide=True).switch.vector(reroute_24, sample_index_1)
            switch_1 = reroute_5.o.output.switch.vector(reroute_24, switch).props(label="For optimization")
        vector_math_2 = (sample_index.o.value + (switch_1 * math_3).props(hide=True)).props(hide=True)
        with g.Frame("Quick fix :/"):
            sp_rotate_grid_index = SPRotateGridIndex(Index=g.Index(), **{"Side offset": 2, "U Count": reroute_14, "V Count": reroute_12})
            sp_flip_grid_index = SPFlipGridIndex(**{"U Count": sp_rotate_grid_index.o.u_count}, Index=sp_rotate_grid_index.o.index)
            evaluate_at_index = vector_math_2.point.at(sp_flip_grid_index)
        with g.Frame("Target Bezier Patch Grid"):
            grid = g.Grid(vertices_x=g.Reroute(input=reroute_12.o.output).props(width=19.0), vertices_y=g.Reroute(input=reroute_14.o.output).props(width=19.0))
            set_position = g.SetPosition(geometry=grid, position=evaluate_at_index)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(set_position, "Grid")
        combine_bundle.items.integer((reroute_23.o.output - 1).props(hide=True), "Degree U")
        combine_bundle.items.integer((reroute_13.o.output - 1).props(hide=True), "Degree V")
        combine_bundle.items.integer(reroute_23, "U Count")
        combine_bundle.items.integer(reroute_13, "V Count")
        combine_bundle.items.boolean(True, "Clamped U")
        combine_bundle.items.boolean(True, "Clamped V")
        combine_bundle.items.boolean(name="Cyclic U")
        combine_bundle.items.boolean(name="Cyclic V")
        viewer = g.Viewer()
        viewer.items.geometry(wires, "Wires")
        viewer.items.boolean(is_flat_patch, "Is Flat Patch")

        combine_bundle.o.bundle >> geom_info

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (119.57, -362.69), "Frame.005", (("Boolean", "Reroute.023", "Output"), ("Boolean#1", "Reroute.022", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (35.5, -199.9), "Frame.013", (("Boolean", "Compare", "Result"), ("Boolean#1", "Sample Index.006", "Value"), )),
            "Combine Bundle": ("NodeCombineBundle", (3079.21, -442.74), None, (("Degree U", "Integer Math.001", "Value"), ("Degree V", "Integer Math.003", "Value"), ("Grid", "Set Position", "Geometry"), ("U Count", "Reroute.028", "Output"), ("V Count", "Reroute.027", "Output"), )),
            "Compare": ("FunctionNodeCompare", (29.98, -30.15), "Frame.013", (("A", "Reroute.010", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (203.08, -49.14), "Frame.001", (("A", "Math.005", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (787.37, -96.08), "Frame", (("Geometry", "Group.006", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (41.66, -183.59), "Frame", (("Geometry", "Reroute.007", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (52.82, -174.19), "Frame.014", (("Geometry", "Reroute.005", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (611.42, -78.33), "Frame.003", (("Index", "SP - Flip Grid index", "Flipped index"), ("Value", "Vector Math", "Vector"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (233.93, -130.75), "Frame.011", (("Value", "Position.003", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (232.62, -305.57), "Frame.011", (("Value", "Position.003", "Position"), )),
            "Frame": ("NodeFrame", (-1739.34, 389.68), None, ()),
            "Frame.001": ("NodeFrame", (358.41, 1320.92), None, ()),
            "Frame.002": ("NodeFrame", (-391.24, 38.12), None, ()),
            "Frame.003": ("NodeFrame", (1580.82, -620.96), None, ()),
            "Frame.004": ("NodeFrame", (854.47, -196.91), None, ()),
            "Frame.005": ("NodeFrame", (78.54, -601.38), None, ()),
            "Frame.008": ("NodeFrame", (2241.65, -139.73), None, ()),
            "Frame.010": ("NodeFrame", (330.77, -193.24), None, ()),
            "Frame.011": ("NodeFrame", (1403.25, -36.04), "Frame.015", ()),
            "Frame.013": ("NodeFrame", (1314.0, 554.29), None, ()),
            "Frame.014": ("NodeFrame", (30.18, -84.74), "Frame.015", ()),
            "Frame.015": ("NodeFrame", (-2067.66, 1023.39), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (59.26, -36.29), "Frame.008", (("Vertices X", "Reroute.006", "Output"), ("Vertices Y", "Reroute.009", "Output"), )),
            "Group": ("GeometryNodeGroup", (369.2, 273.08), None, (("Axis", "Reroute.018", "Output"), ("Is FlatPatch", "Reroute.025", "Output"), ("Offset Angle", "Group Input", "Angle Bias"), ("Parameter", "Math.006", "Value"), ("Parameter Support", "Reroute.016", "Output"), ("Segment CP", "Reroute.016", "Output"), ("Segment Info", "Group.014", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-2576.09, 11.82), None, ()),
            "Group Output": ("NodeGroupOutput", (3315.13, -448.0), None, (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Group.003": ("GeometryNodeGroup", (760.88, -124.21), "Frame.011", (("Vector", "Reroute.035", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Group.004": ("GeometryNodeGroup", (66.41, -30.09), "Frame.010", (("Index", "Index.004", "Index"), ("U Count", "Reroute", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (525.71, -36.18), "Frame", (("Geometry", "Reroute.007", "Output"), ("Iterations", "Integer Math.009", "Value"), )),
            "Group.014": ("GeometryNodeGroup", (-199.92, 345.02), None, (("Segment CP", "Reroute.004", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.02, -121.63), "Frame.003", ()),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (489.72, -121.82), "Frame.014", (("0", "Integer Math.017", "Value"), ("1", "Integer Math.018", "Value"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (295.92, -30.13), "Frame.014", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.17, -30.03), "Frame.002", ()),
            "Index.004": ("GeometryNodeInputIndex", (63.97, -277.39), "Frame.010", ()),
            "Index.005": ("GeometryNodeInputIndex", (158.25, -86.72), "Frame.005", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (674.56, -247.13), "Frame.005", (("Value", "Integer Math.010", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (2867.31, -623.21), None, (("Value", "Reroute.028", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.17, -90.03), "Frame.002", (("Value", "Reroute.030", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (2867.31, -661.28), None, (("Value", "Reroute.027", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (39.4, -223.18), "Frame", (("Value", "Domain Size.001", "Point Count"), ("Value#1", "Group Input", "Self Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (199.64, -145.92), "Frame", (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (363.02, -141.63), "Frame", (("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (129.5, -220.65), "Frame.005", (("Value", "Reroute.020", "Output"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (157.18, -129.81), "Frame.005", (("Value", "Index.005", "Index"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (295.41, -209.52), "Frame.014", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (294.55, -125.08), "Frame.014", (("Value", "Reroute.017", "Output"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (298.39, -163.58), "Frame.014", (("Value", "Integer Math.016", "Value"), ("Value#1", "Reroute.031", "Output"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (299.53, -247.77), "Frame.014", (("Value", "Integer Math.015", "Value"), ("Value#1", "Reroute.031", "Output"), )),
            "Math": ("ShaderNodeMath", (1011.14, -177.47), "Frame.011", (("Value", "Math.004", "Value"), )),
            "Math.001": ("ShaderNodeMath", (1011.82, -140.5), "Frame.011", (("Value", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (999.44, -389.33), "Frame.011", (("Value", "Group.003", "Angle"), )),
            "Math.003": ("ShaderNodeMath", (497.52, -40.2), "Frame.005", (("Value", "Math.012", "Value"), ("Value#1", "Switch", "Output"), )),
            "Math.004": ("ShaderNodeMath", (1010.27, -216.3), "Frame.011", (("Value#1", "Math.002", "Value"), )),
            "Math.005": ("ShaderNodeMath", (32.93, -52.17), "Frame.001", (("Value", "Vector Math.005", "Value"), )),
            "Math.006": ("ShaderNodeMath", (210.17, -70.03), "Frame.002", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Math.008": ("ShaderNodeMath", (687.95, -66.23), "Frame.005", (("Value", "Math.003", "Value"), ("Value#1", "Reroute.020", "Output"), )),
            "Math.012": ("ShaderNodeMath", (325.37, -36.08), "Frame.005", (("Value", "Integer Math.011", "Value"), ("Value#1", "Integer Math.010", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (486.02, -313.08), "Frame.014", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.0, -133.86), "Frame.004", ()),
            "Position.003": ("GeometryNodeInputPosition", (30.14, -243.45), "Frame.011", ()),
            "Reroute": ("NodeReroute", (35.21, -215.73), "Frame.010", (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (1362.36, -238.04), "Frame.011", (("Input", "Reroute.026", "Output"), )),
            "Reroute.002": ("NodeReroute", (8.74, -564.26), None, (("Input", "Reroute.030", "Output"), )),
            "Reroute.003": ("NodeReroute", (-1774.66, 435.75), None, (("Input", "Group Input", "Target Geometry"), )),
            "Reroute.004": ("NodeReroute", (-271.26, 329.16), None, (("Input", "Group.006", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (35.21, -273.75), "Frame.014", (("Input", "Group Input", "Wires"), )),
            "Reroute.006": ("NodeReroute", (40.0, -180.45), "Frame.008", (("Input", "Reroute.029", "Output"), )),
            "Reroute.007": ("NodeReroute", (35.21, -121.23), "Frame", (("Input", "Reroute.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (1350.82, -196.17), "Frame.011", (("Input", "Reroute.014", "Output"), )),
            "Reroute.009": ("NodeReroute", (35.21, -161.3), "Frame.008", (("Input", "Reroute.011", "Output"), )),
            "Reroute.010": ("NodeReroute", (-684.72, 424.33), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.011": ("NodeReroute", (1444.07, -566.5), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.012": ("NodeReroute", (-1117.97, -552.83), None, (("Input", "Group Input", "Oriented"), )),
            "Reroute.013": ("NodeReroute", (1060.31, -144.27), None, (("Input", "Group Input", "Prolongate if Straight"), )),
            "Reroute.014": ("NodeReroute", (631.46, 446.58), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.015": ("NodeReroute", (877.69, -126.28), None, (("Input", "Reroute.024", "Output"), )),
            "Reroute.016": ("NodeReroute", (307.22, 186.85), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.017": ("NodeReroute", (229.67, -153.51), "Frame.014", (("Input", "Group Input", "Index in curve"), )),
            "Reroute.018": ("NodeReroute", (-1123.07, -573.3), None, (("Input", "Group Input", "Orient Normal"), )),
            "Reroute.019": ("NodeReroute", (167.36, -365.94), "Frame.013", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.020": ("NodeReroute", (109.99, -210.26), "Frame.005", (("Input", "Reroute.021", "Output"), )),
            "Reroute.021": ("NodeReroute", (35.21, -332.46), "Frame.005", (("Input", "Group Input", "Continuity Level"), )),
            "Reroute.022": ("NodeReroute", (35.21, -307.59), "Frame.005", (("Input", "Group Input", "Flip Tangent"), )),
            "Reroute.023": ("NodeReroute", (35.21, -357.32), "Frame.005", (("Input", "Reroute.012", "Output"), )),
            "Reroute.024": ("NodeReroute", (-595.78, -118.9), None, (("Input", "Group.006", "Geometry"), )),
            "Reroute.025": ("NodeReroute", (75.56, -156.49), None, (("Input", "Group Input", "Is Flat Patch"), )),
            "Reroute.026": ("NodeReroute", (714.64, -45.04), None, (("Input", "Group.004", "Index U"), )),
            "Reroute.027": ("NodeReroute", (2794.76, -582.07), None, (("Input", "Reroute.029", "Output"), )),
            "Reroute.028": ("NodeReroute", (2794.76, -558.34), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.029": ("NodeReroute", (1444.18, -591.21), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.030": ("NodeReroute", (-534.92, -55.25), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.031": ("NodeReroute", (234.81, -184.21), "Frame.014", (("Input", "Domain Size.002", "Point Count"), )),
            "Reroute.032": ("NodeReroute", (1301.67, -78.96), "Frame.014", (("Input", "Vector Math.009", "Vector"), )),
            "Reroute.035": ("NodeReroute", (514.13, -119.49), "Frame.011", (("Input", "Reroute.032", "Output"), )),
            "SP - Flip Grid index": ("GeometryNodeGroup", (410.64, -80.67), "Frame.003", (("Index", "SP - Rotate Grid index", "Index"), ("U Count", "SP - Rotate Grid index", "U Count"), )),
            "SP - Rotate Grid index": ("GeometryNodeGroup", (233.61, -35.98), "Frame.003", (("Index", "Index", "Index"), ("U Count", "Reroute.011", "Output"), ("V Count", "Reroute.029", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (683.93, -115.29), "Frame.014", (("Geometry", "Reroute.005", "Output"), ("Index", "Index Switch.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (1393.91, -54.78), "Frame.011", (("Geometry", "Reroute.008", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Vector Math.007", "Vector"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (207.75, -35.85), "Frame.004", (("Geometry", "Reroute.015", "Output"), ("Index", "Group.004", "Index U"), ("Value", "Position.002", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (974.68, 227.17), None, (("Geometry", "Reroute.015", "Output"), ("Index", "Group.004", "Index U"), ("Value", "Group", "Normal"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (365.96, -35.92), "Frame.001", (("Geometry", "Reroute.008", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Compare.001", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (238.41, -143.66), "Frame.008", (("Geometry", "Grid", "Mesh"), ("Position", "Evaluate at Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (298.12, -235.79), "Frame.005", (("Switch", "Boolean Math.001", "Boolean"), )),
            "Switch.002": ("GeometryNodeSwitch", (220.26, -157.91), "Frame.013", (("False", "Reroute.019", "Output"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Sample Index.003", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (230.89, -338.54), "Frame.013", (("False", "Reroute.019", "Output"), ("Switch", "Reroute.013", "Output"), ("True", "Switch.002", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1764.04, -268.22), None, (("Vector", "Sample Index.004", "Value"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1763.45, -230.41), None, (("Scale", "Math.008", "Value"), ("Vector", "Switch.003", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (575.64, -193.64), "Frame.011", (("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (901.96, -226.09), "Frame.014", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Position", "Position"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (30.11, -92.63), "Frame.001", (("Vector", "Reroute.035", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (410.62, -213.56), "Frame.011", (("Vector", "Evaluate at Index.002", "Value"), ("Vector#1", "Evaluate at Index.003", "Value"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1183.89, -29.98), "Frame.011", (("Scale", "Math.001", "Value"), ("Vector", "Reroute.035", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (1090.33, -220.7), "Frame.014", (("Vector", "Vector Math.004", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (-2102.56, 31.62), None, (("Is Flat Patch", "Group Input", "Is Flat Patch"), ("Wires", "Group Input", "Wires"), )),
        }