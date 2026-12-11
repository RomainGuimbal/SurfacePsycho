from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPRebuildSegmentFromSamples(CustomGeometryGroup):
    _name = "SP - Rebuild Segment from Samples"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_rebuild_segment_from_samples", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cvs = tree.inputs.geometry("Segment CVs")
        wire_segment_count = tree.inputs.integer("Wire Segment Count", 0)
        new_degree = tree.inputs.integer("New Degree", 3, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        skip_straight = tree.inputs.boolean("Skip straight", False)
        output = tree.outputs.geometry("Output")
        type = tree.outputs.integer("Type", description="0 Bezier, 1 Nurbs, 2 Arc, 3 Circle")

        domain_size = g.DomainSize(segment_cvs).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        reroute = g.Reroute(input=g.Compare.integer.equal(domain_size.o.point_count, 2).o.result & skip_straight).props(width=19.0)
        with g.Frame("Clamped"):
            separate_bundle = g.SeparateBundle(segment_info)
            separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle.items.integer("Point Count", structure_type="SINGLE")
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
            clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            boolean_math = (g.Compare.integer.equal(segment_type.output, 3).o.result | g.Compare.integer.equal(segment_type.output, 5)).props(hide=True)
            boolean_math_1 = ~(boolean_math | (~clamped.output).props(hide=True)).props(hide=True)
        store_named_attribute = (((SPEvaluateSegment(**{"Segment CP": segment_cvs, "Segment Info": segment_info}).props(width=200.0) >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="*")).props(width=170.0, warning_propagation="NONE") >> g.StoreNamedAttribute.point.integer(name="Degree", value=new_degree)).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=True)).props(width=140.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute, "Segment Count": wire_segment_count}, Clamped=boolean_math_1).props(width=180.0)
        sp_interpolate_segment = SPInterpolateSegment(CP=store_named_attribute, **{"Segment Info": sp_segment_info}).props(width=180.0)
        reroute.o.output.switch.geometry(sp_interpolate_segment, segment_cvs) >> output
        reroute.o.output.switch.integer(sp_interpolate_segment.o.type) >> type

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (256.14, 433.22), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Skip straight"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (561.43, -182.99), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (328.08, -369.5), "Frame", (("Boolean", "Separate Bundle.001", "Clamped"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (781.43, -142.07), "Frame", (("Boolean", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (556.54, -222.85), "Frame", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.002", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (101.52, 496.19), None, (("A", "Domain Size.001", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (56.59, -75.55), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.002": ("FunctionNodeCompare", (338.59, -35.81), "Frame", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Compare.003": ("FunctionNodeCompare", (341.47, -194.25), "Frame", (("A", "Separate Bundle.001", "Segment Type"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-66.62, 482.98), None, (("Geometry", "Group Input", "Segment CVs"), )),
            "Frame": ("NodeFrame", (-542.65, -310.2), None, ()),
            "Group": ("GeometryNodeGroup", (592.77, -77.98), None, (("Clamped", "Boolean Math.003", "Boolean"), ("Segment CP", "Store Named Attribute", "Geometry"), ("Segment Count", "Group Input", "Wire Segment Count"), )),
            "Group Input": ("NodeGroupInput", (-1026.76, 7.35), None, ()),
            "Group Output": ("NodeGroupOutput", (1717.6, 85.78), None, (("Output", "Switch", "Output"), ("Type", "Switch.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1137.9, 42.57), None, (("CP", "Store Named Attribute", "Geometry"), ("Segment Info", "Group", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (-467.96, 195.81), None, (("Segment CP", "Group Input", "Segment CVs"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (-143.24, 120.95), None, (("Geometry", "Group.007", "Meshed"), )),
            "Reroute.001": ("NodeReroute", (1340.53, 193.06), None, (("Input", "Boolean Math", "Boolean"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.42, -156.73), "Frame", (("Bundle", "Group Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (271.33, 135.39), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare.001", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (73.02, 105.98), None, (("Geometry", "Remove Named Attribute", "Geometry"), ("Value", "Group Input", "New Degree"), )),
            "Switch": ("GeometryNodeSwitch", (1485.76, 227.88), None, (("False", "Group.002", "Output"), ("Switch", "Reroute.001", "Output"), ("True", "Group Input", "Segment CVs"), )),
            "Switch.001": ("GeometryNodeSwitch", (1487.58, -27.11), None, (("False", "Group.002", "Type"), ("Switch", "Reroute.001", "Output"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (-104.72, -176.64), None, ()),
        }