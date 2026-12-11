from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAreBoundingBoxIntersecting import SPAreBoundingBoxIntersecting
from nodebpy_lib.SPCutWireWithSegment import SPCutWireWithSegment
from nodebpy_lib.SPExtendNURBSSegment import SPExtendNURBSSegment
from nodebpy_lib.SPInterpolateIntersectionSamples import SPInterpolateIntersectionSamples
from nodebpy_lib.SPPrepareIntersectionTarget import SPPrepareIntersectionTarget
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSamplePatchPatchIntersectionIntern import SPSamplePatchPatchIntersectionIntern
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPNatrualContour import SPNatrualContour
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPTrimBezierPatch(CustomGeometryGroup):
    _name = "SP - Trim Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_trim_bezier_patches_as_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -5, min_value=-10, max_value=10, structure_type="SINGLE", force_non_field=True)
        sampling = tree.inputs.menu("Sampling", "Count", expanded=True, optional_label=True)
        distance = tree.inputs.float("Distance", 0.005, subtype="DISTANCE")
        sample_count = tree.inputs.integer("Sample Count", 16, min_value=1, max_value=100000)
        cutter_patch = tree.inputs.object("Cutter Patch", optional_label=True)
        keep_other_side = tree.inputs.boolean("Keep Other Side", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=keep_other_side).props(width=19.0)
        object_info = g.ObjectInfo(object=g.Switch.object(false=cutter_patch, true=None).props(hide=True), transform_space="RELATIVE")
        sp_prepare_intersection_target = SPPrepareIntersectionTarget(**{"Target Transform": object_info.o.transform}, Geom=object_info.o.geometry, Meshed=True).props(width=240.0)
        sp_prepare_intersection_target_1 = SPPrepareIntersectionTarget(**{"Target Transform": object_info.o.transform}, Geom=geometry).props(width=240.0)
        with g.Frame("Skip condition"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            separate_bundle = g.SeparateBundle(sp_prepare_intersection_target_1.o.grid)
            grid = separate_bundle.items.geometry("Grid", structure_type="")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle.items.integer("U Count", structure_type="SINGLE")
            separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            separate_bundle_1 = g.SeparateBundle(sp_prepare_intersection_target.o.grid)
            grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="")
            separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
            separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_are_bounding_box_intersecting = SPAreBoundingBoxIntersecting(_named_links=[("Geometry", grid_1.output), ("Geometry", grid.output)])
            boolean_math = (g.BooleanMath.l_not().props(hide=True).o.boolean & compare).props(hide=True) | (~sp_are_bounding_box_intersecting.o.intersects).props(hide=True)
        with g.Frame():
            sp_natrual_contour = SPNatrualContour()
            reroute_1 = g.Reroute(input=sp_prepare_intersection_target_1.o.trim_contour).props(width=19.0)
            domain_size = g.DomainSize(reroute_1).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_1 = (domain_size.o.point_count > 0).props(hide=True)
            sp_prepare_wire = SPPrepareWire(Wire=reroute_1, **{"Auto Close": True}).props(width=180.0)
            switch = compare_1.switch.geometry(sp_natrual_contour, sp_prepare_wire).props(hide=True)
            switch_1 = compare_1.switch.integer(sp_natrual_contour.o.segment_index, sp_prepare_wire.o.segment_index).props(hide=True)
            switch_2 = compare_1.switch.integer(sp_natrual_contour.o.segment_count, sp_prepare_wire.o.segment_count).props(hide=True)
        sp_sample_patch_patch_intersection_intern = SPSamplePatchPatchIntersectionIntern(Iterations=iterations, Tolerence=tolerence, **{"Patch 1": sp_prepare_intersection_target.o.grid, "Patch 2": sp_prepare_intersection_target_1.o.grid, "Distance/Count": g.MenuSwitch.boolean(sampling, {"Distance": False, "Count": True}).o.output}, Distance=distance, Count=sample_count).props(width=300.0)
        with g.Frame():
            realize_instances = (
                SPInterpolateIntersectionSamples(Curves=sp_sample_patch_patch_intersection_intern.o.uv_intersection_patch_2).props(width=260.0)
                >> g.RealizeInstances(realize_to_point_domain=True)
            )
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
            separate_bundle_3 = g.SeparateBundle(sp_prepare_intersection_target_1.o.grid)
            grid_2 = separate_bundle_3.items.geometry("Grid", structure_type="")
            separate_bundle_3.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle_3.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle_3.items.integer("U Count", structure_type="SINGLE")
            separate_bundle_3.items.integer("V Count", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle_3.items.boolean("Cyclic V", structure_type="SINGLE")
            reroute_2 = g.Reroute(input=switch).props(width=19.0)
            _join_geometry = g.JoinGeometry((sp_extend_nurbs_segment, reroute_2))
            store_named_attribute = (SPCutWireWithSegment(Cutter=sp_extend_nurbs_segment, Wire=reroute_2, **{"Segment Index": switch_1, "Segment Count": switch_2, "Is Closed": True, "Keep Other Side": reroute}, Iterations=10, **{"Tolerance Exponent": tolerence}).props(width=200.0) >> g.StoreNamedAttribute.point.boolean(name="Trim Contour", value=True)).props(width=140.0)
            set_shade_smooth = g.SetShadeSmooth.face(g.JoinGeometry((store_named_attribute, grid_2.output)))
        (
            boolean_math.switch.geometry(set_shade_smooth, g.Reroute(input=geometry).props(width=19.0))
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(sp_prepare_intersection_target_1.o.trim_contour, "Trim Contour")
        viewer.items.bundle(sp_prepare_intersection_target_1.o.grid, "Grid")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (206.69, -65.0), "Frame.011", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (604.82, -82.16), "Frame.011", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (430.87, -224.27), "Frame.011", (("Boolean", "SP - Are Bounding Box Intersecting", "Intersects"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (38.93, -40.19), "Frame.011", ()),
            "Compare.001": ("FunctionNodeCompare", (310.05, -54.71), "Frame.003", (("A", "Domain Size.001", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (40.63, -89.82), "Frame.011", (("A", "Object Info.001", "Scale"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (150.46, -54.39), "Frame.003", (("Geometry", "Reroute", "Output"), )),
            "Frame.003": ("NodeFrame", (492.81, -1309.56), None, ()),
            "Frame.004": ("NodeFrame", (1273.24, -785.35), None, ()),
            "Frame.011": ("NodeFrame", (1243.06, 307.94), None, ()),
            "Group": ("GeometryNodeGroup", (155.31, -425.87), "Frame.003", ()),
            "Group Input.001": ("NodeGroupInput", (-592.82, -474.35), None, ()),
            "Group Output": ("NodeGroupOutput", (4708.24, -749.95), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (163.96, -173.56), None, (("Geom", "Object Info.001", "Geometry"), ("Target Transform", "Object Info.001", "Transform"), )),
            "Group.002": ("GeometryNodeGroup", (788.89, -768.23), None, (("Count", "Group Input.001", "Sample Count"), ("Distance", "Group Input.001", "Distance"), ("Distance/Count", "Menu Switch.002", "Output"), ("Iterations", "Group Input.001", "Iterations"), ("Patch 1", "Group.001", "Grid"), ("Patch 2", "Group.003", "Grid"), ("Tolerence", "Group Input.001", "Tolerence"), )),
            "Group.003": ("GeometryNodeGroup", (210.35, -1243.79), None, (("Geom", "Group Input.001", "Geometry"), ("Target Transform", "Object Info.001", "Transform"), )),
            "Group.004": ("GeometryNodeGroup", (30.0, -150.3), "Frame.004", (("Curves", "Group.002", "UV Intersection Patch 2"), )),
            "Group.009": ("GeometryNodeGroup", (1499.61, -254.33), "Frame.004", (("Cutter", "SP - Extend NURBS Segment", "Geometry"), ("Keep Other Side", "Reroute.006", "Output"), ("Segment Count", "Switch.008", "Output"), ("Segment Index", "Switch.007", "Output"), ("Tolerance Exponent", "Group Input.001", "Tolerence"), ("Wire", "Reroute.012", "Output"), )),
            "Group.017": ("GeometryNodeGroup", (155.8, -95.45), "Frame.003", (("Wire", "Reroute", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1992.61, -242.29), "Frame.004", (("Geometry", "Separate Bundle.004", "Grid"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1506.56, -103.59), "Frame.004", (("Geometry", "Reroute.012", "Output"), ("Geometry", "SP - Extend NURBS Segment", "Geometry"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (293.53, -825.03), None, (("Menu", "Group Input.001", "Sampling"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-114.22, -82.63), None, (("Object", "Switch.002", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (350.85, -252.98), "Frame.004", (("Geometry", "Group.004", "Geometry"), )),
            "Reroute": ("NodeReroute", (35.21, -185.44), "Frame.003", (("Input", "Group.003", "Trim Contour"), )),
            "Reroute.001": ("NodeReroute", (607.33, -587.51), None, (("Input", "Group Input.001", "Geometry"), )),
            "Reroute.006": ("NodeReroute", (1405.74, -376.46), None, (("Input", "Group Input.002", "Keep Other Side"), )),
            "Reroute.012": ("NodeReroute", (1440.94, -372.71), "Frame.004", (("Input", "Switch.006", "Output"), )),
            "SP - Are Bounding Box Intersecting": ("GeometryNodeGroup", (224.85, -187.92), "Frame.011", (("Geometry", "Separate Bundle.001", "Grid"), ("Geometry#1", "Separate Bundle", "Grid"), )),
            "SP - Extend NURBS Segment": ("GeometryNodeGroup", (1224.97, -297.66), "Frame.004", (("NURBS Segment", "SP - Store Segment Knot", "Segment CP"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (541.61, -229.71), "Frame.004", (("Segment CP", "Realize Instances", "Geometry"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (998.31, -70.43), "Frame.004", (("Knot support", "Separate Bundle.003", "Knot Support"), ("Multiplicity", "Separate Bundle.003", "Multiplicity"), ("Segment CP", "Realize Instances", "Geometry"), ("Unique Knot", "Separate Bundle.003", "Unique Knot"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.28, -291.9), "Frame.011", (("Bundle", "Group.003", "Grid"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (30.7, -199.58), "Frame.011", (("Bundle", "Group.001", "Grid"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (815.56, -180.91), "Frame.004", (("Bundle", "SP - Segment Info", "Segment Info"), )),
            "Separate Bundle.004": ("NodeSeparateBundle", (1786.13, -154.1), "Frame.004", (("Bundle", "Group.003", "Grid"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (2154.65, -339.29), "Frame.004", (("Mesh", "Join Geometry", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1787.78, -265.68), "Frame.004", (("Geometry", "Group.009", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (4311.55, -732.89), None, (("False", "Set Shade Smooth", "Mesh"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.001", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (-400.96, -299.72), None, (("False", "Group Input.002", "Cutter Patch"), )),
            "Switch.006": ("GeometryNodeSwitch", (456.02, -272.82), "Frame.003", (("False", "Group", "Wire"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Wire"), )),
            "Switch.007": ("GeometryNodeSwitch", (456.02, -322.14), "Frame.003", (("False", "Group", "Segment Index"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Segment Index"), )),
            "Switch.008": ("GeometryNodeSwitch", (456.02, -371.45), "Frame.003", (("False", "Group", "Segment Count"), ("Switch", "Compare.001", "Result"), ("True", "Group.017", "Segment Count"), )),
            "Viewer": ("GeometryNodeViewer", (684.07, -1151.06), None, (("Grid", "Group.003", "Grid"), ("Trim Contour", "Group.003", "Trim Contour"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.002",
                "location": (-609.91, -284.22),
                "parent": None,
                "links": [
                    ("Cutter Patch", "Switch.002", "False"),
                    ("Keep Other Side", "Reroute.006", "Input"),
                ],
            },
        ]