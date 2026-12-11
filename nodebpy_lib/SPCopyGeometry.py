import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCopyContourIntern import SPCopyContourIntern
from nodebpy_lib.SPCopyMeshFace import SPCopyMeshFace
from nodebpy_lib.SPCopySegment import SPCopySegment
from nodebpy_lib.SPCropSegment import SPCropSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSelfType import SPSelfType
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPCopyGeometry(CustomGeometryGroup):
    _name = "SP - Copy Geometry"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_copy_geometry", "show_modifier_manage_panel": False, "is_modifier": True, "is_tool": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target", optional_label=True)
        target_shape = tree.inputs.menu("Target Shape", "Segment", expanded=True, optional_label=True)
        auto = tree.inputs.boolean("Auto", True, description="Selects nearest segment")
        target_segment = tree.inputs.integer("Target Segment", 0)
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        coplanar_neighbors = tree.inputs.boolean("Coplanar Neighbors", False, structure_type="SINGLE", force_non_field=True)
        max_deviation = tree.inputs.float("Max Deviation", 0.08726646, min_value=0.0, max_value=math.pi, subtype="ANGLE")
        keep_existing = tree.inputs.boolean("Keep Existing", False, structure_type="SINGLE", force_non_field=True)
        merge = tree.inputs.boolean("Merge", False, structure_type="SINGLE", force_non_field=True)
        ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(target).props(hide_inputs=["As Instance"], hide_outputs=["Transform", "Location", "Rotation"])
        object_info_1 = g.ObjectInfo(object=target, transform_space="RELATIVE").props(width=140.51, hide_inputs=["As Instance"], hide_outputs=["Location", "Rotation", "Scale"])
        with g.Frame():
            reroute = g.Reroute(input=object_info.o.geometry).props(width=19.0)
            sp_object_type = SPObjectType(**{"Object Geometry": reroute}).props(width=234.75)
            compare = g.Compare.integer.equal(sp_object_type, SPObjectTypeID(**{"Object Type": "Curve"}).props(width=234.75)).props(hide=True)
            compare_1 = g.Compare.integer.equal(sp_object_type, SPObjectTypeID().props(width=234.75)).props(hide=True)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": reroute_1, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=230.0)
            set_shade_smooth = (SPRebuildPatchControlGeom(**{"Object Transform": object_info_1.o.transform, "Meshed Patch": reroute_1}).props(width=230.62) >> g.SetShadeSmooth.face()).props(hide=True)
            switch = (compare.o.result | compare_1).props(hide=True).switch.geometry(set_shade_smooth)
        with g.Frame("Not ?"):
            _reroute_2 = g.Reroute().props(label="0 : Bezier Patch", width=19.0)
            _reroute_3 = g.Reroute().props(label="1 : Nurbs Patch", width=19.0)
            _reroute_4 = g.Reroute().props(label="2 : FlatPatch or Curve", width=19.0)
            _reroute_5 = g.Reroute().props(label="3 : Not SP", width=19.0)
        reroute_6 = g.Reroute(input=SPSelfType(**{"Object Geometry": geometry}).props(width=234.75).o.type).props(width=19.0)
        with g.Frame():
            get_geometry_bundle = (
                SPCopySegment(**{"Target Transform": object_info_1.o.transform, "Meshed Geom": object_info_1.o.geometry}, Auto=auto, **{"Target Segment": target_segment, "Ignore Trim Contour": ignore_trim_contour}).props(width=227.7)
                >> g.GetGeometryBundle()
            )
            sp_crop_segment = SPCropSegment(Input=get_geometry_bundle, **{"End 1": g.Reroute(input=g.Reroute(input=end_1).props(width=19.0).o.output).props(width=19.0), "End 2": g.Reroute(input=g.Reroute(input=end_2).props(width=19.0).o.output).props(width=19.0), "Segment Info": get_geometry_bundle.o.bundle})
        with g.Frame():
            _reroute_7 = g.Reroute().props(label="1 : Grid + trim", width=19.0)
            _reroute_8 = g.Reroute().props(label="2 : FlatPatch or Curve", width=19.0)
            _reroute_9 = g.Reroute().props(label="3 : FlatPatch", width=19.0)
            _reroute_10 = g.Reroute().props(label="0 : None", width=19.0)
        _reroute_11 = g.Reroute().props(label="TODO Wire (for SolidWorks like sketches)", width=19.0)
        reroute_12 = g.Reroute(input=geometry).props(width=19.0)
        reroute_13 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        with g.Frame("Segment"):
            reroute_14 = g.Reroute(input=merge).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_12.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=sp_crop_segment.o.output).props(width=19.0)
            with g.Frame("Self is curve or flat"):
                merge_by_distance = (
                    (g.JoinGeometry((reroute_15, reroute_16)) >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1).props(hide=True), name="Endpoints", value=True)).props(width=140.0)
                    >> g.MergeByDistance(selection=reroute_14, distance=0.00001)
                )
            reroute_17 = g.Reroute(input=reroute_16.o.output).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.boolean(reroute_16, name="Trim Contour", value=True).props(width=140.0)
            switch_1 = g.Reroute(input=keep_existing).props(width=19.0).o.output.switch.geometry(reroute_17, merge_by_distance)
            index_switch = g.IndexSwitch.geometry(reroute_13, (reroute_17, g.JoinGeometry((reroute_15, store_named_attribute)), switch_1, switch_1))
        with g.Frame("Trim Contour"):
            realize_instances = (
                SPCopyContourIntern(**{"Self Type": reroute_6}, Self=reroute_12, **{"Target Wires": sp_rebuild_contour_control_geom}).props(width=220.0)
                >> g.RealizeInstances()
            )
        compare_2 = g.Compare(a=g.Reroute(input=object_info.o.scale).props(width=19.0), b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
        sp_copy_mesh_face = SPCopyMeshFace(Geometry=g.Reroute(input=geometry).props(width=19.0), Object=g.Reroute(input=target).props(width=19.0), **{"Coplanar Neighbors": g.Reroute(input=coplanar_neighbors).props(width=19.0), "Max Deviation": g.Reroute(input=max_deviation).props(width=19.0)}).props(width=223.36)
        _separate_bundle = g.SeparateBundle(get_geometry_bundle.o.bundle)
        menu_switch = g.MenuSwitch.geometry(target_shape, {"All": switch, "Segment": index_switch, "Contour": g.Reroute(input=realize_instances.o.geometry).props(width=19.0), "Poly": g.Reroute(input=sp_copy_mesh_face.o.geometry).props(width=19.0)})
        compare_2.o.result.switch.geometry(menu_switch, reroute_12) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (664.53, -78.37), "Frame.007", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Compare.001": ("FunctionNodeCompare", (2769.09, 128.83), None, (("A", "Reroute.031", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (508.01, -71.05), "Frame.007", (("A", "Group.004", "Type"), ("B", "Group.006", "ID"), )),
            "Compare.003": ("FunctionNodeCompare", (195.71, -148.1), "Frame", (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.004": ("FunctionNodeCompare", (509.54, -109.26), "Frame.007", (("A", "Group.004", "Type"), ("B", "Group.005", "ID"), )),
            "Frame": ("NodeFrame", (30.18, -349.94), "Frame.003", ()),
            "Frame.001": ("NodeFrame", (1103.29, -755.96), None, ()),
            "Frame.003": ("NodeFrame", (1137.18, -96.85), None, ()),
            "Frame.005": ("NodeFrame", (-87.66, 452.09), None, ()),
            "Frame.006": ("NodeFrame", (-249.27, -768.71), None, ()),
            "Frame.007": ("NodeFrame", (-352.47, -13.24), None, ()),
            "Frame.008": ("NodeFrame", (-77.78, 249.01), None, ()),
            "Get Geometry Bundle": ("GeometryNodeGetGeometryBundle", (381.22, -49.59), "Frame.006", (("Geometry", "SP - Copy Curve or FlatPatch.002", "Segment CP"), )),
            "Group": ("GeometryNodeGroup", (30.33, -35.83), "Frame.001", (("Self", "Reroute.019", "Output"), ("Self Type", "Reroute.005", "Output"), ("Target Wires", "Group.010", "Prepared Wires"), )),
            "Group Input": ("NodeGroupInput", (-1510.61, 53.35), None, ()),
            "Group Output": ("NodeGroupOutput", (3233.38, 72.01), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-371.78, 294.27), None, (("Object Geometry", "Group Input", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (147.68, -30.19), "Frame.007", (("Object Geometry", "Reroute.029", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (147.68, -239.92), "Frame.007", ()),
            "Group.006": ("GeometryNodeGroup", (147.68, -135.06), "Frame.007", ()),
            "Group.007": ("GeometryNodeGroup", (442.38, -206.3), "Frame.007", (("Meshed Patch", "Reroute", "Output"), ("Object Transform", "Object Info.001", "Transform"), )),
            "Group.010": ("GeometryNodeGroup", (444.39, -536.51), "Frame.007", (("Target meshed Curve", "Reroute", "Output"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (1017.46, -134.8), "Frame.003", (("0", "Reroute.012", "Output"), ("1", "Join Geometry.001", "Geometry"), ("2", "Switch", "Output"), ("3", "Switch", "Output"), ("Index", "Reroute.028", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (680.11, -71.77), "Frame.003", (("Geometry", "Reroute.013", "Output"), ("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (213.13, -79.72), "Frame", (("Geometry", "Reroute.010", "Output"), ("Geometry", "Reroute.013", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (2765.14, 76.21), None, (("All", "Switch.002", "Output"), ("Contour", "Reroute.020", "Output"), ("Menu", "Group Input", "Target Shape"), ("Poly", "Reroute.015", "Output"), ("Segment", "Index Switch.001", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (560.75, -41.49), "Frame", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Selection", "Reroute.011", "Output"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-838.42, -85.43), None, (("Object", "Group Input", "Target"), )),
            "Object Info.001": ("GeometryNodeObjectInfo", (-833.51, -227.3), None, (("Object", "Group Input", "Target"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (278.19, -44.26), "Frame.001", (("Geometry", "Group", "Output"), )),
            "Reroute": ("NodeReroute", (382.74, -472.87), "Frame.007", (("Input", "Reroute.029", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.06), "Frame.008", ()),
            "Reroute.002": ("NodeReroute", (36.53, -72.22), "Frame.008", ()),
            "Reroute.003": ("NodeReroute", (36.53, -104.69), "Frame.008", ()),
            "Reroute.004": ("NodeReroute", (36.53, -136.58), "Frame.008", ()),
            "Reroute.005": ("NodeReroute", (728.45, 239.08), None, (("Input", "Group.003", "Type"), )),
            "Reroute.006": ("NodeReroute", (35.21, -284.56), "Frame.006", (("Input", "Group Input", "End 1"), )),
            "Reroute.007": ("NodeReroute", (39.62, -308.34), "Frame.006", (("Input", "Group Input", "End 2"), )),
            "Reroute.008": ("NodeReroute", (36.52, -71.59), "Frame.005", ()),
            "Reroute.009": ("NodeReroute", (3081.93, -357.74), None, ()),
            "Reroute.010": ("NodeReroute", (83.29, -253.14), "Frame.003", (("Input", "SP - Trim Range Segment", "Output"), )),
            "Reroute.011": ("NodeReroute", (100.01, -129.98), "Frame.003", (("Input", "Group Input", "Merge"), )),
            "Reroute.012": ("NodeReroute", (744.94, -240.79), "Frame.003", (("Input", "Reroute.010", "Output"), )),
            "Reroute.013": ("NodeReroute", (100.01, -152.07), "Frame.003", (("Input", "Reroute.019", "Output"), )),
            "Reroute.014": ("NodeReroute", (100.01, -107.88), "Frame.003", (("Input", "Group Input", "Keep Existing"), )),
            "Reroute.015": ("NodeReroute", (2416.8, -880.1), None, (("Input", "SP - Copy Curve or FlatPatch.001", "Geometry"), )),
            "Reroute.016": ("NodeReroute", (37.84, -103.39), "Frame.005", ()),
            "Reroute.017": ("NodeReroute", (35.64, -136.52), "Frame.005", ()),
            "Reroute.018": ("NodeReroute", (35.21, -35.21), "Frame.005", ()),
            "Reroute.019": ("NodeReroute", (748.55, 33.19), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.020": ("NodeReroute", (2344.9, -793.69), None, (("Input", "Realize Instances", "Geometry"), )),
            "Reroute.022": ("NodeReroute", (289.88, -305.79), "Frame.006", (("Input", "Reroute.007", "Output"), )),
            "Reroute.023": ("NodeReroute", (287.44, -283.53), "Frame.006", (("Input", "Reroute.006", "Output"), )),
            "Reroute.024": ("NodeReroute", (-450.1, -1335.03), None, (("Input", "Group Input", "Max Deviation"), )),
            "Reroute.025": ("NodeReroute", (-432.31, -1283.09), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.026": ("NodeReroute", (-436.79, -1296.67), None, (("Input", "Group Input", "Target"), )),
            "Reroute.027": ("NodeReroute", (-445.22, -1321.86), None, (("Input", "Group Input", "Coplanar Neighbors"), )),
            "Reroute.028": ("NodeReroute", (1843.86, 220.91), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.029": ("NodeReroute", (35.21, -113.07), "Frame.007", (("Input", "Object Info", "Geometry"), )),
            "Reroute.031": ("NodeReroute", (280.56, 152.29), None, (("Input", "Object Info", "Scale"), )),
            "SP - Copy Curve or FlatPatch.001": ("GeometryNodeGroup", (1181.87, -1194.64), None, (("Coplanar Neighbors", "Reroute.027", "Output"), ("Geometry", "Reroute.025", "Output"), ("Max Deviation", "Reroute.024", "Output"), ("Object", "Reroute.026", "Output"), )),
            "SP - Copy Curve or FlatPatch.002": ("GeometryNodeGroup", (34.88, -33.97), "Frame.006", (("Auto", "Group Input", "Auto"), ("Ignore Trim Contour", "Group Input", "Ignore Trim Contour"), ("Meshed Geom", "Object Info.001", "Geometry"), ("Target Segment", "Group Input", "Target Segment"), ("Target Transform", "Object Info.001", "Transform"), )),
            "SP - Trim Range Segment": ("GeometryNodeGroup", (690.67, -30.18), "Frame.006", (("End 1", "Reroute.023", "Output"), ("End 2", "Reroute.022", "Output"), ("Input", "Get Geometry Bundle", "Geometry"), ("Segment Info", "Get Geometry Bundle", "Bundle"), )),
            "Separate Bundle": ("NodeSeparateBundle", (357.11, -1139.92), None, (("Bundle", "Get Geometry Bundle", "Bundle"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (686.36, -138.03), "Frame.007", (("Mesh", "Group.007", "Control Grid"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (474.77, -36.07), "Frame.003", (("Geometry", "Reroute.010", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (385.71, -36.3), "Frame", (("Geometry", "Join Geometry.002", "Geometry"), ("Selection", "Compare.003", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (797.45, -253.18), "Frame.003", (("False", "Reroute.012", "Output"), ("Switch", "Reroute.014", "Output"), ("True", "Merge by Distance", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (3001.15, 145.1), None, (("False", "Menu Switch", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Reroute.019", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (856.08, -39.02), "Frame.007", (("False", "Set Shade Smooth", "Mesh"), ("Switch", "Boolean Math", "Boolean"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.43, -131.41), "Frame", ()),
        }