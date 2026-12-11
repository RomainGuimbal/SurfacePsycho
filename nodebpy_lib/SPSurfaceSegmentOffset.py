from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateBezierPatchLoop import SPEvaluateBezierPatchLoop
from nodebpy_lib.SPExtendNURBSSegment import SPExtendNURBSSegment
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPNaturalBoundaryUVSegment import SPNaturalBoundaryUVSegment
from nodebpy_lib.SPOffsetSegmentIntern import SPOffsetSegmentIntern
from nodebpy_lib.SPOffsetSegmentOnSurfaceIntern import SPOffsetSegmentOnSurfaceIntern
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom


class SPSurfaceSegmentOffset(CustomGeometryGroup):
    _name = "SP - Surface Segment Offset"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance = tree.inputs.float("Distance", 0.1, subtype="DISTANCE")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 16, description="Which element to retrieve a value from on the geometry", min_value=1, structure_type="SINGLE", force_non_field=True)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -5, structure_type="SINGLE", force_non_field=True)
        object = tree.inputs.object("Object", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_offset_segment_intern = SPOffsetSegmentIntern(Distance=0.1).props(width=288.08)
        sp_natural_boundary_uv_segment = SPNaturalBoundaryUVSegment(Segment=segment).props(width=172.72)
        with g.Frame():
            object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=172.72)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=172.72)
        compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        compare_1 = g.Compare.integer.equal(g.DomainSize(geometry=sp_rebuild_contour_control_geom, component="INSTANCES").o.instance_count, 0)
        reroute = g.Reroute(input=sp_rebuild_patch_control_geom.o.geom_info).props(width=19.0)
        integer_math = (g.Reroute(input=samples).props(width=19.0).o.output - 1).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": sp_natural_boundary_uv_segment, "Fallback Resolution": integer_math, "Segment Count": 4, "On Closed Wire": True}).props(width=210.0)
        sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment).props(width=160.0)
        separate_bundle = g.SeparateBundle(reroute)
        grid = separate_bundle.items.geometry("Grid", structure_type="SINGLE")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
        v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(sp_isolate_segment_from_flat_list.o.segment_info)
        type = separate_bundle_1.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
        point_count = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle_1.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
        combine_bundle = g.CombineBundle()
        combine_bundle.items.string(type.output, "Type")
        combine_bundle.items.integer(segment_type.output, "Segment Type")
        combine_bundle.items.integer(point_count.output, "Point Count")
        combine_bundle.items.integer(degree.output, "Degree")
        combine_bundle.items.integer(integer_math, "Resolution")
        combine_bundle.items.geometry(knot_support.output, "Knot Support")
        combine_bundle.items.float(knot.output, "Knot")
        combine_bundle.items.float(unique_knot.output, "Unique Knot")
        combine_bundle.items.integer(multiplicity.output, "Multiplicity")
        combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length")
        combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis")
        combine_bundle.items.float(min_parameter.output, "Min Parameter")
        combine_bundle.items.float(max_parameter.output, "Max Parameter")
        combine_bundle.items.boolean(rational.output, "Rational")
        combine_bundle.items.boolean(clamped.output, "Clamped")
        combine_bundle.items.boolean(cyclic.output, "Cyclic")
        switch = compare_1.o.result.switch.geometry(sp_isolate_segment_from_flat_list.o.segment, sp_natural_boundary_uv_segment)
        sp_offset_segment_on_surface_intern = SPOffsetSegmentOnSurfaceIntern(**{"Segment CP": switch, "Segment Info": g.Switch.bundle(false=combine_bundle.o.bundle, true=sp_segment_info)}, Distance=g.Reroute(input=distance).props(width=19.0), **{"Geom Info": reroute, "Tolerence Exponent": g.Reroute(input=tolerence_exponent).props(width=19.0)}).props(width=288.08)
        sp_evaluate_bezier_patch_loop = SPEvaluateBezierPatchLoop(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output, "UV Space Geometry": sp_offset_segment_on_surface_intern}).props(width=240.0, hide=True)
        with g.Frame("Interpolate"):
            store_named_attribute = (sp_evaluate_bezier_patch_loop >> g.StoreNamedAttribute.point.integer(name="Degree", value=3)).props(width=140.0)
            reroute_1 = g.Reroute(input=g.Reroute(input=store_named_attribute.o.geometry).props(width=19.0).o.output).props(width=19.0)
            sp_interpolate_segment = SPInterpolateSegment(CP=reroute_1, **{"Segment Info": SPSegmentInfo(**{"Segment CP": store_named_attribute}).props(width=210.0)}).props(width=375.66)
        sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": sp_interpolate_segment, "Fallback Resolution": 15}).props(width=210.0)
        value = g.Value(1.0)
        sp_extend_nurbs_segment = SPExtendNURBSSegment(**{"NURBS Segment": sp_interpolate_segment, "Segment Info": sp_segment_info_1, "End 1": value, "End 2": value}).props(width=240.0)
        compare.o.result.switch.geometry(sp_extend_nurbs_segment, geometry) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine Bundle": ("NodeCombineBundle", (-251.99, -1176.04), None, (("Clamped", "Separate Bundle.001", "Clamped"), ("Compact Knot Length", "Separate Bundle.001", "Compact Knot Length"), ("Cyclic", "Separate Bundle.001", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot", "Separate Bundle.001", "Knot"), ("Knot Support", "Separate Bundle.001", "Knot Support"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("Min Parameter", "Separate Bundle.001", "Min Parameter"), ("Multiplicity", "Separate Bundle.001", "Multiplicity"), ("Point Count", "Separate Bundle.001", "Point Count"), ("Rational", "Separate Bundle.001", "Rational"), ("Resolution", "Integer Math", "Value"), ("Scaled Basis", "Separate Bundle.001", "Scaled Basis"), ("Segment Type", "Separate Bundle.001", "Segment Type"), ("Type", "Separate Bundle.001", "Type"), ("Unique Knot", "Separate Bundle.001", "Unique Knot"), )),
            "Compare": ("FunctionNodeCompare", (-878.29, -101.14), None, (("A", "Object Info", "Scale"), )),
            "Compare.002": ("FunctionNodeCompare", (-369.89, -598.87), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-697.82, -591.6), None, (("Geometry", "Group.015", "Prepared Wires"), )),
            "Frame": ("NodeFrame", (-1424.65, -326.12), None, ()),
            "Frame.001": ("NodeFrame", (1063.06, -513.49), None, ()),
            "Group Input": ("NodeGroupInput", (-1741.38, -162.76), None, ()),
            "Group Output": ("NodeGroupOutput", (3052.97, -50.72), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (410.6, -724.79), None, (("Distance", "Reroute.002", "Output"), ("Geom Info", "Reroute", "Output"), ("Segment CP", "Switch", "Output"), ("Segment Info", "Switch.004", "Output"), ("Tolerence Exponent", "Reroute.011", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (400.33, -982.01), None, ()),
            "Group.005": ("GeometryNodeGroup", (220.34, -35.88), "Frame.001", (("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (-660.13, -794.15), None, (("Segment", "Group Input", "Segment"), )),
            "Group.007": ("GeometryNodeGroup", (-432.93, -798.06), None, (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Group.006", "Segment"), )),
            "Group.008": ("GeometryNodeGroup", (769.98, -695.38), None, (("Control Grid", "Separate Bundle", "Grid"), ("U Count", "Separate Bundle", "U Count"), ("UV Space Geometry", "Group.001", "Offset Samples"), ("V Count", "Separate Bundle", "V Count"), )),
            "Group.009": ("GeometryNodeGroup", (2375.64, -285.92), None, (("End 1", "Value", "Value"), ("End 2", "Value", "Value"), ("NURBS Segment", "SP - Crop or Extend Curve.003", "Output"), ("Segment Info", "Group.010", "Segment Info"), )),
            "Group.010": ("GeometryNodeGroup", (2048.32, -518.2), None, (("Segment CP", "SP - Crop or Extend Curve.003", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (219.44, -30.31), "Frame", (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Group.015": ("GeometryNodeGroup", (224.48, -374.7), "Frame", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-701.98, -495.72), None, (("Value", "Reroute.009", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.26, -174.99), "Frame", (("Object", "Group Input", "Object"), )),
            "Reroute": ("NodeReroute", (63.05, -879.42), None, (("Input", "Group.014", "Geom Info"), )),
            "Reroute.002": ("NodeReroute", (-760.98, -215.86), None, (("Input", "Group Input", "Distance"), )),
            "Reroute.009": ("NodeReroute", (-818.38, -280.75), None, (("Input", "Group Input", "Samples"), )),
            "Reroute.011": ("NodeReroute", (-829.36, -296.37), None, (("Input", "Group Input", "Tolerence Exponent"), )),
            "Reroute.012": ("NodeReroute", (223.19, -282.93), "Frame.001", (("Input", "Store Named Attribute", "Geometry"), )),
            "Reroute.013": ("NodeReroute", (433.19, -282.93), "Frame.001", (("Input", "Reroute.012", "Output"), )),
            "SP - Crop or Extend Curve.003": ("GeometryNodeGroup", (486.01, -80.39), "Frame.001", (("CP", "Reroute.013", "Output"), ("Segment Info", "Group.005", "Segment Info"), )),
            "SP - Isolate Segment": ("GeometryNodeGroup", (-788.75, -1104.24), None, (("Segment", "Group Input", "Segment"), ("Wires", "Group.015", "Prepared Wires"), )),
            "Separate Bundle": ("NodeSeparateBundle", (560.87, -579.42), None, (("Bundle", "Reroute", "Output"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-524.99, -1198.18), None, (("Bundle", "SP - Isolate Segment", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (30.34, -131.32), "Frame.001", (("Geometry", "Group.008", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (75.72, -951.95), None, (("False", "SP - Isolate Segment", "Segment"), ("Switch", "Compare.002", "Result"), ("True", "Group.006", "Segment"), )),
            "Switch.001": ("GeometryNodeSwitch", (2852.79, -52.53), None, (("False", "Group.009", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (79.54, -1107.33), None, (("False", "Combine Bundle", "Bundle"), ("True", "Group.007", "Segment Info"), )),
            "Value": ("ShaderNodeValue", (2075.36, -346.15), None, ()),
        }