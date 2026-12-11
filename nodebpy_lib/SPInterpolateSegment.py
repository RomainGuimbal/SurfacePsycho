from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOChordLengthParametrizationCyclicUnclamped import PROTOChordLengthParametrizationCyclicUnclamped
from nodebpy_lib.SPInterpolateBezierSegment import SPInterpolateBezierSegment
from nodebpy_lib.SPInterpolateBsplineSegment import SPInterpolateBsplineSegment
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPUniformParametrizationALT import SPUniformParametrizationALT
from nodebpy_lib.SPUniformParametrizationALT2 import SPUniformParametrizationALT2


class SPInterpolateSegment(CustomGeometryGroup):
    _name = "SP - Interpolate Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_interpolate_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        segment_info = tree.inputs.bundle("Segment Info")
        parametrization_method = tree.inputs.integer("Parametrization Method", 0)
        custom = tree.inputs.boolean("Custom", False, structure_type="SINGLE", force_non_field=True)
        custom_parameter = tree.inputs.float("Custom Parameter", 0.0)
        output = tree.outputs.geometry("Output")
        type = tree.outputs.integer("Type", description="0 Bezier, 1 Nurbs, 2 Arc, 3 Circle")

        reroute = g.Reroute(input=cp).props(width=19.0)
        with g.Frame("Parametrize"):
            _sp_uniform_parametrization_alt_2 = SPUniformParametrizationALT2().props(width=293.0)
            _proto_chord_length_parametrization_cyclic_unclamped = PROTOChordLengthParametrizationCyclicUnclamped().props(width=390.52)
            with g.Frame("Cyclic case"):
                position = g.Position()
                reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
                reroute_2 = g.Reroute(input=parametrization_method).props(width=19.0)
                separate_bundle = g.SeparateBundle(segment_info)
                separate_bundle.items.string("Type", structure_type="SINGLE")
                separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
                point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
                degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
                separate_bundle.items.integer("Resolution", structure_type="SINGLE")
                separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
                separate_bundle.items.float("Knot", structure_type="FIELD")
                separate_bundle.items.float("Unique Knot", structure_type="FIELD")
                separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
                separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
                separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
                separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
                separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
                separate_bundle.items.boolean("Rational", structure_type="SINGLE")
                separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
                cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
                integer_math = point_count.output - 1
                extrude_mesh = g.ExtrudeMesh.vertices(reroute_1, g.Compare.integer.equal(integer_math, g.Index()), position.o.position.point.at() - position.o.position.point.at(integer_math))
                switch = (g.Compare.integer.equal(reroute_2, 0).props(hide=True).o.result & cyclic.output).switch.geometry(reroute_1, extrude_mesh).props(hide=True)
            _sp_uniform_parametrization_alt = SPUniformParametrizationALT(Input=switch, Degree=degree.output).props(width=293.0)
            sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": switch}, Method=reroute_2).props(width=285.56)
        reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=custom).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(segment_info)
        separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_1.items.float("Knot", structure_type="FIELD")
        separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        cyclic_1 = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        boolean_math = (cyclic_1.output & g.Compare.integer.equal(parametrization_method, 3).props(hide=True)).props(hide=True)
        reroute_7 = g.Reroute(input=segment_type.output).props(width=19.0)
        switch_1 = reroute_6.o.output.switch.float(sp_parametrize_segment_samples.o.t_k, custom_parameter).props(hide=True)
        reroute_8 = g.Reroute(input=switch_1).props(width=19.0)
        switch_2 = reroute_6.o.output.switch.boolean(sp_parametrize_segment_samples.o.is_symmetric).props(hide=True)
        reroute_9 = g.Reroute(input=switch_2).props(width=19.0)
        sp_interpolate_bezier_segment = SPInterpolateBezierSegment(Geometry=reroute_3, **{"Use Custom Parameter": True}, Parameter=reroute_8, **{"Is Symmetric": reroute_9}).props(width=305.84)
        sp_interpolate_bspline_segment = SPInterpolateBsplineSegment(Geometry=reroute_3, t_k=reroute_8, **{"Is Symmetric": reroute_9, "Segment Info": g.Reroute(input=segment_info).props(width=19.0)}).props(width=305.84)
        mesh_to_points = (
            SPInterpolateBsplineSegment(Geometry=reroute_3, t_k=sp_parametrize_segment_samples.o.t_k, **{"Is Symmetric": reroute_9, "Segment Info": SPSegmentInfo(**{"Segment CP": reroute_3, "Overwrite Knot": True}).props(width=180.0)}).props(width=305.84)
            >> g.MeshToPoints(radius=0.005)
        )
        (
            g.IndexSwitch.geometry(reroute_7, (sp_interpolate_bezier_segment, boolean_math.switch.geometry(sp_interpolate_bspline_segment, reroute_4).props(hide=True), reroute_5, reroute_5))
            >> output
        )
        viewer = g.Viewer()
        viewer.items.geometry(mesh_to_points, "Points")
        _warning = g.Warning(show=boolean_math, message="Chebyshev not supported for cyclic curves").props(width=266.75)

        reroute_7 >> type

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.002": ("FunctionNodeBooleanMath", (595.87, -36.23), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Separate Bundle.001", "Cyclic"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1870.76, 126.65), None, (("Boolean", "Separate Bundle", "Cyclic"), ("Boolean#1", "Compare", "Result"), )),
            "Compare": ("FunctionNodeCompare", (1705.66, 106.31), None, (("A", "Group Input", "Parametrization Method"), )),
            "Compare.001": ("FunctionNodeCompare", (549.0, -286.12), "Frame.001", (("A", "Integer Math.002", "Value"), ("B", "Index.001", "Index"), )),
            "Compare.002": ("FunctionNodeCompare", (423.37, -113.14), "Frame.001", (("A", "Reroute.008", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (542.85, -459.43), "Frame.001", (("Value", "Position.001", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (539.89, -589.43), "Frame.001", (("Index", "Integer Math.002", "Value"), ("Value", "Position.001", "Position"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (912.4, -231.03), "Frame.001", (("Mesh", "Reroute.006", "Output"), ("Offset", "Vector Math", "Vector"), ("Selection", "Compare.001", "Result"), )),
            "Frame": ("NodeFrame", (-485.47, -341.4), None, ()),
            "Frame.001": ("NodeFrame", (30.18, -36.04), "Frame", ()),
            "Group Input": ("NodeGroupInput", (-597.41, -99.3), None, ()),
            "Group Output": ("NodeGroupOutput", (2719.95, -73.29), None, (("Output", "Index Switch", "Output"), ("Type", "Reroute.007", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1377.47, -514.91), "Frame", (("Degree", "Separate Bundle.001", "Degree"), ("Input", "Switch.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1370.19, -671.78), "Frame", ()),
            "Group.004": ("GeometryNodeGroup", (1750.33, -42.16), None, (("Geometry", "Reroute.001", "Output"), ("Is Symmetric", "Reroute.009", "Output"), ("Parameter", "Reroute.010", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1547.47, -578.52), None, (("Segment CP", "Reroute.001", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1374.65, -103.35), "Frame", (("Method", "Reroute.008", "Output"), ("Segment CP", "Switch.001", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (1738.27, -267.13), None, (("Geometry", "Reroute.001", "Output"), ("Is Symmetric", "Reroute.009", "Output"), ("Segment Info", "Reroute.004", "Output"), ("t_k", "Reroute.010", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1872.53, -584.15), None, (("Geometry", "Reroute.001", "Output"), ("Is Symmetric", "Reroute.009", "Output"), ("Segment Info", "Group.005", "Segment Info"), ("t_k", "Group.006", "t_k"), )),
            "Group.009": ("GeometryNodeGroup", (1314.67, -318.78), "Frame", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (2492.89, -75.41), None, (("0", "Group.004", "Geometry"), ("1", "Switch", "Output"), ("2", "Reroute", "Output"), ("3", "Reroute", "Output"), ("Index", "Reroute.007", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (360.52, -424.77), "Frame.001", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (365.53, -275.53), "Frame.001", (("Value", "Separate Bundle.001", "Point Count"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (2268.94, -560.43), None, (("Mesh", "Group.008", "Geometry"), )),
            "Position.001": ("GeometryNodeInputPosition", (363.53, -506.6), "Frame.001", ()),
            "Reroute": ("NodeReroute", (2462.98, -243.39), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.001": ("NodeReroute", (1611.9, -235.91), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.002": ("NodeReroute", (355.84, -185.79), None, (("Input", "Group Input", "CP"), )),
            "Reroute.003": ("NodeReroute", (2158.25, -239.92), None, (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (1462.84, -247.66), None, (("Input", "Group Input", "Segment Info"), )),
            "Reroute.005": ("NodeReroute", (1279.31, -262.27), None, (("Input", "Group Input", "Custom"), )),
            "Reroute.006": ("NodeReroute", (865.91, -96.23), "Frame.001", (("Input", "Reroute.002", "Output"), )),
            "Reroute.007": ("NodeReroute", (2414.87, 121.3), None, (("Input", "Separate Bundle", "Segment Type"), )),
            "Reroute.008": ("NodeReroute", (378.03, -176.08), "Frame.001", (("Input", "Group Input", "Parametrization Method"), )),
            "Reroute.009": ("NodeReroute", (1622.32, -306.29), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.010": ("NodeReroute", (1618.69, -286.48), None, (("Input", "Switch.002", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (1703.89, 227.06), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.33, -65.32), "Frame.001", (("Bundle", "Group Input", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (2227.78, -278.51), None, (("False", "Group.007", "Geometry"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Reroute.003", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1084.78, -100.63), "Frame.001", (("False", "Reroute.006", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Extrude Mesh", "Mesh"), )),
            "Switch.002": ("GeometryNodeSwitch", (1315.75, -281.02), None, (("False", "Group.006", "t_k"), ("Switch", "Reroute.005", "Output"), ("True", "Group Input", "Custom Parameter"), )),
            "Switch.003": ("GeometryNodeSwitch", (1317.68, -328.63), None, (("False", "Group.006", "Is Symmetric"), ("Switch", "Reroute.005", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (717.43, -426.13), "Frame.001", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (2453.64, -541.43), None, (("Points", "Mesh to Points", "Points"), )),
            "Warning": ("GeometryNodeWarning", (1888.79, 324.76), None, (("Show", "Boolean Math.003", "Boolean"), )),
        }