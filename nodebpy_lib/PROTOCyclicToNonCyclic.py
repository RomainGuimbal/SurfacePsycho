from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class PROTOCyclicToNonCyclic(CustomGeometryGroup):
    _name = "PROTO cyclic to Non-Cyclic"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_cyclic_to_non_cyclic", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry).props(hide=True)).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh}, Clamped=False, **{"On Closed Wire": SPIsWireClosed(**{"Wire Control Geom": geometry})}).props(width=180.0)
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=9.5)
        _reroute_1 = g.Reroute().props(label="Wrapped knot needed and all", width=9.5)
        separate_bundle = g.SeparateBundle(sp_segment_info)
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
        sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": reroute}, Degree=degree.output, **{"Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output, **{"Compact Knot Length": compact_knot_length.output}, Clamped=clamped.output, Cyclic=cyclic.output, **{"Added Unique Knot Index": 1}, Iteration=128).props(width=220.0)
        sp_knot_insertion_on_existing_knot_1 = SPKnotInsertionOnExistingKnot(**{"Control Geom": sp_knot_insertion_on_existing_knot.o.control_geom}, Degree=degree.output, **{"Unique Knot": sp_knot_insertion_on_existing_knot.o.unique_knot}, Multiplicity=sp_knot_insertion_on_existing_knot.o.multiplicity, **{"Compact Knot Length": compact_knot_length.output}, Clamped=clamped.output, Cyclic=cyclic.output, **{"Added Unique Knot Index": compact_knot_length.output - 4}, Iteration=128).props(width=220.0)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": sp_knot_insertion_on_existing_knot_1.o.control_geom, "Knot support": sp_knot_insertion_on_existing_knot_1.o.knot_support, "Unique Knot": sp_knot_insertion_on_existing_knot_1.o.unique_knot}, Multiplicity=sp_knot_insertion_on_existing_knot_1.o.multiplicity).props(width=175.0)
        _sp_store_segment_knot_1 = SPStoreSegmentKnot(**{"Segment CP": sp_knot_insertion_on_existing_knot.o.control_geom, "Knot support": sp_knot_insertion_on_existing_knot.o.knot_support, "Unique Knot": unique_knot.output}, Multiplicity=degree.output).props(width=175.0)
        (
            g.Compare.integer.equal(type.output, 1).o.result.switch.geometry(reroute, sp_store_segment_knot)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (857.94, 121.36), None, (("A", "Separate Bundle", "Type"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (49.47, -40.7), None, (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Group Input": ("NodeGroupInput", (-181.79, -89.18), None, ()),
            "Group Output": ("NodeGroupOutput", (2172.22, -115.46), None, (("Geometry", "Switch", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (56.28, -348.3), None, (("Wire Control Geom", "Group Input", "Geometry"), )),
            "Group.011": ("GeometryNodeGroup", (263.4, -222.51), None, (("On Closed Wire", "Group.010", "Is Closed"), ("Segment CP", "Curve to Mesh.001", "Mesh"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (810.78, -548.26), None, (("Value", "Separate Bundle", "Compact Knot Length"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (42.87, 8.33), None, (("Mesh", "Group Input", "Geometry"), )),
            "Reroute": ("NodeReroute", (621.19, -52.0), None, (("Input", "Curve to Mesh.001", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (1092.73, -618.6), None, ()),
            "SP - Knot Insertion on Existing Knot": ("GeometryNodeGroup", (799.32, -120.19), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Control Geom", "Reroute", "Output"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "SP - Knot Insertion on Existing Knot.001": ("GeometryNodeGroup", (1088.21, -126.66), None, (("Added Unique Knot Index", "Integer Math", "Value"), ("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Control Geom", "SP - Knot Insertion on Existing Knot", "Control Geom"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Multiplicity", "SP - Knot Insertion on Existing Knot", "Multiplicity"), ("Unique Knot", "SP - Knot Insertion on Existing Knot", "Unique Knot"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1340.68, -165.41), None, (("Knot support", "SP - Knot Insertion on Existing Knot.001", "Knot Support"), ("Multiplicity", "SP - Knot Insertion on Existing Knot.001", "Multiplicity"), ("Segment CP", "SP - Knot Insertion on Existing Knot.001", "Control Geom"), ("Unique Knot", "SP - Knot Insertion on Existing Knot.001", "Unique Knot"), )),
            "SP - Store Segment Knot.001": ("GeometryNodeGroup", (1190.53, 163.47), None, (("Knot support", "SP - Knot Insertion on Existing Knot", "Knot Support"), ("Multiplicity", "Separate Bundle", "Degree"), ("Segment CP", "SP - Knot Insertion on Existing Knot", "Control Geom"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Separate Bundle": ("NodeSeparateBundle", (478.08, -117.21), None, (("Bundle", "Group.011", "Segment Info"), )),
            "Switch": ("GeometryNodeSwitch", (1575.88, 41.35), None, (("False", "Reroute", "Output"), ("Switch", "Compare", "Result"), ("True", "SP - Store Segment Knot", "Segment CP"), )),
        }