from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierSegmentClipping import SPBezierSegmentClipping
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class PROTOGeometryNodes4(CustomGeometryGroup):
    _name = "PROTO Geometry Nodes 4"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.proto_geometry_nodes_004", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame():
            index = g.Index()
            points = g.Points().props(hide=True)
            for_each = g.ForEachGeometryElementZone(geometry=points)
            min = for_each.main_items.vector(name="Min")
            max = for_each.main_items.vector(name="Max")
            realize_instances = (
                SPRebuildContourControlGeom(**{"Target meshed Curve": g.ObjectInfo(object=object, transform_space="RELATIVE").o.geometry}).props(width=295.0)
                >> g.RealizeInstances()
            )
            sp_prepare_wire = SPPrepareWire(Wire=realize_instances).props(width=228.05)
            bounding_box = (
                SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}, Segment=for_each.index).props(width=228.05)
                >> g.BoundingBox()
            )
            bounding_box.o.min >> min.input
            bounding_box.o.max >> max.input
            sample_index = g.SampleIndex.point.vector(for_each.output, min.output, index)
            sample_index_1 = g.SampleIndex.point.vector(for_each.output, max.output, index)
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_prepare_wire.o.is_closed}).props(width=228.05)
        with g.Frame():
            mesh_island = g.MeshIsland()
            reroute = g.Reroute(input=g.Reroute(input=points.o.points).props(width=19.0).o.output).props(width=19.0)
            reroute_1 = g.Reroute(input=geometry).props(width=19.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            points_1 = g.Points(g.SampleIndex.point.integer(reroute_1, mesh_island.o.island_count).props(hide=True)).props(hide=True)
            for_each_1 = g.ForEachGeometryElementZone(geometry=points_1)
            prepared_wires = for_each_1.generated_items.geometry(name="Prepared Wires")
            value = for_each_1.generated_items.boolean(name="Value")
            output = for_each_1.generated_items.geometry(name="Output")
            with g.Frame("Isolate wire"):
                separate_geometry = (
                    reroute_2
                    >> g.SeparateGeometry.point(selection=g.Compare.integer.equal(for_each_1.index, mesh_island.o.island_index).props(hide=True))
                )
            sp_prepare_wire_1 = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=216.47)
            for_each_2 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire_1.o.segment_count).props(hide=True))
            geometry_2 = for_each_2.generated_items.geometry(name="Geometry")
            value_1 = for_each_2.generated_items.boolean(name="Value")
            output_1 = for_each_2.generated_items.geometry(name="Output")
            sp_isolate_segment_1 = SPIsolateSegment(Wire=sp_prepare_wire_1, **{"Segment index": sp_prepare_wire_1.o.segment_index, "Segment Count": sp_prepare_wire_1.o.segment_count}, Segment=for_each_2.index).props(width=228.05)
            bounding_box_1 = g.BoundingBox(sp_isolate_segment_1.o.segment)
            _domain_size = g.DomainSize(sp_isolate_segment_1.o.segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            sp_bezier_segment_clipping = SPBezierSegmentClipping(**{"To Crop": sp_isolate_segment_1.o.segment, "Target Segment": sp_isolate_segment.o.segment, "Switch Side": True})
            vector = bounding_box_1.o.max - sample_index
            vector_1 = sample_index_1.o.value - bounding_box_1.o.min
            boolean_math = ((vector.x > 0.0).props(width=100.0, hide=True) & (vector_1.x > 0.0).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_1 = ((vector.y > 0.0).props(width=100.0, hide=True) & (vector_1.y > 0.0).props(width=100.0, hide=True)).props(width=100.0, hide=True)
            boolean_math_2 = (boolean_math & boolean_math_1).props(width=100.0, hide=True)
            with g.Frame():
                transform_geometry = g.TransformGeometry(geometry=g.IcoSphere(0.06), translation=g.Mix.vector(0.5, bounding_box_1.o.min, bounding_box_1.o.max).props(hide=True).o.result_vector).props(width=140.0, hide=True)
                sample_index_2 = g.SampleIndex.point.boolean(reroute, g.AccumulateField.point.integer(boolean_math_2).props(hide=True).o.total).props(hide=True)
                switch = sample_index_2.o.value.switch.geometry(true=transform_geometry).props(hide=True)
            reroute >> geometry_2.input
            boolean_math_2 >> value_1.input
            switch >> output_1.input
            sample_index_3 = g.SampleIndex.point.boolean(geometry_2.output, value_1.output, g.Index()).props(hide=True)
            geometry_2.output >> prepared_wires.input
            sample_index_3 >> value.input
            output_1.output >> output.input
        _domain_size_1 = g.DomainSize(sp_isolate_segment.o.segment).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        join_geometry = g.JoinGeometry((g.Reroute(input=geometry).props(width=19.0), output.output))
        viewer = g.Viewer()
        viewer.items.geometry(sp_bezier_segment_clipping, "Geometry")
        viewer.items.float(name="Value")

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (34.4, -39.34), "Frame.003", (("Value", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (2614.65, -217.69), "Frame.002", (("Boolean", "Boolean Math.007", "Boolean"), ("Boolean#1", "Boolean Math.009", "Boolean"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (2489.67, -199.0), "Frame.002", (("Boolean", "Compare.009", "Result"), ("Boolean#1", "Compare.011", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (2486.94, -239.27), "Frame.002", (("Boolean", "Compare.010", "Result"), ("Boolean#1", "Compare.012", "Result"), )),
            "Bounding Box": ("GeometryNodeBoundBox", (1384.16, -271.14), "Frame", (("Geometry", "Group.002", "Segment"), )),
            "Bounding Box.001": ("GeometryNodeBoundBox", (1792.51, -140.8), "Frame.002", (("Geometry", "Group.001", "Segment"), )),
            "Compare.004": ("FunctionNodeCompare", (30.02, -39.97), "Frame.001", (("A", "For Each Geometry Element Input.002", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "Compare.009": ("FunctionNodeCompare", (2363.33, -123.88), "Frame.002", (("A", "Separate XYZ.004", "X"), )),
            "Compare.010": ("FunctionNodeCompare", (2363.33, -159.46), "Frame.002", (("A", "Separate XYZ.004", "Y"), )),
            "Compare.011": ("FunctionNodeCompare", (2367.57, -268.32), "Frame.002", (("A", "Separate XYZ.005", "X"), )),
            "Compare.012": ("FunctionNodeCompare", (2367.57, -303.9), "Frame.002", (("A", "Separate XYZ.005", "Y"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (1466.57, -336.69), None, (("Geometry", "Group.004", "Segment"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (1849.77, -468.29), "Frame.002", (("Geometry", "Group.001", "Segment"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (850.66, -432.06), "Frame", (("Geometry", "Points.004", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (1354.89, -210.5), "Frame.002", (("Geometry", "Points.005", "Points"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (450.22, -105.24), "Frame.002", (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1565.15, -309.84), "Frame", (("Max", "Bounding Box", "Max"), ("Min", "Bounding Box", "Min"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (3256.99, -108.24), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Output", "Switch.001", "Output"), ("Value", "Boolean Math.005", "Boolean"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (3655.92, -113.45), "Frame.002", (("Output", "For Each Geometry Element Output.001", "Output"), ("Prepared Wires", "For Each Geometry Element Output.001", "Geometry#1"), ("Value", "Sample Index.002", "Value"), )),
            "Frame": ("NodeFrame", (-288.0, -358.94), None, ()),
            "Frame.001": ("NodeFrame", (644.16, -171.71), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-299.51, 494.47), None, ()),
            "Frame.003": ("NodeFrame", (2786.69, -390.12), "Frame.002", ()),
            "Group": ("GeometryNodeGroup", (216.15, -39.18), "Frame", (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-757.2, 543.49), None, ()),
            "Group Output": ("NodeGroupOutput", (3991.85, 297.41), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (1523.78, -30.28), "Frame.002", (("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "Group.005", "Segment Count"), ("Segment index", "Group.005", "Segment Index"), ("Wire", "Group.005", "Wire"), )),
            "Group.002": ("GeometryNodeGroup", (1125.87, -213.49), "Frame", (("Closed Wire", "Group.006", "Is Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), ("Wire", "Group.006", "Wire"), )),
            "Group.003": ("GeometryNodeGroup", (2155.26, -429.73), "Frame.002", (("Target Segment", "Group.004", "Segment"), ("To Crop", "Group.001", "Segment"), )),
            "Group.004": ("GeometryNodeGroup", (1198.44, -256.92), None, (("Closed Wire", "Group.006", "Is Closed"), ("Segment Count", "Group.006", "Segment Count"), ("Segment index", "Group.006", "Segment Index"), ("Wire", "Group.006", "Wire"), )),
            "Group.005": ("GeometryNodeGroup", (891.73, -115.94), "Frame.002", (("Wire", "Separate Geometry.003", "Selection"), )),
            "Group.006": ("GeometryNodeGroup", (787.66, -104.38), "Frame", (("Wire", "Realize Instances", "Geometry"), )),
            "Ico Sphere.001": ("GeometryNodeMeshIcoSphere", (34.54, -88.19), "Frame.003", ()),
            "Index": ("GeometryNodeInputIndex", (1608.86, -541.56), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (3475.99, -280.12), "Frame.002", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3815.18, 362.6), None, (("Geometry", "For Each Geometry Element Output.002", "Output"), ("Geometry", "Reroute.002", "Output"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (41.49, -151.98), "Frame.002", ()),
            "Mix": ("ShaderNodeMix", (30.34, -223.07), "Frame.003", (("A#1", "Bounding Box.001", "Min"), ("B#1", "Bounding Box.001", "Max"), )),
            "Object Info": ("GeometryNodeObjectInfo", (30.18, -30.22), "Frame", (("Object", "Group Input", "Object"), )),
            "Points.003": ("GeometryNodePoints", (277.58, -202.1), "Frame.002", (("Count", "Sample Index.003", "Value"), )),
            "Points.004": ("GeometryNodePoints", (641.35, -470.24), "Frame", ()),
            "Points.005": ("GeometryNodePoints", (1185.6, -253.51), "Frame.002", (("Count", "Group.005", "Segment Count"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (570.9, -120.26), "Frame", (("Geometry", "Group", "Prepared Wires"), )),
            "Reroute": ("NodeReroute", (209.79, -375.7), "Frame.002", (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (2742.94, -393.21), "Frame.002", (("Input", "Reroute.003", "Output"), )),
            "Reroute.002": ("NodeReroute", (3663.96, 549.59), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (1670.39, -396.19), "Frame.002", (("Input", "Points.004", "Points"), )),
            "Reroute.004": ("NodeReroute", (35.21, -257.74), "Frame.002", (("Input", "Group Input", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1814.78, -206.18), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Min"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1815.55, -407.89), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output", "Max"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (3490.99, -229.9), "Frame.002", (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), ("Index", "Index.001", "Index"), ("Value", "For Each Geometry Element Output.001", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (277.35, -253.59), "Frame.002", (("Geometry", "Reroute.004", "Output"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (209.26, -89.69), "Frame.003", (("Geometry", "Reroute.001", "Output"), ("Value", "Accumulate Field", "Total"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (33.54, -91.69), "Frame.001", (("Geometry", "Reroute", "Output"), ("Selection", "Compare.004", "Result"), )),
            "Separate XYZ.004": ("ShaderNodeSeparateXYZ", (2202.23, -101.21), "Frame.002", (("Vector", "Vector Math.004", "Vector"), )),
            "Separate XYZ.005": ("ShaderNodeSeparateXYZ", (2206.47, -245.65), "Frame.002", (("Vector", "Vector Math.005", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (212.35, -125.79), "Frame.003", (("Switch", "Sample Index.004", "Value"), ("True", "Transform Geometry", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (213.33, -174.49), "Frame.003", (("Geometry", "Ico Sphere.001", "Mesh"), ("Translation", "Mix", "Result#1"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (2038.54, -95.58), "Frame.002", (("Vector", "Bounding Box.001", "Max"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (2042.79, -240.01), "Frame.002", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Bounding Box.001", "Min"), )),
            "Viewer": ("GeometryNodeViewer", (2030.19, 26.45), None, (("Geometry", "Group.003", "Geometry"), )),
        }