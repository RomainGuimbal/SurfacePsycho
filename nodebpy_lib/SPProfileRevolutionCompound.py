import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAdjustRevolutionSweepAngle import SPAdjustRevolutionSweepAngle
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment


class SPProfileRevolutionCompound(CustomGeometryGroup):
    _name = "SP - Profile Revolution Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_profile_revolution_compound", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        flatten = tree.inputs.boolean("Flatten", False, description="Project profile on a plane perpendicular to the axis")
        normal = tree.inputs.menu("Normal", "X", expanded=True, optional_label=True)
        sweep_angle = tree.inputs.float("Sweep Angle", math.tau, min_value=-math.tau, max_value=math.tau, subtype="ANGLE")
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Flatten"):
            menu_switch = g.MenuSwitch.integer(normal, {"X": 1, "Y": 1, "Z": 1})
            combine_xyz = g.CombineXYZ(x=(~menu_switch.o.x).props(hide=True), y=(~menu_switch.o.y).props(hide=True), z=(~menu_switch.o.z).props(hide=True))
            attribute_statistic = g.AttributeStatistic.point.vector(geometry, attribute=g.Position()).props(hide=True)
            transform_geometry = g.TransformGeometry(geometry=geometry, translation=((0.0, 0.0, 0.0) - attribute_statistic.o.median).props(hide=True)).props(width=140.0, hide=True)
            transform_geometry_1 = g.TransformGeometry(geometry=transform_geometry, translation=attribute_statistic.o.median, scale=combine_xyz).props(width=140.0)
            switch = flatten.switch.geometry(geometry, transform_geometry_1)
        with g.Frame("Isolate Axis"):
            edge_vertices = g.EdgeVertices()
            vertex_neighbors = g.VertexNeighbors()
            compare = g.Compare.integer.equal(vertex_neighbors.o.vertex_count.point.at(edge_vertices.o.vertex_index_1), 1)
            compare_1 = g.Compare.integer.equal(vertex_neighbors.o.vertex_count.point.at(edge_vertices.o.vertex_index_2), 1)
            separate_geometry = (
                switch
                >> g.SeparateGeometry.edge(selection=compare.o.result & compare_1)
            )
            domain_size = g.DomainSize(separate_geometry.o.selection)
            reroute = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            separate_geometry_1 = g.SeparateGeometry.edge(separate_geometry.o.selection, g.Compare.integer.equal(g.Index(), 0).props(hide=True)).props(hide=True)
            switch_1 = (domain_size.o.edge_count > 1).switch.geometry(reroute, g.JoinGeometry((reroute, separate_geometry_1.o.inverted)))
            _warning = g.Warning(show=domain_size.o.edge_count < 1, message="No Axis Found")
        mesh_island = g.MeshIsland()
        reroute_1 = g.Reroute(input=sweep_angle).props(width=19.0)
        reroute_2 = g.Reroute(input=separate_geometry_1.o.selection).props(width=19.0)
        reroute_3 = g.Reroute(input=switch_1).props(width=19.0)
        points = g.Points(g.SampleIndex.point.integer(reroute_3, mesh_island.o.island_count).props(hide=True)).props(width=106.15, hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        separate_geometry_2 = g.SeparateGeometry.point(reroute_3, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index))
        sp_is_wire_closed = SPIsWireClosed(**{"Wire Control Geom": separate_geometry_2.o.selection}).props(width=224.0)
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry_2.o.selection).props(width=180.0)
        for_each_1 = g.ForEachGeometryElementZone(geometry=g.Points(sp_prepare_wire.o.segment_count).props(width=100.0, hide=True))
        geometry_3 = for_each_1.generated_items.geometry(name="Geometry")
        sp_isolate_segment = SPIsolateSegment(Wire=sp_prepare_wire, **{"Segment index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count, "Closed Wire": sp_is_wire_closed}, Segment=for_each_1.index).props(width=296.97)
        sp_isolate_segment >> geometry_3.input
        geometry_3.output >> geometry_2.input
        with g.Frame("Assemble"):
            mesh_island_1 = g.MeshIsland()
            sample_index = g.SampleIndex.point.integer(geometry_2.output, mesh_island_1.o.island_count).props(hide=True)
            for_each_2 = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(width=106.15, hide=True))
            geometry_4 = for_each_2.generated_items.geometry(name="Geometry")
            separate_geometry_3 = g.SeparateGeometry.point(geometry_2.output, g.Compare.integer.equal(for_each_2.index, mesh_island_1.o.island_index))
            sp_adjust_revolution_sweep_angle = SPAdjustRevolutionSweepAngle(Geometry=g.JoinGeometry((reroute_2, separate_geometry_3.o.selection)), **{"Sweep Angle": reroute_1}).props(width=296.97)
            g.GeometryToInstance(sp_adjust_revolution_sweep_angle) >> geometry_4.input
            (
                SPSetPatchInstanceType(Geometry=geometry_4.output, Menu="Revolution").props(width=296.97)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (256.94, -84.58), "Frame", (("Attribute", "Position", "Position"), ("Geometry", "Group Input", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (617.64, -398.5), "Frame.001", (("Boolean", "Compare.007", "Result"), ("Boolean#1", "Compare.009", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (477.86, -310.02), "Frame", (("Boolean", "Menu Switch", "X"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (477.86, -343.04), "Frame", (("Boolean", "Menu Switch", "Y"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (477.86, -376.05), "Frame", (("Boolean", "Menu Switch", "Z"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (636.48, -287.92), "Frame", (("X", "Boolean Math.001", "Boolean"), ("Y", "Boolean Math.002", "Boolean"), ("Z", "Boolean Math.003", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (-701.41, -81.94), None, (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island", "Island Index"), )),
            "Compare.001": ("FunctionNodeCompare", (932.27, -155.96), "Frame.001", (("A", "Index", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (768.02, -152.8), "Frame.003", (("A", "For Each Geometry Element Input.002", "Index"), ("B", "Mesh Island.002", "Island Index"), )),
            "Compare.006": ("FunctionNodeCompare", (1224.05, -514.72), "Frame.001", (("A", "Domain Size.002", "Edge Count"), )),
            "Compare.007": ("FunctionNodeCompare", (453.42, -333.46), "Frame.001", (("A", "Evaluate at Index", "Value"), )),
            "Compare.008": ("FunctionNodeCompare", (1223.37, -346.85), "Frame.001", (("A", "Domain Size.002", "Edge Count"), )),
            "Compare.009": ("FunctionNodeCompare", (449.13, -485.42), "Frame.001", (("A", "Evaluate at Index.001", "Value"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (1035.35, -455.32), "Frame.001", (("Geometry", "Separate Geometry.002", "Selection"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (35.41, -528.11), "Frame.001", ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (250.09, -358.21), "Frame.001", (("Index", "Edge Vertices", "Vertex Index 1"), ("Value", "Vertex Neighbors", "Vertex Count"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (244.1, -500.01), "Frame.001", (("Index", "Edge Vertices", "Vertex Index 2"), ("Value", "Vertex Neighbors", "Vertex Count"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-898.15, 13.54), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (56.41, 16.93), None, (("Geometry", "Points.001", "Points"), )),
            "For Each Geometry Element Input.002": ("GeometryNodeForeachGeometryElementInput", (571.28, -57.32), "Frame.003", (("Geometry", "Points.002", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (868.49, 30.7), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry#1"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (688.03, 65.54), None, (("Geometry", "Group.016", "Segment"), )),
            "For Each Geometry Element Output.002": ("GeometryNodeForeachGeometryElementOutput", (2023.76, -92.61), "Frame.003", (("Geometry", "Geometry to Instance", "Instances"), )),
            "Frame": ("NodeFrame", (-4711.24, 81.04), None, ()),
            "Frame.001": ("NodeFrame", (-3229.41, -52.38), None, ()),
            "Frame.003": ("NodeFrame", (1262.12, 27.04), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (1807.5, -182.79), "Frame.003", (("Geometry", "Group.018", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-4941.09, -48.44), None, ()),
            "Group Output": ("NodeGroupOutput", (4179.95, -264.21), None, (("Geometry", "Group.017", "Geometry"), )),
            "Group.016": ("GeometryNodeGroup", (315.14, 147.65), None, (("Closed Wire", "SP - Is Wire Closed", "Is Closed"), ("Segment", "For Each Geometry Element Input.001", "Index"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), ("Segment index", "SP - Prepare Wire", "Segment Index"), ("Wire", "SP - Prepare Wire", "Wire"), )),
            "Group.017": ("GeometryNodeGroup", (2244.18, -145.58), "Frame.003", (("Geometry", "For Each Geometry Element Output.002", "Geometry#1"), )),
            "Group.018": ("GeometryNodeGroup", (1450.37, -183.92), "Frame.003", (("Geometry", "Join Geometry", "Geometry"), ("Sweep Angle", "Reroute.005", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (758.62, -149.77), "Frame.001", ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1264.54, -164.14), "Frame.003", (("Geometry", "Reroute.002", "Output"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (1222.93, -168.13), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Geometry", "Separate Geometry.003", "Inverted"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (313.05, -260.59), "Frame", (("Menu", "Group Input", "Normal"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-1439.3, -144.65), None, ()),
            "Mesh Island.002": ("GeometryNodeInputMeshIsland", (30.14, -215.5), "Frame.003", ()),
            "Points": ("GeometryNodePoints", (-1032.72, -110.11), None, (("Count", "Sample Index", "Value"), )),
            "Points.001": ("GeometryNodePoints", (-67.16, -74.89), None, (("Count", "SP - Prepare Wire", "Segment Count"), )),
            "Points.002": ("GeometryNodePoints", (436.71, -180.97), "Frame.003", (("Count", "Sample Index.003", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (30.21, -71.19), "Frame", ()),
            "Reroute": ("NodeReroute", (-1341.68, -70.51), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (1205.72, -147.38), "Frame.001", (("Input", "Separate Geometry.002", "Inverted"), )),
            "Reroute.002": ("NodeReroute", (1444.54, -473.05), None, (("Input", "Separate Geometry.003", "Selection"), )),
            "Reroute.005": ("NodeReroute", (1992.03, -450.24), None, (("Input", "Group Input", "Sweep Angle"), )),
            "SP - Is Wire Closed": ("GeometryNodeGroup", (-306.78, 129.26), None, (("Wire Control Geom", "Separate Geometry", "Selection"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-304.6, -19.98), None, (("Wire", "Separate Geometry", "Selection"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1235.4, -127.12), None, (("Geometry", "Reroute", "Output"), ("Value", "Mesh Island", "Island Count"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (234.03, -197.97), "Frame.003", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Value", "Mesh Island.002", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-524.62, 34.94), None, (("Geometry", "Reroute", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (944.81, -35.92), "Frame.003", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Selection", "Compare.004", "Result"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (800.5, -272.21), "Frame.001", (("Geometry", "Switch", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (1224.81, -248.53), "Frame.001", (("Geometry", "Separate Geometry.002", "Selection"), ("Selection", "Compare.001", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1136.08, -35.95), "Frame", (("False", "Group Input", "Geometry"), ("Switch", "Group Input", "Flatten"), ("True", "Transform Geometry", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1440.23, -36.1), "Frame.001", (("False", "Reroute.001", "Output"), ("Switch", "Compare.008", "Result"), ("True", "Join Geometry.001", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (810.65, -151.7), "Frame", (("Geometry", "Transform Geometry.001", "Geometry"), ("Scale", "Combine XYZ", "Vector"), ("Translation", "Attribute Statistic", "Median"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (631.53, -205.55), "Frame", (("Geometry", "Group Input", "Geometry"), ("Translation", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (470.4, -211.44), "Frame", (("Vector#1", "Attribute Statistic", "Median"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (30.1, -437.53), "Frame.001", ()),
            "Warning.001": ("GeometryNodeWarning", (1392.23, -532.66), "Frame.001", (("Show", "Compare.006", "Result"), )),
        }