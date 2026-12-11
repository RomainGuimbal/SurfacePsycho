from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPCyclicToNonCyclic(CustomGeometryGroup):
    _name = "SP - Cyclic to Non-Cyclic"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_cyclic_to_non_cyclic", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        mesh_island = g.MeshIsland()
        points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        geometry_3 = for_each.generated_items.geometry(name="Geometry")
        separate_bundle = g.SeparateBundle(segment_info.output)
        type = separate_bundle.items.integer("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": segment.output}, Degree=degree.output, **{"Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output, **{"Compact Knot Length": compact_knot_length.output}, Clamped=clamped.output, Cyclic=cyclic.output, Iteration=128).props(width=220.0)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": sp_knot_insertion_on_existing_knot.o.control_geom, "Knot support": sp_knot_insertion_on_existing_knot.o.knot_support, "Unique Knot": sp_knot_insertion_on_existing_knot.o.unique_knot}, Multiplicity=sp_knot_insertion_on_existing_knot.o.multiplicity).props(width=175.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index))
        switch = g.Compare.integer.equal(type.output, 1).o.result.switch.geometry(segment.output, sp_store_segment_knot)
        switch >> geometry_2.input
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": separate_geometry.o.selection}, Closure=closure_zone.closure).props(width=220.0)
        sp_segment_iterator >> geometry_3.input

        geometry_3.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (-462.48, -353.66), None, ()),
            "Closure Output": ("NodeClosureOutput", (678.35, -319.03), None, (("Geometry", "Switch", "Output"), )),
            "Compare": ("FunctionNodeCompare", (258.89, -217.16), None, (("A", "Separate Bundle", "Type"), )),
            "Compare.001": ("FunctionNodeCompare", (532.82, 33.9), None, (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (353.86, 31.79), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1164.84, -3.0), None, (("Geometry", "SP - Knot Insertion on Existing Knot.001", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-443.21, -60.4), None, ()),
            "Group Output": ("NodeGroupOutput", (1411.41, -56.48), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-323.63, 127.62), None, ()),
            "Points": ("GeometryNodePoints", (169.43, -69.57), None, (("Count", "Sample Index", "Value"), )),
            "SP - Knot Insertion on Existing Knot": ("GeometryNodeGroup", (-8.32, -434.06), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Control Geom", "Closure Input", "Segment"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "SP - Knot Insertion on Existing Knot.001": ("GeometryNodeGroup", (902.63, -45.32), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Separate Geometry.001", "Selection"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (272.44, -450.05), None, (("Knot support", "SP - Knot Insertion on Existing Knot", "Knot Support"), ("Multiplicity", "SP - Knot Insertion on Existing Knot", "Multiplicity"), ("Segment CP", "SP - Knot Insertion on Existing Knot", "Control Geom"), ("Unique Knot", "SP - Knot Insertion on Existing Knot", "Unique Knot"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-121.88, 104.07), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-234.66, -435.36), None, (("Bundle", "Closure Input", "Segment Info"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (728.71, -26.12), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (503.42, -272.52), None, (("False", "Closure Input", "Segment"), ("Switch", "Compare", "Result"), ("True", "SP - Store Segment Knot", "Segment CP"), )),
        }