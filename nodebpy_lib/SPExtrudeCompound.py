from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPExtrudeCompound(CustomGeometryGroup):
    _name = "SP - Extrude Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_extrude_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        exrude_self = tree.inputs.boolean("Exrude Self", False, structure_type="SINGLE", force_non_field=True)
        target_patch = tree.inputs.object("Target Patch")
        offset = tree.inputs.float("Offset", 0.1, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        direction = tree.inputs.vector("Direction", (0.0, 0.0, 1.0), structure_type="SINGLE", force_non_field=True)
        use_vertices_as_offset = tree.inputs.boolean("Use Vertices as Offset", False, structure_type="SINGLE", force_non_field=True)
        flip_normal = tree.inputs.boolean("Flip Normal", False, structure_type="SINGLE", force_non_field=True)
        fill_caps = tree.inputs.boolean("Fill Caps", True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            reroute = g.Reroute(input=exrude_self).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            boolean_math = (reroute_1.o.output | (~use_vertices_as_offset).props(hide=True)).props(hide=True)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        with g.Frame():
            with g.Frame("Target"):
                edge_vertices = g.EdgeVertices()
                object_info = g.ObjectInfo(target_patch)
                sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry}).props(width=295.0)
                sample_index = g.SampleIndex.point.boolean(object_info.o.geometry, g.NamedAttribute.boolean("IsFlipped").o.attribute).props(hide=True)
                sample_index_1 = g.SampleIndex.edge.vector(geometry, edge_vertices.o.position_1 - edge_vertices.o.position_2)
            with g.Frame("Self target"):
                reroute_3 = g.Reroute(input=geometry).props(width=19.0)
                compare = g.DomainSize(geometry=reroute_3, component="INSTANCES").props(hide=True).o.instance_count > 0
                get_geometry_component = g.GetGeometryComponent(geometry=reroute_3, type="Instances")
                realize_instances = g.RealizeInstances(geometry=get_geometry_component.o.component, realize_to_point_domain=True)
                reroute_4 = g.Reroute(input=g.Reroute(input=flip_normal).props(width=19.0).o.output).props(width=19.0)
                split_to_instances = g.SplitToInstances.point(get_geometry_component.o.geometry, group_id=g.MeshIsland().o.island_index).props(hide=True)
                switch = compare.switch.geometry(split_to_instances, get_geometry_component.o.component)
                switch_1 = compare.switch.geometry(get_geometry_component.o.geometry, realize_instances)
                vector_math = direction * 1.0 * offset
        reroute_5 = g.Reroute(input=compare).props(width=19.0)
        with g.Frame():
            reroute_6 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            reroute_7 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            switch_2 = reroute_6.o.output.switch.geometry(sp_rebuild_contour_control_geom, switch)
            switch_3 = reroute_6.o.output.switch.boolean((sample_index.o.value ^ reroute_7).props(hide=True), reroute_7)
            switch_4 = reroute.o.output.switch.geometry(object_info.o.geometry, switch_1)
            switch_5 = boolean_math.switch.vector(sample_index_1, vector_math)
        _sp_prepare_wire = SPPrepareWire(**{"Auto Close": True}).props(width=180.0)
        _sp_segment_iterator = SPSegmentIterator().props(width=160.0)
        with g.Frame("To merge wires (and pass through)"):
            material_pass_through = MaterialPassThrough(**{"Geom To paint": g.RealizeInstances(switch_2), "Painted Geom": switch_4}).props(width=236.83)
            geometry_to_instance = g.GeometryToInstance(material_pass_through)
        reroute_8 = g.Reroute(input=switch_3).props(width=19.0)
        reroute_9 = g.Reroute(input=switch_5).props(width=19.0)
        with g.Frame("Sides"):
            for_each = g.ForEachGeometryElementZone.instance(geometry=switch_2)
            geometry_2 = for_each.generated_items.geometry(name="Geometry")
            sp_prepare_wire_1 = SPPrepareWire(Wire=g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True), **{"Auto Close": True}).props(width=180.0)
            for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire_1.o.segment_count).props(hide=True))
            geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
            boolean_math_1 = g.Compare.integer.not_equal(for_each.index, 0).o.result ^ reroute_8
            with g.Frame("Just for text"):
                boolean_math_2 = (boolean_math_1 & (~reroute_5.o.output).props(hide=True)).props(hide=True)
            set_geometry_name = (
                ((SPIsolateSegment(Wire=sp_prepare_wire_1, **{"Segment index": sp_prepare_wire_1.o.segment_index, "Segment Count": sp_prepare_wire_1.o.segment_count, "Closed Wire": sp_prepare_wire_1.o.is_closed}, Segment=for_each_1.index).props(width=231.87) >> g.ExtrudeMesh.vertices(selection=g.Compare.integer.equal(g.Index(), 0), offset=reroute_9) >> g.MeshToCurve()).props(hide=True) >> g.ReverseCurve() >> g.CurveToMesh()).props(hide=True)
                >> g.SetGeometryName(name="Extrude Side")
            )
            material_pass_through_1 = MaterialPassThrough(**{"Geom To paint": set_geometry_name, "Painted Geom": switch_4}).props(width=236.83)
            g.GeometryToInstance(material_pass_through_1) >> geometry_3.input
            store_named_attribute = (SPSetPatchInstanceType(Geometry=geometry_3.output, Menu="Extrusion").props(width=185.0) >> g.StoreNamedAttribute.instance.boolean(name="Flip_Normal", value=boolean_math_2)).props(width=140.0)
            store_named_attribute >> geometry_2.input
        with g.Frame("Caps"):
            reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            sp_set_patch_instance_type = SPSetPatchInstanceType(Geometry=geometry_to_instance).props(width=185.0)
            store_named_attribute_1 = g.StoreNamedAttribute.instance.boolean(sp_set_patch_instance_type, name="Flip_Normal", value=(~reroute_10.o.output).props(hide=True)).props(width=140.0)
            translate_instances = g.TranslateInstances(instances=sp_set_patch_instance_type, translation=reroute_9, local_space=False)
            store_named_attribute_2 = g.StoreNamedAttribute.instance.boolean(translate_instances, name="Flip_Normal", value=reroute_10).props(width=140.0)
            switch_6 = fill_caps.switch.geometry(true=g.JoinGeometry((store_named_attribute_1, store_named_attribute_2)))
        join_geometry = g.JoinGeometry((geometry_2.output, switch_6))
        _warning = g.Warning.warning(message="Some segment types are not supported fully").props(width=268.15)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (232.07, -53.77), "Frame.007", (("Boolean", "Reroute.002", "Output"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (30.35, -84.02), "Frame.007", (("Boolean", "Group Input", "Use Vertices as Offset"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (2506.75, -473.45), "Frame.005", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Reroute.006", "Output"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (30.28, -40.14), "Frame.001", (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (441.76, -285.78), "Frame.006", (("Boolean", "Reroute.004", "Output"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (32.33, -90.65), "Frame.001", (("Boolean", "Reroute.007", "Output"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (30.32, -166.74), "Frame.003", (("Boolean", "Sample Index.001", "Value"), ("Boolean#1", "Reroute.012", "Output"), )),
            "Compare": ("FunctionNodeCompare", (456.17, -262.43), "Frame", (("A", "Domain Size", "Instance Count"), )),
            "Compare.003": ("FunctionNodeCompare", (1277.52, -332.81), "Frame.005", (("A", "Index.002", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (2319.9, -442.03), "Frame.005", (("A", "For Each Geometry Element Input.003", "Index"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (1984.13, -252.55), "Frame.005", (("Curve", "Reverse Curve.001", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (282.78, -348.86), "Frame", (("Geometry", "Reroute.003", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (291.29, -433.74), "Frame.002", ()),
            "Extrude Mesh.001": ("GeometryNodeExtrudeMesh", (1500.45, -172.97), "Frame.005", (("Mesh", "Group.002", "Segment"), ("Offset", "Reroute.005", "Output"), ("Selection", "Compare.003", "Result"), )),
            "For Each Geometry Element Input.003": ("GeometryNodeForeachGeometryElementInput", (30.36, -247.0), "Frame.005", (("Geometry", "Switch", "Output"), )),
            "For Each Geometry Element Input.004": ("GeometryNodeForeachGeometryElementInput", (887.55, -102.23), "Frame.005", (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output.003": ("GeometryNodeForeachGeometryElementOutput", (3169.72, -269.86), "Frame.005", (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "For Each Geometry Element Output.004": ("GeometryNodeForeachGeometryElementOutput", (2558.57, -198.74), "Frame.005", (("Geometry", "Geometry to Instance.001", "Instances"), )),
            "Frame": ("NodeFrame", (30.18, -712.92), "Frame.008", ()),
            "Frame.001": ("NodeFrame", (2722.24, -488.21), "Frame.005", ()),
            "Frame.002": ("NodeFrame", (101.36, -30.18), "Frame.008", ()),
            "Frame.003": ("NodeFrame", (2233.06, 2.65), None, ()),
            "Frame.004": ("NodeFrame", (4725.53, -356.91), None, ()),
            "Frame.005": ("NodeFrame", (3055.24, 902.04), None, ()),
            "Frame.006": ("NodeFrame", (5411.12, -194.79), None, ()),
            "Frame.007": ("NodeFrame", (1663.94, -6.33), None, ()),
            "Frame.008": ("NodeFrame", (493.7, -465.32), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (464.73, -76.8), "Frame.004", (("Geometry", "Group.029", "Output"), )),
            "Geometry to Instance.001": ("GeometryNodeGeometryToInstance", (2349.52, -229.61), "Frame.005", (("Geometry", "Group.028", "Output"), )),
            "Get Geometry Component": ("GeometryNodeGetGeometryComponent", (273.07, -120.36), "Frame", (("Geometry", "Reroute.003", "Output"), )),
            "Group": ("GeometryNodeGroup", (409.99, -134.81), "Frame.002", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-428.46, -122.29), None, ()),
            "Group Output": ("NodeGroupOutput", (7540.36, -54.99), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (1183.41, -56.1), "Frame.005", (("Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment", "For Each Geometry Element Input.004", "Index"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "Group.028": ("GeometryNodeGroup", (2050.5, -427.41), "Frame.005", (("Geom To paint", "Set Geometry Name.002", "Geometry"), ("Painted Geom", "Switch.002", "Output"), )),
            "Group.029": ("GeometryNodeGroup", (195.28, -63.01), "Frame.004", (("Geom To paint", "Realize Instances", "Geometry"), ("Painted Geom", "Switch.002", "Output"), )),
            "Index.002": ("GeometryNodeInputIndex", (1104.95, -397.99), "Frame.005", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (7065.58, -68.81), None, (("Geometry", "For Each Geometry Element Output.003", "Geometry#1"), ("Geometry", "Switch.003", "Output"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (953.0, -286.83), "Frame.006", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Geometry", "Store Named Attribute.004", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (264.51, -396.63), "Frame", ()),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (1672.66, -250.76), "Frame.005", (("Mesh", "Extrude Mesh.001", "Mesh"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (242.62, -35.79), "Frame.002", ()),
            "Object Info": ("GeometryNodeObjectInfo", (30.31, -104.51), "Frame.002", (("Object", "Group Input", "Target Patch"), )),
            "Points": ("GeometryNodePoints", (722.97, -111.7), "Frame.005", (("Count", "SP - Prepare Wire", "Segment Count"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (30.01, -56.25), "Frame.004", (("Geometry", "Switch", "Output"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (281.26, -238.86), "Frame.005", (("Geometry", "For Each Geometry Element Input.003", "Element"), )),
            "Realize Instances.003": ("GeometryNodeRealizeInstances", (505.15, -136.81), "Frame", (("Geometry", "Get Geometry Component", "Component"), )),
            "Reroute": ("NodeReroute", (375.99, -35.21), "Frame.007", (("Input", "Reroute.002", "Output"), )),
            "Reroute.001": ("NodeReroute", (188.9, -131.91), "Frame.003", (("Input", "Reroute", "Output"), )),
            "Reroute.002": ("NodeReroute", (191.09, -46.02), "Frame.007", (("Input", "Reroute.009", "Output"), )),
            "Reroute.003": ("NodeReroute", (106.41, -122.87), "Frame", (("Input", "Group Input", "Geometry"), )),
            "Reroute.004": ("NodeReroute", (422.94, -325.76), "Frame.006", (("Input", "Reroute.006", "Output"), )),
            "Reroute.005": ("NodeReroute", (3053.08, -469.55), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.006": ("NodeReroute", (5234.06, 111.71), None, (("Input", "Switch.005", "Output"), )),
            "Reroute.007": ("NodeReroute", (4253.45, -544.66), None, (("Input", "Compare", "Result"), )),
            "Reroute.008": ("NodeReroute", (837.15, -41.06), "Frame", (("Input", "Reroute.011", "Output"), )),
            "Reroute.009": ("NodeReroute", (79.45, -139.99), "Frame.007", (("Input", "Group Input", "Exrude Self"), )),
            "Reroute.011": ("NodeReroute", (35.21, -73.86), "Frame", (("Input", "Group Input", "Flip Normal"), )),
            "Reroute.012": ("NodeReroute", (36.5, -298.37), "Frame.003", (("Input", "Reroute.008", "Output"), )),
            "Reverse Curve.001": ("GeometryNodeReverseCurve", (1830.62, -233.22), "Frame.005", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (485.97, -227.72), "Frame.005", (("Wire", "Realize Instances.002", "Geometry"), )),
            "SP - Prepare Wire.001": ("GeometryNodeGroup", (2649.37, 563.32), None, ()),
            "SP - Segment Iterator": ("GeometryNodeGroup", (2444.81, 564.57), None, ()),
            "SP - Set Patch Intance Type.001": ("GeometryNodeGroup", (30.1, -199.65), "Frame.006", (("Geometry", "Geometry to Instance", "Instances"), )),
            "SP - Set Patch Intance Type.002": ("GeometryNodeGroup", (2733.34, -248.79), "Frame.005", (("Geometry", "For Each Geometry Element Output.004", "Geometry#1"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (672.19, -344.4), "Frame.002", (("Geometry", "Group Input", "Geometry"), ("Value", "Vector Math", "Vector"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (414.8, -52.04), "Frame.002", (("Geometry", "Object Info", "Geometry"), ("Value", "Named Attribute", "Attribute"), )),
            "Set Geometry Name.002": ("GeometryNodeSetGeometryName", (2169.73, -242.77), "Frame.005", (("Geometry", "Curve to Mesh.001", "Mesh"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (446.0, -430.09), "Frame", (("Geometry", "Get Geometry Component", "Geometry"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2982.88, -257.39), "Frame.005", (("Geometry", "SP - Set Patch Intance Type.002", "Geometry"), ("Value", "Boolean Math.003", "Boolean"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (607.7, -145.49), "Frame.006", (("Geometry", "SP - Set Patch Intance Type.001", "Geometry"), ("Value", "Boolean Math.004", "Boolean"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (610.37, -342.09), "Frame.006", (("Geometry", "Translate Instances", "Instances"), ("Value", "Reroute.004", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (239.79, -332.1), "Frame.003", (("False", "Group", "Prepared Wires"), ("Switch", "Reroute.001", "Output"), ("True", "Switch.004", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (235.45, -489.77), "Frame.003", (("False", "Sample Index", "Value"), ("Switch", "Boolean Math", "Boolean"), ("True", "Vector Math.002", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (234.79, -182.07), "Frame.003", (("False", "Object Info", "Geometry"), ("Switch", "Reroute.009", "Output"), ("True", "Switch.006", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (1214.35, -35.97), "Frame.006", (("Switch", "Group Input", "Fill Caps"), ("True", "Join Geometry.001", "Geometry"), )),
            "Switch.004": ("GeometryNodeSwitch", (641.54, -342.2), "Frame", (("False", "Split to Instances", "Instances"), ("Switch", "Compare", "Result"), ("True", "Get Geometry Component", "Component"), )),
            "Switch.005": ("GeometryNodeSwitch", (234.06, -30.41), "Frame.003", (("False", "Boolean Math.006", "Boolean"), ("Switch", "Reroute.001", "Output"), ("True", "Reroute.012", "Output"), )),
            "Switch.006": ("GeometryNodeSwitch", (706.47, -51.0), "Frame", (("False", "Get Geometry Component", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Realize Instances.003", "Geometry"), )),
            "Translate Instances": ("GeometryNodeTranslateInstances", (273.0, -371.55), "Frame.006", (("Instances", "SP - Set Patch Intance Type.001", "Geometry"), ("Translation", "Reroute.005", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (458.8, -429.97), "Frame.002", (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (410.52, -641.2), "Frame", (("Vector", "Group Input", "Direction"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (615.46, -632.77), "Frame", (("Scale", "Group Input", "Offset"), ("Vector", "Vector Math.001", "Vector"), )),
            "Warning": ("GeometryNodeWarning", (7033.75, 119.02), None, ()),
        }