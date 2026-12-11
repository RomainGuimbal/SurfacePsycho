from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPOffsetSegmentIntern import SPOffsetSegmentIntern
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class SPOffsetCurve(CustomGeometryGroup):
    _name = "SP - Offset Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.proto_offset_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        distance = tree.inputs.float("Distance", 0.04000002, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        additional_samples = tree.inputs.integer("Additional Samples", 3, min_value=0, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        target = tree.inputs.object("Target", optional_label=True)
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        plane_normal = tree.inputs.vector("Plane Normal", (0.0, 0.0, 1.0), min_value=-10_000.0, max_value=10_000.0, subtype="XYZ")
        geometry = tree.outputs.geometry("Geometry")

        sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(target).o.geometry}).props(width=295.0)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment).props(width=295.0)
        separate_bundle = g.SeparateBundle(sp_isolate_segment_from_flat_list.o.segment_info)
        type = separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree_1 = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        resolution = separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        combine_bundle = g.CombineBundle()
        combine_bundle.items.string(type.output, "Type", structure_type="DYNAMIC")
        combine_bundle.items.integer(segment_type.output, "Segment Type", structure_type="SINGLE")
        combine_bundle.items.integer(point_count.output, "Point Count", structure_type="DYNAMIC")
        combine_bundle.items.integer(degree_1.output, "Degree", structure_type="SINGLE")
        combine_bundle.items.integer((resolution.output + additional_samples).props(hide=True), "Resolution", structure_type="SINGLE")
        combine_bundle.items.geometry(knot_support.output, "Knot Support", structure_type="")
        combine_bundle.items.float(knot.output, "Knot", structure_type="FIELD")
        combine_bundle.items.float(unique_knot.output, "Unique Knot", structure_type="DYNAMIC")
        combine_bundle.items.integer(multiplicity.output, "Multiplicity", structure_type="DYNAMIC")
        combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length", structure_type="DYNAMIC")
        combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis", structure_type="DYNAMIC")
        combine_bundle.items.float(min_parameter.output, "Min Parameter", structure_type="DYNAMIC")
        combine_bundle.items.float(max_parameter.output, "Max Parameter", structure_type="DYNAMIC")
        combine_bundle.items.boolean(rational.output, "Rational", structure_type="DYNAMIC")
        combine_bundle.items.boolean(clamped.output, "Clamped", structure_type="SINGLE")
        combine_bundle.items.boolean(cyclic.output, "Cyclic", structure_type="SINGLE")
        (
            SPOffsetSegmentIntern(**{"Segment CP": sp_isolate_segment_from_flat_list.o.segment, "Segment Info": combine_bundle.o.bundle}, Distance=distance, Degree=degree, Vector=plane_normal.normalize().props(hide=True)).props(width=240.0)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (878.44, -190.9), None, (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Group Input": ("NodeGroupInput", (-675.58, -10.82), None, ()),
            "Group Output": ("NodeGroupOutput", (1286.38, 56.66), None, (("Geometry", "Group.001", "Segment CP"), )),
            "Group.001": ("GeometryNodeGroup", (989.57, 51.54), None, (("Degree", "Group Input", "Degree"), ("Distance", "Group Input", "Distance"), ("Segment CP", "SP - Rebuild Contour Control Geom.001", "Segment"), ("Segment Info", "Combine Bundle", "Bundle"), ("Vector", "Vector Math", "Vector"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (692.52, -314.18), None, (("Value", "Separate Bundle", "Resolution"), ("Value#1", "Group Input", "Additional Samples"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-365.84, 176.26), None, (("Object", "Group Input", "Target"), )),
            "SP - Rebuild Contour Control Geom": ("GeometryNodeGroup", (-181.06, 120.33), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "SP - Rebuild Contour Control Geom.001": ("GeometryNodeGroup", (162.93, 71.34), None, (("Segment", "Group Input", "Segment"), ("Wires", "SP - Rebuild Contour Control Geom", "Prepared Wires"), )),
            "Separate Bundle": ("NodeSeparateBundle", (485.71, -185.81), None, (("Bundle", "SP - Rebuild Contour Control Geom.001", "Segment Info"), )),
            "Vector Math": ("ShaderNodeVectorMath", (265.81, -216.72), None, (("Vector", "Group Input", "Plane Normal"), )),
        }