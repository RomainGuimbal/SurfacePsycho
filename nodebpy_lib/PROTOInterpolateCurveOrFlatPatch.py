from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBsplineSegment import SPInterpolateBsplineSegment
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOInterpolateCurveOrFlatPatch(CustomGeometryGroup):
    _name = "PROTO Interpolate Curve or FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_interpolate_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parametrization = tree.inputs.menu("Parametrization", "Uniform", optional_label=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=259.48)
        menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3, "Foley": 4})
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_prepare_wire, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed, "Auto Knot Method": menu_switch.o.output, "Overwrite Knot": overwrite_knot}).props(width=180.0)
        reroute = g.Reroute(input=sp_prepare_wire.o.wire).props(width=19.0)
        with g.Frame("Cyclic case"):
            position = g.Position()
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
            separate_bundle = g.SeparateBundle(sp_segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle.items.integer("Degree", structure_type="SINGLE")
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
        reroute_3 = g.Reroute(input=g.Boolean().props(label="Custom").o.boolean).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": switch}, Method=reroute_4).props(width=285.56)
        switch_1 = reroute_3.o.output.switch.float(sp_parametrize_segment_samples.o.t_k, g.Value().props(label="Custom Parameter")).props(hide=True)
        switch_2 = reroute_3.o.output.switch.boolean(sp_parametrize_segment_samples.o.is_symmetric).props(hide=True)
        (
            SPInterpolateBsplineSegment(Geometry=reroute, t_k=switch_1, **{"Is Symmetric": switch_2, "Segment Info": sp_segment_info}).props(width=305.84)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(switch, "Output.001")
        viewer.items.integer(reroute_4, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean": ("FunctionNodeInputBool", (2166.39, -1662.62), None, ()),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (595.82, -35.88), "Frame.004", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Separate Bundle.001", "Cyclic"), )),
            "Compare.002": ("FunctionNodeCompare", (548.94, -285.77), "Frame.004", (("A", "Integer Math.002", "Value"), ("B", "Index.001", "Index"), )),
            "Compare.003": ("FunctionNodeCompare", (423.32, -112.79), "Frame.004", (("A", "Reroute.008", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (542.8, -459.08), "Frame.004", (("Value", "Position.001", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (539.84, -589.09), "Frame.004", (("Index", "Integer Math.002", "Value"), ("Value", "Position.001", "Position"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (912.35, -230.68), "Frame.004", (("Mesh", "Reroute.006", "Output"), ("Offset", "Vector Math", "Vector"), ("Selection", "Compare.002", "Result"), )),
            "Frame.004": ("NodeFrame", (746.47, -2075.79), None, ()),
            "Group Input": ("NodeGroupInput", (-773.53, -1678.61), None, ()),
            "Group Output": ("NodeGroupOutput", (3329.2, -1621.84), None, (("Geometry", "Group.009", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (169.86, -1423.24), None, (("Wire", "Group Input", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (466.77, -1678.0), None, (("Auto Knot Method", "Menu Switch.001", "Output"), ("Clamped", "Group.003", "Clamped"), ("On Closed Wire", "Group.003", "Is Closed"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Segment CP", "Group.003", "Wire"), ("Segment Count", "Group.003", "Segment Count"), )),
            "Group.006": ("GeometryNodeGroup", (2100.96, -1888.18), None, (("Method", "Reroute", "Output"), ("Segment CP", "Switch.001", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (2923.41, -1596.21), None, (("Geometry", "Reroute.002", "Output"), ("Is Symmetric", "Switch.003", "Output"), ("Segment Info", "Group.005", "Segment Info"), ("t_k", "Switch.002", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (360.47, -424.42), "Frame.004", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (365.48, -275.18), "Frame.004", (("Value", "Separate Bundle.001", "Point Count"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-101.88, -1978.45), None, (("Menu", "Group Input", "Parametrization"), )),
            "Position.001": ("GeometryNodeInputPosition", (363.48, -506.25), "Frame.004", ()),
            "Reroute": ("NodeReroute", (2030.46, -2030.49), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.002": ("NodeReroute", (1567.62, -1629.22), None, (("Input", "Group.003", "Wire"), )),
            "Reroute.005": ("NodeReroute", (2491.09, -1705.7), None, (("Input", "Boolean", "Boolean"), )),
            "Reroute.006": ("NodeReroute", (865.85, -95.88), "Frame.004", (("Input", "Reroute.002", "Output"), )),
            "Reroute.008": ("NodeReroute", (377.97, -175.73), "Frame.004", (("Input", "Menu Switch.001", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.27, -64.97), "Frame.004", (("Bundle", "Group.005", "Segment Info"), )),
            "Switch.001": ("GeometryNodeSwitch", (1084.73, -100.28), "Frame.004", (("False", "Reroute.006", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Extrude Mesh", "Mesh"), )),
            "Switch.002": ("GeometryNodeSwitch", (2527.53, -1724.46), None, (("False", "Group.006", "t_k"), ("Switch", "Reroute.005", "Output"), ("True", "Value", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (2529.46, -1772.07), None, (("False", "Group.006", "Is Symmetric"), ("Switch", "Reroute.005", "Output"), )),
            "Value": ("ShaderNodeValue", (2166.39, -1782.62), None, ()),
            "Vector Math": ("ShaderNodeVectorMath", (717.37, -425.79), "Frame.004", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (2201.36, -2091.37), None, (("Output", "Reroute", "Output"), ("Output.001", "Switch.001", "Output"), )),
        }