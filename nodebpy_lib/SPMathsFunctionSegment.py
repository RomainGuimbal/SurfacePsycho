import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCatenaryFromSegment import SPCatenaryFromSegment
from nodebpy_lib.SPConicFrom3Points import SPConicFrom3Points
from nodebpy_lib.SPInterpolationHelixOrSine import SPInterpolationHelixOrSine
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPMathsFunctionSegment(CustomGeometryGroup):
    _name = "SP - Maths Function Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        function = tree.inputs.menu("Function", "Catenary", optional_label=True, structure_type="SINGLE", force_non_field=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        all_segments = tree.inputs.boolean("All Segments", False, structure_type="SINGLE", force_non_field=True)
        sample_count = tree.inputs.integer("Sample Count", 10, description="Number of vertices on the line", min_value=2, max_value=10000)
        factor = tree.inputs.float("Factor", 0.5, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        phase = tree.inputs.float("Phase", 0.0, min_value=-math.pi, max_value=math.pi, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index", structure_type="DYNAMIC")
        segment_1 = closure_zone.inputs.geometry("Segment", structure_type="")
        closure_zone.inputs.bundle("Segment Info", structure_type="")
        closure_zone.inputs.integer("Segment Count", structure_type="DYNAMIC")
        geometry_2 = closure_zone.outputs.geometry("Geometry", structure_type="")
        domain_size = g.DomainSize(segment_1.output).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        compare = g.Compare.integer.not_equal(domain_size.o.point_count, 3)
        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=221.34)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=segment).props(width=221.34)
        menu_switch = g.MenuSwitch.integer(function, {"Catenary": 0, "Sine Wave": 1, "Helix": 2, "Conic": 3})
        _reroute = g.Reroute().props(label="Cycloid", width=19.0)
        _reroute_1 = g.Reroute().props(label="...", width=19.0)
        switch = compare.o.result.switch.geometry(SPConicFrom3Points(Input=segment_1.output, Factor=factor).props(width=234.85), segment_1.output)
        switch_1 = menu_switch.o.conic.switch.integer(sample_count)
        sp_catenary_from_segment = SPCatenaryFromSegment(Input=segment_1.output, **{"Sample Count": switch_1}).props(width=253.36)
        sp_interpolation_helix_or_sine = SPInterpolationHelixOrSine(Input=segment_1.output, Count=switch_1, Phase=phase).props(width=258.45)
        sp_interpolation_helix_or_sine_1 = SPInterpolationHelixOrSine(Input=segment_1.output, Count=switch_1, **{"Sine/Helix": True}, Phase=phase).props(width=258.45)
        index_switch = g.IndexSwitch.geometry(menu_switch.o.output, (compare.o.result.switch.geometry(sp_catenary_from_segment, segment_1.output), compare.o.result.switch.geometry(sp_interpolation_helix_or_sine, segment_1.output), compare.o.result.switch.geometry(sp_interpolation_helix_or_sine_1, segment_1.output), switch))
        index_switch >> geometry_2.input
        with g.Frame():
            evaluate_closure = g.EvaluateClosure(closure_zone.closure)
            evaluate_closure.inputs.integer(name="Index")
            evaluate_closure.inputs.geometry(sp_isolate_segment.o.segment, "Segment")
            evaluate_closure.inputs.bundle(name="Segment Info")
            evaluate_closure.inputs.integer(name="Segment Count")
            geometry_3 = evaluate_closure.outputs.geometry("Geometry")
            boolean_math = g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1).o.result | g.NamedAttribute.boolean("Endpoints").o.attribute
            store_named_attribute = (SPSegmentIterator(**{"Wire Control Geom": sp_prepare_wire}, Closure=closure_zone.closure, **{"Overwrite Knot": True}).props(width=160.0) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=boolean_math)).props(width=140.0)
            (
                all_segments.switch.geometry(g.JoinGeometry((geometry_3.output, sp_isolate_segment.o.inverted)), store_named_attribute)
                >> g.MergeByDistance(selection=g.NamedAttribute.boolean("Endpoints").o.attribute, distance=0.0001)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (398.17, -641.69), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Named Attribute", "Attribute"), )),
            "Closure Input": ("NodeClosureInput", (1193.04, -1339.34), None, ()),
            "Closure Output": ("NodeClosureOutput", (2468.18, -1265.58), None, (("Geometry", "Index Switch", "Output"), )),
            "Compare": ("FunctionNodeCompare", (191.15, -615.67), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.001": ("FunctionNodeCompare", (1664.89, -1420.21), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1497.66, -1433.67), None, (("Geometry", "Closure Input", "Segment"), )),
            "Evaluate Closure": ("NodeEvaluateClosure", (84.26, -30.38), "Frame", (("Closure", "Closure Output", "Closure"), ("Segment", "Group.001", "Segment"), )),
            "Frame": ("NodeFrame", (2751.88, -708.88), None, ()),
            "Group": ("GeometryNodeGroup", (1527.03, -2000.43), None, (("Factor", "Group Input", "Factor"), ("Input", "Closure Input", "Segment"), )),
            "Group Input": ("NodeGroupInput", (562.79, -1052.39), None, ()),
            "Group Output": ("NodeGroupOutput", (1273.82, -213.65), "Frame", (("Geometry", "Merge by Distance", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1637.55, -512.33), None, (("Closed Wire", "Group.002", "Is Closed"), ("Segment", "Group Input", "Segment"), ("Segment Count", "Group.002", "Segment Count"), ("Segment index", "Group.002", "Segment Index"), ("Wire", "Group.002", "Wire"), )),
            "Group.002": ("GeometryNodeGroup", (1207.51, -619.88), None, (("Wire", "Group Input", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (1534.36, -1269.89), None, (("Input", "Closure Input", "Segment"), ("Sample Count", "Switch.005", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (2256.15, -1339.49), None, (("0", "Switch.001", "Output"), ("1", "Switch.002", "Output"), ("2", "Switch.003", "Output"), ("3", "Switch.004", "Output"), ("Index", "Menu Switch.001", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (520.43, -160.44), "Frame", (("Geometry", "Evaluate Closure", "Geometry"), ("Geometry", "Group.001", "Inverted"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (974.91, -972.2), None, (("Menu", "Group Input", "Function"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1108.49, -209.86), "Frame", (("Geometry", "Switch", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (196.87, -791.23), "Frame", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (928.17, -351.84), "Frame", ()),
            "Reroute": ("GeometryNodeGroup", (1520.17, -1577.97), None, (("Count", "Switch.005", "Output"), ("Input", "Closure Input", "Segment"), ("Phase", "Group Input", "Phase"), )),
            "Reroute.003": ("NodeReroute", (2277.76, -1211.05), None, ()),
            "Reroute.004": ("NodeReroute", (2295.72, -1236.38), None, ()),
            "Reroute.005": ("GeometryNodeGroup", (1518.93, -1779.76), None, (("Count", "Switch.005", "Output"), ("Input", "Closure Input", "Segment"), ("Phase", "Group Input", "Phase"), )),
            "SP - Segment Iterator": ("GeometryNodeGroup", (81.26, -356.34), "Frame", (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group.002", "Wire"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (565.61, -357.32), "Frame", (("Geometry", "SP - Segment Iterator", "Geometry"), ("Value", "Boolean Math", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (833.9, -160.67), "Frame", (("False", "Join Geometry", "Geometry"), ("Switch", "Group Input", "All Segments"), ("True", "Store Named Attribute", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1948.6, -1267.89), None, (("False", "Group.003", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Closure Input", "Segment"), )),
            "Switch.002": ("GeometryNodeSwitch", (1947.32, -1425.86), None, (("False", "Reroute", "Segment"), ("Switch", "Compare.001", "Result"), ("True", "Closure Input", "Segment"), )),
            "Switch.003": ("GeometryNodeSwitch", (1946.58, -1603.76), None, (("False", "Reroute.005", "Segment"), ("Switch", "Compare.001", "Result"), ("True", "Closure Input", "Segment"), )),
            "Switch.004": ("GeometryNodeSwitch", (1952.88, -1796.46), None, (("False", "Group", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Closure Input", "Segment"), )),
            "Switch.005": ("GeometryNodeSwitch", (1202.9, -1133.43), None, (("False", "Group Input", "Sample Count"), ("Switch", "Menu Switch.001", "Conic"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.17, -670.62), "Frame", ()),
        }