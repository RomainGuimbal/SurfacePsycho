from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPReprojectEllipseArcEndsIntern import SPReprojectEllipseArcEndsIntern
from nodebpy_lib.SPSegmentType import SPSegmentType
from nodebpy_lib.utils.SPIsRational import SPIsRational
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPReprojectEllipseArcsEndsIntern(CustomGeometryGroup):
    _name = "SP - Reproject Ellipse Arcs Ends [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_reproject_ellipse_arcs_ends_intern_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        prepared_wires = tree.outputs.geometry("Prepared Wires")

        mesh_island = g.MeshIsland()
        curve_to_mesh = ((mesh >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        points = g.Points(g.SampleIndex.point.integer(curve_to_mesh, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        prepared_wires_1 = for_each.generated_items.geometry(name="Prepared Wires")
        with g.Frame("Isolate wire"):
            separate_geometry = g.SeparateGeometry.point(curve_to_mesh, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=259.48)
        with g.Frame():
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(hide=True))
            segment_type = for_each_1.main_items.integer(name="Segment Type")
            last_and_not_only_seg = for_each_1.main_items.boolean(name="Last and not only seg")
            instances = for_each_1.generated_items.geometry(name="Instances")
            with g.Frame("Is last and not only segment"):
                reroute = g.Reroute(input=sp_prepare_wire.o.segment_count).props(width=19.0)
                compare = g.Compare.integer.equal(for_each_1.index, (reroute.o.output - 1).props(width=100.0, hide=True)).props(label="Is last segment", hide=True)
                boolean_math = (compare.o.result & (reroute > 1).props(hide=True)).props(hide=True)
            sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each_1.index).props(width=230.0)
            sp_segment_type = SPSegmentType(**{"Segment CP": sp_isolate_segment.o.segment, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Is Rational": SPIsRational(Geometry=sp_isolate_segment.o.segment).props(width=226.91)}).props(width=226.91)
            with g.Frame("Ignore full circles and ellipses"):
                boolean_math_1 = g.Compare.integer.equal(sp_segment_type.o.segment_type, 5).o.result | g.Compare.integer.equal(sp_segment_type.o.segment_type, 3)
                boolean_math_2 = boolean_math | boolean_math_1
            sp_segment_type >> segment_type.input
            boolean_math_2 >> last_and_not_only_seg.input
            g.GeometryToInstance(sp_isolate_segment.o.segment) >> instances.input
        reroute_1 = g.Reroute(input=sp_prepare_wire.o.segment_count).props(width=19.0)
        reroute_2 = g.Reroute(input=sp_prepare_wire.o.is_closed).props(width=19.0)
        with g.Frame("Last segment and not only is ellipse arc"):
            reroute_3 = g.Reroute(input=for_each_1.output).props(width=19.0)
            reroute_4 = g.Reroute(input=segment_type.output).props(width=19.0)
            sample_index = g.SampleIndex.point.integer(reroute_3, reroute_4, (g.Reroute(input=reroute_1.o.output).props(width=19.0).o.output - 1).props(hide=True)).props(hide=True)
            boolean_math_3 = (g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output & g.Compare.integer.equal(sample_index, 4)).props(hide=True)
        for_each_2 = g.ForEachGeometryElementZone.instance(geometry=instances.output)
        show = for_each_2.main_items.boolean(name="Show")
        mesh_1 = for_each_2.generated_items.geometry(name="Mesh")
        with g.Frame():
            reroute_5 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=for_each_2.index).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            with g.Frame("Next is ellipse arc"):
                reroute_9 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
                integer_math = (for_each_2.index + 1).props(width=100.0, hide=True)
                switch = reroute_5.o.output.switch.integer(integer_math, (integer_math % reroute_9).props(hide=True))
                compare_1 = g.Compare.integer.equal(g.SampleIndex.point.integer(reroute_7, reroute_8, switch).props(hide=True), 4)
            with g.Frame("Previous is ellipse arc"):
                integer_math_1 = (for_each_2.index - 1).props(width=100.0, hide=True)
                switch_1 = reroute_5.o.output.switch.integer(integer_math_1, (integer_math_1 % reroute_9).props(hide=True))
                compare_2 = g.Compare.integer.equal(g.SampleIndex.point.integer(reroute_7, reroute_8, switch_1).props(hide=True), 4)
            with g.Frame("Current is ellipse"):
                compare_3 = g.Compare.integer.equal(g.SampleIndex.point.integer(reroute_7, reroute_8, reroute_6).props(hide=True), 4)
            sample_index_1 = g.SampleIndex.point.boolean(reroute_7, last_and_not_only_seg.output, reroute_6).props(hide=True)
            boolean_math_4 = (~sample_index_1.o.value).props(hide=True)
        realize_instances = g.RealizeInstances(geometry=for_each_2.input.o.element, realize_to_point_domain=True).props(hide=True)
        with g.Frame("Endpoints"):
            index = g.Index()
            compare_4 = g.Compare.integer.equal(index, 0)
            domain_size = g.DomainSize(realize_instances).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_5 = g.Compare.integer.equal(index, (domain_size.o.point_count - 1).props(hide=True))
        reroute_10 = g.Reroute(input=boolean_math_3).props(width=19.0)
        boolean_math_5 = ((compare_2.o.result & compare_4).props(hide=True) | (boolean_math_4 & compare_5).props(hide=True)).props(hide=True)
        delete_geometry = (SPReprojectEllipseArcEndsIntern(CP=realize_instances).props(width=345.69) >> g.DeleteGeometry.point(selection=(compare_1.o.result & compare_5).props(hide=True))).props(hide=True)
        switch_2 = compare_3.o.result.switch.geometry(g.DeleteGeometry.point(realize_instances, boolean_math_5).props(hide=True), delete_geometry).props(hide=True)
        warning = g.Warning.warning((compare_1.o.result & compare_3).props(hide=True), "Fails on Consecutive Ellipses").props(width=198.03)
        warning >> show.input
        switch_2 >> mesh_1.input
        with g.Frame("Set positions"):
            reroute_11 = g.Reroute(input=sp_prepare_wire.o.index_of_first_point).props(width=19.0)
            reroute_12 = g.Reroute(input=sp_prepare_wire.o.wire).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_12).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math_2 = (g.IntegerMath.subtract(g.Index(), reroute_10).props(hide=True).o.value - reroute_11).props(hide=True)
            sample_index_2 = g.SampleIndex.point.vector(mesh_1.output, g.Position(), integer_math_2 % domain_size_1.o.point_count).props(hide=True)
            set_position = g.SetPosition(geometry=reroute_12, position=sample_index_2)
        _switch_3 = reroute_10.o.output.switch.integer(true=reroute_11)
        set_position >> prepared_wires_1.input

        prepared_wires_1.output >> prepared_wires

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (366.81, -59.43), "Frame.006", (("Boolean", "Compare.008", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1165.66, 118.56), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (760.39, -932.8), "Frame.002", (("Boolean", "Sample Index.002", "Value"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (1168.32, 156.8), None, (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (1352.76, 134.58), None, (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (1164.31, -21.39), None, (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (1302.33, 444.33), None, (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (346.42, -39.52), "Frame.010", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (413.38, -40.2), "Frame.003", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Compare.010", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (200.06, -156.43), "Frame.010", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.009", "Result"), )),
            "Compare": ("FunctionNodeCompare", (190.17, -79.34), "Frame.006", (("A", "Reroute.006", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (213.38, -35.78), "Frame.007", (("A", "Sample Index.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (752.75, -35.97), "Frame.008", (("A", "Sample Index.004", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (209.46, -200.45), "Frame", (("A", "Index", "Index"), ("B", "Integer Math.001", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (31.97, -40.28), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.005": ("FunctionNodeCompare", (757.8, -35.86), "Frame.009", (("A", "Sample Index.005", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (204.13, -36.03), "Frame", (("A", "Index", "Index"), )),
            "Compare.007": ("FunctionNodeCompare", (35.01, -35.92), "Frame.010", (("A", "Group.004", "Segment Type"), )),
            "Compare.008": ("FunctionNodeCompare", (191.58, -40.06), "Frame.006", (("A", "For Each Geometry Element Input.004", "Index"), ("B", "Integer Math", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (30.43, -192.51), "Frame.010", (("A", "Group.004", "Segment Type"), )),
            "Compare.010": ("FunctionNodeCompare", (245.21, -58.8), "Frame.003", (("A", "Sample Index.006", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-3759.4, -298.47), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (1610.84, 62.53), None, (("Geometry", "Realize Instances", "Geometry"), ("Selection", "Boolean Math.004", "Boolean"), )),
            "Delete Geometry.001": ("GeometryNodeDeleteGeometry", (1611.04, -5.65), None, (("Geometry", "Group", "CP"), ("Selection", "Boolean Math.005", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (33.36, -216.28), "Frame", (("Geometry", "Realize Instances", "Geometry"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (384.22, -327.5), "Frame.005", (("Geometry", "Reroute.018", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-3348.77, -154.84), None, (("Geometry", "Points.004", "Points"), )),
            "For Each Geometry Element Input.004": ("GeometryNodeForeachGeometryElementInput", (211.35, -141.3), "Frame.004", (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Input.005": ("GeometryNodeForeachGeometryElementInput", (-151.6, 272.38), None, (("Geometry", "For Each Geometry Element Output.004", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (3484.43, 83.84), None, (("Prepared Wires", "Set Position", "Geometry"), )),
            "For Each Geometry Element Output.004": ("GeometryNodeForeachGeometryElementOutput", (2020.8, -166.91), "Frame.004", (("Instances", "Geometry to Instance", "Instances"), ("Last and not only seg", "Boolean Math.007", "Boolean"), ("Segment Type", "Group.004", "Segment Type"), )),
            "For Each Geometry Element Output.005": ("GeometryNodeForeachGeometryElementOutput", (2152.23, 73.97), None, (("Mesh", "Switch.001", "Output"), ("Show", "Warning", "Show"), )),
            "Frame": ("NodeFrame", (571.24, -21.14), None, ()),
            "Frame.001": ("NodeFrame", (-3152.65, -90.18), None, ()),
            "Frame.002": ("NodeFrame", (123.35, 1081.62), None, ()),
            "Frame.003": ("NodeFrame", (275.95, -462.35), None, ()),
            "Frame.004": ("NodeFrame", (-2445.88, 585.53), None, ()),
            "Frame.005": ("NodeFrame", (2334.18, 110.15), None, ()),
            "Frame.006": ("NodeFrame", (546.54, -298.24), "Frame.004", ()),
            "Frame.007": ("NodeFrame", (588.71, -30.18), "Frame.002", ()),
            "Frame.008": ("NodeFrame", (37.59, -324.0), "Frame.002", ()),
            "Frame.009": ("NodeFrame", (30.18, -553.24), "Frame.002", ()),
            "Frame.010": ("NodeFrame", (1450.59, -268.91), "Frame.004", ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1186.12, -62.26), "Frame.004", (("Geometry", "SP - Isolate segment", "Segment"), )),
            "Group": ("GeometryNodeGroup", (1099.77, -107.11), None, (("CP", "Realize Instances", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-4116.32, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (3674.43, -3.58), None, (("Prepared Wires", "For Each Geometry Element Output", "Prepared Wires"), )),
            "Group.004": ("GeometryNodeGroup", (1179.92, -197.71), "Frame.004", (("Clamped", "Group.006", "Clamped"), ("Closed Wire", "Group.006", "Is Closed"), ("Is Rational", "Group.005", "Is Rational"), ("Segment CP", "SP - Isolate segment", "Segment"), ("Segment Count", "Group.006", "Segment Count"), )),
            "Group.005": ("GeometryNodeGroup", (916.7, -141.48), "Frame.004", (("Geometry", "SP - Isolate segment", "Segment"), )),
            "Group.006": ("GeometryNodeGroup", (-2885.65, 3.42), None, (("Wire", "Separate Geometry.004", "Selection"), )),
            "Index": ("GeometryNodeInputIndex", (30.1, -129.82), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (29.91, -210.78), "Frame.005", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (65.76, -47.86), "Frame.006", (("Value", "Reroute.006", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (39.3, -248.24), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (29.98, -131.14), "Frame.008", (("Value", "For Each Geometry Element Input.005", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.15, -130.2), "Frame.009", (("Value", "For Each Geometry Element Input.005", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (161.81, -161.07), "Frame.008", (("Value", "Integer Math.002", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (166.46, -161.25), "Frame.009", (("Value", "Integer Math.003", "Value"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (197.48, -259.09), "Frame.005", (("Value", "Index.001", "Index"), ("Value#1", "Reroute.016", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (567.29, -220.95), "Frame.005", (("Value", "Integer Math.008", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (378.64, -273.45), "Frame.005", (("Value", "Integer Math.006", "Value"), ("Value#1", "Reroute.015", "Output"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (76.93, -145.72), "Frame.003", (("Value", "Reroute.008", "Output"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (-3685.76, -91.44), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-3916.32, -320.67), None, (("Mesh", "Group Input", "Mesh"), )),
            "Points.003": ("GeometryNodePoints", (30.17, -222.46), "Frame.004", (("Count", "Group.006", "Segment Count"), )),
            "Points.004": ("GeometryNodePoints", (-3521.41, -251.71), None, (("Count", "Sample Index.003", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (561.77, -141.2), "Frame.005", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (264.87, 51.25), None, (("Geometry", "For Each Geometry Element Input.005", "Element"), )),
            "Reroute": ("NodeReroute", (41.9, -96.36), "Frame.003", (("Input", "For Each Geometry Element Output.004", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (444.96, -850.74), "Frame.002", (("Input", "For Each Geometry Element Input.005", "Index"), )),
            "Reroute.003": ("NodeReroute", (151.24, -858.06), "Frame.002", (("Input", "Reroute.011", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -46.65), "Frame.003", (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (42.94, -117.51), "Frame.003", (("Input", "For Each Geometry Element Output.004", "Segment Type"), )),
            "Reroute.006": ("NodeReroute", (35.21, -81.86), "Frame.006", (("Input", "Group.006", "Segment Count"), )),
            "Reroute.007": ("NodeReroute", (-103.79, -100.67), None, (("Input", "Group.006", "Segment Count"), )),
            "Reroute.008": ("NodeReroute", (39.65, -135.57), "Frame.003", (("Input", "Reroute.007", "Output"), )),
            "Reroute.009": ("NodeReroute", (429.2, -814.78), "Frame.002", (("Input", "Reroute", "Output"), )),
            "Reroute.010": ("NodeReroute", (436.25, -831.52), "Frame.002", (("Input", "Reroute.005", "Output"), )),
            "Reroute.011": ("NodeReroute", (-1.63, -138.91), None, (("Input", "Group.006", "Is Closed"), )),
            "Reroute.012": ("NodeReroute", (94.05, -186.75), "Frame.009", (("Input", "Reroute.007", "Output"), )),
            "Reroute.015": ("NodeReroute", (287.58, -362.2), "Frame.005", (("Input", "Group.006", "Index of first point"), )),
            "Reroute.016": ("NodeReroute", (2064.57, -508.51), None, (("Input", "Boolean Math.008", "Boolean"), )),
            "Reroute.018": ("NodeReroute", (236.69, -79.04), "Frame.005", (("Input", "Group.006", "Wire"), )),
            "SP - Isolate segment": ("GeometryNodeGroup", (632.37, -30.17), "Frame.004", (("Closed Wire", "Group.006", "Is Closed"), ("Segment", "For Each Geometry Element Input.004", "Index"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), ("Wire", "Group.006", "Wire"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (747.65, -112.02), "Frame.005", (("Geometry", "For Each Geometry Element Output.005", "Mesh"), ("Index", "Integer Math.007", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (30.12, -98.73), "Frame.007", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.002", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (579.71, -931.14), "Frame.002", (("Geometry", "Reroute.009", "Output"), ("Index", "Reroute.002", "Output"), ("Value", "For Each Geometry Element Output.004", "Last and not only seg"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-3520.61, -201.08), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (577.76, -133.85), "Frame.008", (("Geometry", "Reroute.009", "Output"), ("Index", "Switch.002", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (589.76, -86.57), "Frame.009", (("Geometry", "Reroute.009", "Output"), ("Index", "Switch.003", "Output"), ("Value", "Reroute.010", "Output"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (86.22, -104.55), "Frame.003", (("Geometry", "Reroute", "Output"), ("Index", "Integer Math.009", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (29.96, -99.86), "Frame.001", (("Geometry", "Curve to Mesh", "Mesh"), ("Selection", "Compare.004", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (915.87, -36.21), "Frame.005", (("Geometry", "Reroute.018", "Output"), ("Position", "Sample Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2708.12, -423.0), None, (("Switch", "Reroute.016", "Output"), ("True", "Reroute.015", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1933.98, -25.1), None, (("False", "Delete Geometry", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Delete Geometry.001", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (336.99, -39.9), "Frame.008", (("False", "Integer Math.002", "Value"), ("Switch", "Reroute.003", "Output"), ("True", "Integer Math.004", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (346.58, -48.05), "Frame.009", (("False", "Integer Math.003", "Value"), ("Switch", "Reroute.003", "Output"), ("True", "Integer Math.005", "Value"), )),
            "Warning": ("GeometryNodeWarning", (1478.65, 483.88), None, (("Show", "Boolean Math.006", "Boolean"), )),
        }