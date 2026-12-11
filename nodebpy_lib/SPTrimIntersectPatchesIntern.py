from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPExtendNURBSSegment import SPExtendNURBSSegment
from nodebpy_lib.SPInterpolateIntersectionSamples import SPInterpolateIntersectionSamples
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSamplePatchPatchIntersectionIntern import SPSamplePatchPatchIntersectionIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPTrimIntersectPatchesIntern(CustomGeometryGroup):
    _name = "SP - Trim-Intersect Patches [Intern] "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        distance_count = tree.inputs.boolean("Distance/Count", False)
        distance = tree.inputs.float("Distance", 0.005, subtype="DISTANCE")
        count = tree.inputs.integer("Count", 16, min_value=1, max_value=100000)
        with tree.inputs.panel("Patch 1"):
            grid = tree.inputs.bundle("Grid")
            trim_contour_1 = tree.inputs.geometry("Trim Contour 1")
            keep_other_side_1 = tree.inputs.boolean("Keep Other Side 1", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Patch 2"):
            grid_1 = tree.inputs.bundle("Grid")
            trim_contour_2 = tree.inputs.geometry("Trim Contour 2")
            keep_other_side_2 = tree.inputs.boolean("Keep Other Side 2", False, structure_type="SINGLE", force_non_field=True)
        geometry = tree.outputs.geometry("Geometry")

        sp_sample_patch_patch_intersection_intern = SPSamplePatchPatchIntersectionIntern(Iterations=iterations, Tolerence=tolerence, **{"Patch 1": grid, "Patch 2": grid_1, "Distance/Count": distance_count}, Distance=distance, Count=count).props(width=300.0)
        with g.Frame("Natrual Boundary"):
            store_named_attribute = (SPGridMesh(**{"Shade Smooth": False}).props(width=213.8) >> g.MeshToCurve.faces() >> g.CurveToMesh() >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=True)).props(width=140.0)
            sp_prepare_wire = SPPrepareWire(Wire=store_named_attribute, **{"Auto Close": True}).props(width=180.0)
        with g.Frame():
            reroute = g.Reroute(input=trim_contour_1).props(width=19.0)
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare = (domain_size.o.point_count > 0).props(hide=True)
            sp_prepare_wire_1 = SPPrepareWire(Wire=reroute, **{"Auto Close": True}).props(width=180.0)
            switch = compare.switch.geometry(sp_prepare_wire, sp_prepare_wire_1).props(hide=True)
            switch_1 = compare.switch.integer(sp_prepare_wire.o.segment_index, sp_prepare_wire_1.o.segment_index).props(hide=True)
            switch_2 = compare.switch.integer(sp_prepare_wire.o.segment_count, sp_prepare_wire_1.o.segment_count).props(hide=True)
        with g.Frame():
            reroute_1 = g.Reroute(input=trim_contour_2).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_1 = (domain_size_1.o.point_count > 0).props(hide=True)
            sp_prepare_wire_2 = SPPrepareWire(Wire=reroute_1, **{"Auto Close": True}).props(width=180.0)
            switch_3 = compare_1.switch.geometry(sp_prepare_wire, sp_prepare_wire_2).props(hide=True)
            switch_4 = compare_1.switch.integer(sp_prepare_wire.o.segment_index, sp_prepare_wire_2.o.segment_index).props(hide=True)
            switch_5 = compare_1.switch.integer(sp_prepare_wire.o.segment_count, sp_prepare_wire_2.o.segment_count).props(hide=True)
        reroute_2 = g.Reroute(input=keep_other_side_1).props(width=19.0)
        reroute_3 = g.Reroute(input=keep_other_side_2).props(width=19.0)
        separate_bundle = g.SeparateBundle(grid)
        grid_2 = separate_bundle.items.geometry("Grid", structure_type="")
        separate_bundle.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle.items.integer("Degree V", structure_type="SINGLE")
        separate_bundle.items.integer("U Count", structure_type="SINGLE")
        separate_bundle.items.integer("V Count", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
        reroute_4 = g.Reroute(input=grid_2.output).props(width=19.0)
        separate_bundle_1 = g.SeparateBundle(grid_1)
        grid_3 = separate_bundle_1.items.geometry("Grid", structure_type="")
        separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
        separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
        separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
        separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
        separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
        reroute_5 = g.Reroute(input=grid_3.output).props(width=19.0)
        with g.Frame():
            realize_instances = (
                SPInterpolateIntersectionSamples(Curves=sp_sample_patch_patch_intersection_intern.o.uv_intersection_patch_2).props(width=260.0)
                >> g.RealizeInstances(realize_to_point_domain=True)
            )
            reroute_6 = g.Reroute(input=tolerence).props(width=19.0)
            sp_segment_info = SPSegmentInfo(**{"Segment CP": realize_instances}).props(width=210.0)
            separate_bundle_2 = g.SeparateBundle(sp_segment_info)
            separate_bundle_2.items.string("Type", structure_type="SINGLE")
            separate_bundle_2.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_2.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle_2.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_2.items.integer("Resolution", structure_type="SINGLE")
            knot_support = separate_bundle_2.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_2.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle_2.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle_2.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_2.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_2.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_2.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_2.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_2.items.boolean("Cyclic", structure_type="SINGLE")
            sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": realize_instances, "Knot support": knot_support.output, "Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output).props(width=175.0)
            sp_extend_nurbs_segment = SPExtendNURBSSegment(**{"NURBS Segment": sp_store_segment_knot, "Segment Info": sp_segment_info, "End 1": 2.0, "End 2": 2.0})
            reroute_7 = g.Reroute(input=switch_3).props(width=19.0)
            _join_geometry = g.JoinGeometry((sp_extend_nurbs_segment, reroute_7))
            store_named_attribute_1 = (SPCutWireWithSegment(Cutter=sp_extend_nurbs_segment, Wire=reroute_7, **{"Segment Index": switch_4, "Segment Count": switch_5, "Is Closed": True, "Keep Other Side": reroute_3}, Iterations=10, **{"Tolerance Exponent": reroute_6}).props(width=200.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(g.JoinGeometry((reroute_5, store_named_attribute_1))), Menu="Bezier Surface").props(width=200.0)
        with g.Frame():
            realize_instances_1 = (
                SPInterpolateIntersectionSamples(Curves=sp_sample_patch_patch_intersection_intern.o.uv_intersection_patch_1).props(width=260.0)
                >> g.RealizeInstances(realize_to_point_domain=True)
            )
            sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": realize_instances_1}).props(width=210.0)
            separate_bundle_3 = g.SeparateBundle(sp_segment_info_1)
            separate_bundle_3.items.string("Type", structure_type="SINGLE")
            separate_bundle_3.items.integer("Segment Type", structure_type="SINGLE")
            separate_bundle_3.items.integer("Point Count", structure_type="SINGLE")
            separate_bundle_3.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_3.items.integer("Resolution", structure_type="SINGLE")
            knot_support_1 = separate_bundle_3.items.geometry("Knot Support", structure_type="SINGLE")
            separate_bundle_3.items.float("Knot", structure_type="FIELD")
            unique_knot_1 = separate_bundle_3.items.float("Unique Knot", structure_type="FIELD")
            multiplicity_1 = separate_bundle_3.items.integer("Multiplicity", structure_type="FIELD")
            separate_bundle_3.items.integer("Compact Knot Length", structure_type="SINGLE")
            separate_bundle_3.items.matrix("Scaled Basis", structure_type="SINGLE")
            separate_bundle_3.items.float("Min Parameter", structure_type="SINGLE")
            separate_bundle_3.items.float("Max Parameter", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Rational", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Clamped", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Cyclic", structure_type="SINGLE")
            sp_store_segment_knot_1 = SPStoreSegmentKnot(**{"Segment CP": realize_instances_1, "Knot support": knot_support_1.output, "Unique Knot": unique_knot_1.output}, Multiplicity=multiplicity_1.output).props(width=175.0)
            sp_extend_nurbs_segment_1 = SPExtendNURBSSegment(**{"NURBS Segment": sp_store_segment_knot_1, "Segment Info": sp_segment_info_1, "End 1": 2.0, "End 2": 2.0})
            reroute_8 = g.Reroute(input=switch).props(width=19.0)
            _join_geometry_1 = g.JoinGeometry((sp_extend_nurbs_segment_1, reroute_8))
            store_named_attribute_2 = (SPCutWireWithSegment(Cutter=sp_extend_nurbs_segment_1, Wire=reroute_8, **{"Segment Index": switch_1, "Segment Count": switch_2, "Is Closed": True, "Keep Other Side": reroute_2}, Iterations=10, **{"Tolerance Exponent": reroute_6}).props(width=200.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
            sp_set_patch_instance_type_1 = SPSetPatchInstanceType(Geometry=g.GeometryToInstance(g.JoinGeometry((store_named_attribute_2, reroute_4))), Menu="Bezier Surface").props(width=200.0)
        join_geometry_2 = g.JoinGeometry((sp_set_patch_instance_type, sp_set_patch_instance_type_1))

        join_geometry_2 >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (308.67, -54.66), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.001": ("FunctionNodeCompare", (310.05, -54.35), "Frame.003", (("A", "Domain Size.001", "Point Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (442.05, -149.65), "Frame.001", (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (149.08, -54.33), "Frame.002", (("Geometry", "Reroute.001", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (150.46, -54.02), "Frame.003", (("Geometry", "Reroute", "Output"), )),
            "Frame.001": ("NodeFrame", (-2531.65, -828.61), None, ()),
            "Frame.002": ("NodeFrame", (-1934.74, -326.45), None, ()),
            "Frame.003": ("NodeFrame", (-1937.17, 159.55), None, ()),
            "Frame.004": ("NodeFrame", (-983.65, 925.29), None, ()),
            "Frame.005": ("NodeFrame", (-1017.0, 360.53), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (2121.59, -270.6), "Frame.004", (("Geometry", "Join Geometry", "Geometry"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (2146.24, -93.42), "Frame.005", (("Geometry", "Join Geometry.003", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-2672.42, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2506.02, 427.64), None, (("Geometry", "Join Geometry.002", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-1700.21, 641.2), None, (("Count", "Group Input", "Count"), ("Distance", "Group Input", "Distance"), ("Distance/Count", "Group Input", "Distance/Count"), ("Iterations", "Group Input", "Iterations"), ("Patch 1", "Group Input", "Grid"), ("Patch 2", "Group Input", "Grid#1"), ("Tolerence", "Group Input", "Tolerence"), )),
            "Group.002": ("GeometryNodeGroup", (30.12, -159.47), "Frame.005", (("Curves", "Group.001", "UV Intersection Patch 2"), )),
            "Group.003": ("GeometryNodeGroup", (30.03, -251.12), "Frame.004", (("Curves", "Group.001", "UV Intersection Patch 1"), )),
            "Group.006": ("GeometryNodeGroup", (1485.75, -139.33), "Frame.005", (("Cutter", "SP - Extend NURBS Segment.001", "Geometry"), ("Keep Other Side", "Reroute.007", "Output"), ("Segment Count", "Switch.004", "Output"), ("Segment Index", "Switch.003", "Output"), ("Tolerance Exponent", "Reroute.005", "Output"), ("Wire", "Reroute.011", "Output"), )),
            "Group.007": ("GeometryNodeGroup", (30.18, -95.0), "Frame.001", ()),
            "Group.009": ("GeometryNodeGroup", (1450.68, -184.92), "Frame.004", (("Cutter", "SP - Extend NURBS Segment", "Geometry"), ("Keep Other Side", "Reroute.006", "Output"), ("Segment Count", "Switch.007", "Output"), ("Segment Index", "Switch.006", "Output"), ("Tolerance Exponent", "Reroute.005", "Output"), ("Wire", "Reroute.012", "Output"), )),
            "Group.013": ("GeometryNodeGroup", (798.27, -56.01), "Frame.001", (("Wire", "Store Named Attribute", "Geometry"), )),
            "Group.014": ("GeometryNodeGroup", (2311.91, -264.6), "Frame.004", (("Geometry", "Geometry to Instance", "Instances"), )),
            "Group.015": ("GeometryNodeGroup", (2334.4, -54.1), "Frame.005", (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "Group.016": ("GeometryNodeGroup", (116.57, -147.5), "Frame.002", (("Wire", "Reroute.001", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (117.95, -147.19), "Frame.003", (("Wire", "Reroute", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1947.23, -293.0), "Frame.004", (("Geometry", "Reroute.003", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1457.63, -34.18), "Frame.004", (("Geometry", "Reroute.012", "Output"), ("Geometry", "SP - Extend NURBS Segment", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2009.49, 429.22), None, (("Geometry", "Group.014", "Geometry"), ("Geometry", "Group.015", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1981.45, -110.52), "Frame.005", (("Geometry", "Reroute.004", "Output"), ("Geometry", "Store Named Attribute.002", "Geometry"), )),
            "Join Geometry.004": ("GeometryNodeJoinGeometry", (1448.8, -30.33), "Frame.005", (("Geometry", "Reroute.011", "Output"), ("Geometry", "SP - Extend NURBS Segment.001", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (288.92, -158.53), "Frame.001", (("Mesh", "Group.007", "Mesh"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (306.01, -267.31), "Frame.004", (("Geometry", "Group.003", "Geometry"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (310.12, -175.73), "Frame.005", (("Geometry", "Group.002", "Geometry"), )),
            "Reroute": ("NodeReroute", (35.21, -185.07), "Frame.003", (("Input", "Group Input", "Trim Contour 1"), )),
            "Reroute.001": ("NodeReroute", (35.21, -189.05), "Frame.002", (("Input", "Group Input", "Trim Contour 2"), )),
            "Reroute.003": ("NodeReroute", (629.18, 1042.36), None, (("Input", "Separate Bundle.002", "Grid"), )),
            "Reroute.004": ("NodeReroute", (555.22, 1006.53), None, (("Input", "Separate Bundle.003", "Grid"), )),
            "Reroute.005": ("NodeReroute", (1232.72, -396.5), "Frame.005", (("Input", "Group Input", "Tolerence"), )),
            "Reroute.006": ("NodeReroute", (107.37, -216.74), None, (("Input", "Group Input", "Keep Other Side 1"), )),
            "Reroute.007": ("NodeReroute", (334.08, -239.91), None, (("Input", "Group Input", "Keep Other Side 2"), )),
            "Reroute.011": ("NodeReroute", (1371.19, -276.93), "Frame.005", (("Input", "Switch.002", "Output"), )),
            "Reroute.012": ("NodeReroute", (1380.5, -301.38), "Frame.004", (("Input", "Switch.005", "Output"), )),
            "SP - Extend NURBS Segment": ("GeometryNodeGroup", (1176.05, -228.25), "Frame.004", (("NURBS Segment", "SP - Store Segment Knot", "Segment CP"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Extend NURBS Segment.001": ("GeometryNodeGroup", (1184.26, -112.03), "Frame.005", (("NURBS Segment", "SP - Store Segment Knot.001", "Segment CP"), ("Segment Info", "SP - Segment Info.001", "Segment Info"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (506.51, -50.34), "Frame.004", (("Segment CP", "Realize Instances", "Geometry"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (501.86, -141.04), "Frame.005", (("Segment CP", "Realize Instances.001", "Geometry"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (941.78, -71.56), "Frame.004", (("Knot support", "Separate Bundle.001", "Knot Support"), ("Multiplicity", "Separate Bundle.001", "Multiplicity"), ("Segment CP", "Realize Instances", "Geometry"), ("Unique Knot", "Separate Bundle.001", "Unique Knot"), )),
            "SP - Store Segment Knot.001": ("GeometryNodeGroup", (952.74, -119.8), "Frame.005", (("Knot support", "Separate Bundle", "Knot Support"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Segment CP", "Realize Instances.001", "Geometry"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Separate Bundle": ("NodeSeparateBundle", (785.22, -207.09), "Frame.005", (("Bundle", "SP - Segment Info.001", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (751.86, -180.37), "Frame.004", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (-1734.66, 1195.97), None, (("Bundle", "Group Input", "Grid"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (-1734.66, 1111.1), None, (("Bundle", "Group Input", "Grid#1"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (604.91, -111.85), "Frame.001", (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1738.85, -196.27), "Frame.004", (("Geometry", "Group.009", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (1763.63, -138.8), "Frame.005", (("Geometry", "Group.006", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (519.68, -126.53), "Frame.002", (("False", "Group.013", "Wire"), ("Switch", "Compare", "Result"), ("True", "Group.016", "Wire"), )),
            "Switch.003": ("GeometryNodeSwitch", (519.68, -175.84), "Frame.002", (("False", "Group.013", "Segment Index"), ("Switch", "Compare", "Result"), ("True", "Group.016", "Segment Index"), )),
            "Switch.004": ("GeometryNodeSwitch", (519.68, -225.16), "Frame.002", (("False", "Group.013", "Segment Count"), ("Switch", "Compare", "Result"), ("True", "Group.016", "Segment Count"), )),
            "Switch.005": ("GeometryNodeSwitch", (521.06, -126.22), "Frame.003", (("False", "Group.013", "Wire"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Wire"), )),
            "Switch.006": ("GeometryNodeSwitch", (521.06, -175.53), "Frame.003", (("False", "Group.013", "Segment Index"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Segment Index"), )),
            "Switch.007": ("GeometryNodeSwitch", (521.06, -224.84), "Frame.003", (("False", "Group.013", "Segment Count"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Segment Count"), )),
        }