from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAreBoundingBoxIntersecting import SPAreBoundingBoxIntersecting
from nodebpy_lib.SPPrepareIntersectionTarget import SPPrepareIntersectionTarget
from nodebpy_lib.SPTrimIntersectPatchesIntern import SPTrimIntersectPatchesIntern


class SPTrimBezierPatchesAsCompound(CustomGeometryGroup):
    _name = "SP - Trim Bezier Patches as Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_trim_bezier_patches_as_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -5, min_value=-10, max_value=10, structure_type="SINGLE", force_non_field=True)
        sampling = tree.inputs.menu("Sampling", "Count", expanded=True, optional_label=True)
        distance = tree.inputs.float("Distance", 0.01, min_value=0.00001, subtype="DISTANCE")
        sample_count = tree.inputs.integer("Sample Count", 16, min_value=1, max_value=100000)
        with tree.inputs.panel("Patch 1"):
            use_self = tree.inputs.boolean("Use Self", False, structure_type="SINGLE", force_non_field=True)
            object = tree.inputs.object("Object", optional_label=True)
            self_patch = tree.inputs.integer("Self Patch", 0, structure_type="SINGLE", force_non_field=True)
            keep_other_side = tree.inputs.boolean("Keep Other Side", False)
        with tree.inputs.panel("Patch 2"):
            use_self_1 = tree.inputs.boolean("Use Self", False, structure_type="SINGLE", force_non_field=True)
            object_1 = tree.inputs.object("Object", optional_label=True)
            self_patch_1 = tree.inputs.integer("Self Patch", 0, structure_type="SINGLE", force_non_field=True)
            keep_other_side_1 = tree.inputs.boolean("Keep Other Side", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        boolean_math = (~use_self).props(hide=True)
        boolean_math_1 = (~use_self_1).props(hide=True)
        index = g.Index()
        separate_components = g.SeparateComponents(geometry).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
        compare = g.Compare.integer.equal(index, use_self.switch.integer(true=self_patch).props(hide=True)).props(hide=True)
        realize_instances = g.RealizeInstances(g.SeparateGeometry.instance(separate_components.o.instances, compare).o.selection)
        object_info = g.ObjectInfo(object=use_self.switch.object(object, None).props(hide=True), transform_space="RELATIVE").props(hide=True)
        compare_1 = g.Compare.integer.equal(index, use_self_1.switch.integer(true=self_patch_1).props(hide=True)).props(hide=True)
        realize_instances_1 = g.RealizeInstances(g.SeparateGeometry.instance(separate_components.o.instances, compare_1).o.selection)
        separate_geometry = g.SeparateGeometry.instance(separate_components.o.instances, (use_self & compare).props(hide=True) | (use_self_1 & compare_1).props(hide=True))
        object_info_1 = g.ObjectInfo(object=use_self_1.switch.object(object_1, None).props(hide=True), transform_space="RELATIVE").props(hide=True)
        switch = boolean_math_1.switch.geometry(realize_instances_1, object_info_1.o.geometry).props(hide=True)
        sp_prepare_intersection_target = SPPrepareIntersectionTarget(**{"Target Transform": boolean_math.switch.matrix(true=object_info.o.transform).props(hide=True)}, Geom=boolean_math.switch.geometry(realize_instances, object_info.o.geometry).props(hide=True), Meshed=boolean_math).props(width=240.0)
        sp_prepare_intersection_target_1 = SPPrepareIntersectionTarget(**{"Target Transform": boolean_math_1.switch.matrix(true=object_info_1.o.transform).props(hide=True)}, Geom=switch, Meshed=boolean_math_1).props(width=240.0)
        with g.Frame("Skip condition"):
            compare_2 = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_3 = g.Compare(a=object_info_1.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            boolean_math_2 = (((~use_self).props(hide=True) & compare_2).props(hide=True) | ((~use_self_1).props(hide=True) & compare_3).props(hide=True)).props(hide=True)
            separate_bundle = g.SeparateBundle(sp_prepare_intersection_target.o.grid)
            grid = separate_bundle.items.geometry("Grid", structure_type="")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle.items.integer("U Count", structure_type="SINGLE")
            separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            separate_bundle_1 = g.SeparateBundle(sp_prepare_intersection_target_1.o.grid)
            grid_1 = separate_bundle_1.items.geometry("Grid", structure_type="")
            separate_bundle_1.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle_1.items.integer("Degree V", structure_type="SINGLE")
            separate_bundle_1.items.integer("U Count", structure_type="SINGLE")
            separate_bundle_1.items.integer("V Count", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle_1.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_are_bounding_box_intersecting = SPAreBoundingBoxIntersecting(_named_links=[("Geometry", grid.output), ("Geometry", grid_1.output)])
            boolean_math_3 = boolean_math_2 | (~sp_are_bounding_box_intersecting.o.intersects).props(hide=True)
        set_shade_smooth = (
            SPTrimIntersectPatchesIntern(Iterations=g.Reroute(input=iterations).props(width=19.0), Tolerence=g.Reroute(input=tolerence).props(width=19.0), **{"Distance/Count": g.MenuSwitch.boolean(sampling, {"Distance": False, "Count": True}).o.output}, Distance=g.Reroute(input=distance).props(width=19.0), Count=g.Reroute(input=sample_count).props(width=19.0), **{"Trim Contour 1": sp_prepare_intersection_target.o.trim_contour, "Keep Other Side 1": g.Reroute(input=keep_other_side).props(width=19.0), "Trim Contour 2": sp_prepare_intersection_target_1.o.trim_contour, "Keep Other Side 2": g.Reroute(input=keep_other_side_1).props(width=19.0)}, _named_links=[("Grid", sp_prepare_intersection_target.o.grid), ("Grid", sp_prepare_intersection_target_1.o.grid)]).props(width=260.0)
            >> g.SetShadeSmooth.face()
        )
        (
            boolean_math_3.switch.geometry(g.JoinGeometry((set_shade_smooth, separate_geometry.o.inverted)), g.Reroute(input=geometry).props(width=19.0))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (197.78, -65.0), "Frame.011", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (385.06, -137.47), "Frame.011", (("Boolean", "Boolean Math", "Boolean"), ("Boolean#1", "Boolean Math.006", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (824.16, -183.87), "Frame.011", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (828.74, -315.91), None, (("Boolean", "Group Input.002", "Use Self"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (628.58, -366.02), "Frame.011", (("Boolean", "SP - Are Bounding Box Intersecting", "Intersects"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (30.02, -40.19), "Frame.011", (("Boolean", "Group Input.002", "Use Self"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (200.17, -183.53), "Frame.011", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (32.42, -158.73), "Frame.011", (("Boolean", "Group Input", "Use Self#1"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (58.54, -873.43), None, (("Boolean", "Group Input", "Use Self#1"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (290.28, -881.28), None, (("Boolean", "Boolean Math.010", "Boolean"), ("Boolean#1", "Boolean Math.008", "Boolean"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (58.54, -803.51), None, (("Boolean", "Group Input.002", "Use Self"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (825.04, -506.04), None, (("Boolean", "Group Input", "Use Self#1"), )),
            "Compare": ("FunctionNodeCompare", (58.54, -768.55), None, (("A", "Index", "Index"), ("B", "Switch.001", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (58.54, -838.47), None, (("A", "Index", "Index"), ("B", "Switch.003", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (34.56, -212.89), "Frame.011", (("A", "Object Info", "Scale"), )),
            "Compare.004": ("FunctionNodeCompare", (31.72, -89.82), "Frame.011", (("A", "Object Info.001", "Scale"), )),
            "Frame.011": ("NodeFrame", (1506.18, 307.94), None, ()),
            "Group": ("GeometryNodeGroup", (2120.93, -377.94), None, (("Count", "Reroute.004", "Output"), ("Distance", "Reroute.002", "Output"), ("Distance/Count", "Menu Switch.002", "Output"), ("Grid", "Group.001", "Grid"), ("Grid#1", "Group.002", "Grid"), ("Iterations", "Reroute.003", "Output"), ("Keep Other Side 1", "Reroute.006", "Output"), ("Keep Other Side 2", "Reroute.007", "Output"), ("Tolerence", "Reroute.001", "Output"), ("Trim Contour 1", "Group.001", "Trim Contour"), ("Trim Contour 2", "Group.002", "Trim Contour"), )),
            "Group Input": ("NodeGroupInput", (-601.28, -492.93), None, ()),
            "Group Output": ("NodeGroupOutput", (3564.03, -647.31), None, (("Geometry", "Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1187.82, -203.24), None, (("Geom", "Switch.006", "Output"), ("Meshed", "Boolean Math.003", "Boolean"), ("Target Transform", "Switch.007", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1187.05, -394.33), None, (("Geom", "Switch.005", "Output"), ("Meshed", "Boolean Math.011", "Boolean"), ("Target Transform", "Switch.008", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-116.35, -753.81), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2959.1, -717.19), None, (("Geometry", "Separate Geometry.002", "Inverted"), ("Geometry", "Set Shade Smooth", "Mesh"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (106.94, -1496.46), None, (("Menu", "Group Input.001", "Sampling"), )),
            "Object Info": ("GeometryNodeObjectInfo", (727.73, -232.83), None, (("Object", "Switch.004", "Output"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (710.15, -22.51), None, (("Object", "Switch.002", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (713.81, -582.86), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (708.22, -728.97), None, (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Reroute": ("NodeReroute", (396.34, -1361.92), None, (("Input", "Group Input.001", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (405.5, -1415.2), None, (("Input", "Group Input.001", "Tolerence"), )),
            "Reroute.002": ("NodeReroute", (427.35, -1459.06), None, (("Input", "Group Input.001", "Distance"), )),
            "Reroute.003": ("NodeReroute", (405.2, -1389.09), None, (("Input", "Group Input.001", "Iterations"), )),
            "Reroute.004": ("NodeReroute", (427.64, -1485.17), None, (("Input", "Group Input.001", "Sample Count"), )),
            "Reroute.006": ("NodeReroute", (1623.13, -376.46), None, (("Input", "Group Input.002", "Keep Other Side"), )),
            "Reroute.007": ("NodeReroute", (1740.54, -591.14), None, (("Input", "Group Input", "Keep Other Side#1"), )),
            "SP - Are Bounding Box Intersecting": ("GeometryNodeGroup", (440.95, -337.24), "Frame.011", (("Geometry", "Separate Bundle.001", "Grid"), ("Geometry#1", "Separate Bundle", "Grid"), )),
            "Separate Bundle": ("NodeSeparateBundle", (246.39, -441.23), "Frame.011", (("Bundle", "Group.002", "Grid"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (242.48, -302.38), "Frame.011", (("Bundle", "Group.001", "Grid"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (308.8, -1117.9), None, (("Geometry", "Group Input.001", "Geometry"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (529.77, -568.28), None, (("Geometry", "Separate Components", "Instances"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (532.58, -731.18), None, (("Geometry", "Separate Components", "Instances"), ("Selection", "Compare.001", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (534.74, -893.41), None, (("Geometry", "Separate Components", "Instances"), ("Selection", "Boolean Math.009", "Boolean"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (2725.25, -570.67), None, (("Mesh", "Group", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (3167.34, -630.25), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (-400.96, -342.81), None, (("Switch", "Group Input.002", "Use Self"), ("True", "Group Input.002", "Self Patch"), )),
            "Switch.002": ("GeometryNodeSwitch", (-400.96, -299.72), None, (("False", "Group Input.002", "Object"), ("Switch", "Group Input.002", "Use Self"), )),
            "Switch.003": ("GeometryNodeSwitch", (-400.96, -544.38), None, (("Switch", "Group Input", "Use Self#1"), ("True", "Group Input", "Self Patch#1"), )),
            "Switch.004": ("GeometryNodeSwitch", (-400.96, -500.49), None, (("False", "Group Input", "Object#1"), ("Switch", "Group Input", "Use Self#1"), )),
            "Switch.005": ("GeometryNodeSwitch", (1020.28, -479.11), None, (("False", "Realize Instances.001", "Geometry"), ("Switch", "Boolean Math.011", "Boolean"), ("True", "Object Info", "Geometry"), )),
            "Switch.006": ("GeometryNodeSwitch", (1023.74, -288.15), None, (("False", "Realize Instances", "Geometry"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Object Info.001", "Geometry"), )),
            "Switch.007": ("GeometryNodeSwitch", (1017.43, -232.77), None, (("Switch", "Boolean Math.003", "Boolean"), ("True", "Object Info.001", "Transform"), )),
            "Switch.008": ("GeometryNodeSwitch", (1016.3, -430.94), None, (("Switch", "Boolean Math.011", "Boolean"), ("True", "Object Info", "Transform"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-337.54, -1238.23),
                "parent": None,
                "links": [
                    ("Distance", "Reroute.002", "Input"),
                    ("Geometry", "Reroute", "Input"),
                    ("Geometry", "Separate Components", "Geometry"),
                    ("Iterations", "Reroute.003", "Input"),
                    ("Sample Count", "Reroute.004", "Input"),
                    ("Sampling", "Menu Switch.002", "Menu"),
                    ("Tolerence", "Reroute.001", "Input"),
                ],
            },
            {
                "name": "Group Input.002",
                "location": (-609.91, -284.22),
                "parent": None,
                "links": [
                    ("Keep Other Side", "Reroute.006", "Input"),
                    ("Object", "Switch.002", "False"),
                    ("Self Patch", "Switch.001", "True"),
                    ("Use Self", "Boolean Math.003", "Boolean"),
                    ("Use Self", "Boolean Math.005", "Boolean"),
                    ("Use Self", "Boolean Math.010", "Boolean"),
                    ("Use Self", "Switch.001", "Switch"),
                    ("Use Self", "Switch.002", "Switch"),
                ],
            },
        ]