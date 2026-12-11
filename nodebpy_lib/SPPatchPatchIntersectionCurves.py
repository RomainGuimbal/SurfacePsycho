from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAreBoundingBoxIntersecting import SPAreBoundingBoxIntersecting
from nodebpy_lib.SPInterpolateIntersectionSamples import SPInterpolateIntersectionSamples
from nodebpy_lib.SPSamplePatchPatchIntersectionIntern import SPSamplePatchPatchIntersectionIntern
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom


class SPPatchPatchIntersectionCurves(CustomGeometryGroup):
    _name = "SP - Patch-Patch Intersection Curves"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 240, "node_tool_idname": "geometry.sp_intersect_bezier_patches", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        surface_1 = tree.inputs.object("Surface 1", optional_label=True)
        surface_2 = tree.inputs.object("Surface 2", optional_label=True)
        intersection_degree = tree.inputs.integer("Intersection Degree", 3, min_value=1, max_value=128, structure_type="SINGLE", force_non_field=True)
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence = tree.inputs.integer("Tolerence", -6, structure_type="SINGLE", force_non_field=True)
        realize_instances = tree.inputs.boolean("Realize Instances", False, description="For applying or using curve meshing if only one intersection curve exists", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Sampling"):
            method = tree.inputs.menu("Method", "Count", expanded=True, optional_label=True)
            distance = tree.inputs.float("Distance", 0.02, min_value=0.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
            count = tree.inputs.integer("Count", 16, min_value=1, max_value=100000, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            object_info = g.ObjectInfo(object=surface_2, transform_space="RELATIVE")
            object_info_1 = g.ObjectInfo(object=surface_1, transform_space="RELATIVE")
            sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_info_1.o.transform, "Meshed Patch": object_info_1.o.geometry}).props(width=315.0)
            sp_rebuild_patch_control_geom_1 = SPRebuildPatchControlGeom(**{"Object Transform": object_info.o.transform, "Meshed Patch": object_info.o.geometry}).props(width=315.0)
        with g.Frame("Skip condition"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            compare_1 = g.Compare(a=object_info_1.o.scale, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            sp_are_bounding_box_intersecting = SPAreBoundingBoxIntersecting(_named_links=[("Geometry", sp_rebuild_patch_control_geom), ("Geometry", sp_rebuild_patch_control_geom_1)])
            boolean_math = compare_1.o.result | compare | ~sp_are_bounding_box_intersecting.o.intersects
        reroute = g.Reroute(input=geometry).props(width=19.0)
        sp_sample_patch_patch_intersection_intern = SPSamplePatchPatchIntersectionIntern(Iterations=iterations, Tolerence=tolerence, **{"Patch 1": sp_rebuild_patch_control_geom.o.geom_info, "Patch 2": sp_rebuild_patch_control_geom_1.o.geom_info, "Distance/Count": g.MenuSwitch.boolean(method, {"Distance": False, "Count": True}).o.output}, Distance=distance, Count=count).props(width=300.0)
        sp_interpolate_intersection_samples = SPInterpolateIntersectionSamples(Curves=sp_sample_patch_patch_intersection_intern.o._3d_intersection, Degree=intersection_degree).props(width=260.0)
        sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=sp_interpolate_intersection_samples, Menu="Curve").props(width=298.18)
        separate_components = g.SeparateComponents(reroute).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
        switch = boolean_math.switch.geometry(g.JoinGeometry((sp_set_patch_instance_type, separate_components.o.instances)), reroute)
        (
            realize_instances.switch.geometry(switch, g.RealizeInstances(sp_interpolate_intersection_samples))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (204.29, -35.82), "Frame.011", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (444.57, -129.59), "Frame.011", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (223.42, -231.47), "Frame.011", (("Boolean", "Group.003", "Intersects"), )),
            "Compare.003": ("FunctionNodeCompare", (30.24, -135.53), "Frame.011", (("A", "Object Info", "Scale"), )),
            "Compare.004": ("FunctionNodeCompare", (31.77, -85.7), "Frame.011", (("A", "Object Info.001", "Scale"), )),
            "Frame": ("NodeFrame", (532.59, -366.88), None, ()),
            "Frame.011": ("NodeFrame", (1710.0, -246.67), None, ()),
            "Group": ("GeometryNodeGroup", (2002.76, -1114.03), None, (("Curves", "Group.001", "3D Intersection"), ("Degree", "Group Input", "Intersection Degree"), )),
            "Group Input": ("NodeGroupInput", (11.2, -1202.07), None, ()),
            "Group Output": ("NodeGroupOutput", (3581.72, -1163.7), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1586.39, -902.51), None, (("Count", "Group Input", "Count"), ("Distance", "Group Input", "Distance"), ("Distance/Count", "Menu Switch.002", "Output"), ("Iterations", "Group Input", "Iterations"), ("Patch 1", "SP - Rebuild Patch Control Geom", "Geom Info"), ("Patch 2", "SP - Rebuild Patch Control Geom.001", "Geom Info"), ("Tolerence", "Group Input", "Tolerence"), )),
            "Group.003": ("GeometryNodeGroup", (46.38, -224.34), "Frame.011", (("Geometry", "SP - Rebuild Patch Control Geom", "Control Grid"), ("Geometry#1", "SP - Rebuild Patch Control Geom.001", "Control Grid"), )),
            "Group.009": ("GeometryNodeGroup", (2300.5, -1109.77), None, (("Geometry", "Group", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (2862.13, -1219.13), None, (("Geometry", "Group.009", "Geometry"), ("Geometry", "Separate Components", "Instances"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (1115.14, -1353.99), None, (("Menu", "Group Input", "Method"), )),
            "Object Info": ("GeometryNodeObjectInfo", (32.03, -320.88), "Frame", (("Object", "Group Input", "Surface 2"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (30.04, -95.95), "Frame", (("Object", "Group Input", "Surface 1"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (3145.17, -1461.02), None, (("Geometry", "Group", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (2566.45, -1402.66), None, (("Input", "Group Input", "Geometry"), )),
            "SP - Rebuild Patch Control Geom": ("GeometryNodeGroup", (258.32, -30.21), "Frame", (("Meshed Patch", "Object Info.001", "Geometry"), ("Object Transform", "Object Info.001", "Transform"), )),
            "SP - Rebuild Patch Control Geom.001": ("GeometryNodeGroup", (261.63, -394.84), "Frame", (("Meshed Patch", "Object Info", "Geometry"), ("Object Transform", "Object Info", "Transform"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (2684.97, -1257.97), None, (("Geometry", "Reroute.001", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (3105.93, -1174.83), None, (("False", "Join Geometry.001", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Reroute.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (3365.41, -1336.82), None, (("False", "Switch", "Output"), ("Switch", "Group Input", "Realize Instances"), ("True", "Realize Instances", "Geometry"), )),
        }