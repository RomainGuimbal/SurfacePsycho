from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInsetWire import SPInsetWire


class SPInset(CustomGeometryGroup):
    _name = "SP - Inset"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.sp_inset", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        selection = tree.inputs.boolean("Selection", True, hide_value=True)
        thickness = tree.inputs.float("Thickness", 0.01, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        offset_even = tree.inputs.boolean("Offset Even", True, structure_type="SINGLE", force_non_field=True)
        depth = tree.inputs.float("Depth", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        individual = tree.inputs.boolean("Individual", False)
        geometry_1 = tree.outputs.geometry("Geometry")

        capture = g.CaptureAttribute.point(geometry=geometry)
        output = capture.items.boolean(selection, "Output")
        capture_1 = g.CaptureAttribute.face(geometry=capture.o.geometry)
        output_1 = capture_1.items.boolean(output.output, "Output")
        mesh_island = g.MeshIsland()
        separate_geometry = (
            capture_1.o.geometry
            >> g.SplitEdges(selection=individual)
            >> g.SeparateGeometry.face(selection=output_1.output)
        )
        repeat_zone = g.RepeatZone(g.SampleIndex.point.integer(separate_geometry.o.selection, mesh_island.o.island_count))
        geometry_2 = repeat_zone.items.geometry(name="Geometry")
        b = repeat_zone.items.integer(name="B")
        separate_geometry_1 = g.SeparateGeometry.face(separate_geometry.o.selection, g.Compare.integer.equal(mesh_island.o.island_index, b.current))
        sp_inset_wire = SPInsetWire(Geometry=separate_geometry_1.o.selection, Thickness=thickness, **{"Offset Even": offset_even}, Depth=depth)
        (
            g.JoinGeometry((geometry_2.current, sp_inset_wire)).props(hide=True)
            >> geometry_2.next
        )
        b.current + 1.0 >> b.next
        (
            g.JoinGeometry((geometry_2.result, separate_geometry.o.inverted))
            >> g.MergeByDistance(distance=0.0001)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute.008": ("GeometryNodeCaptureAttribute", (-1898.77, 315.13), None, (("Geometry", "Group Input", "Geometry"), ("Output", "Group Input", "Selection"), )),
            "Capture Attribute.010": ("GeometryNodeCaptureAttribute", (-1696.82, 337.17), None, (("Geometry", "Capture Attribute.008", "Geometry"), ("Output", "Capture Attribute.008", "Output"), )),
            "Compare": ("FunctionNodeCompare", (-864.87, 85.74), None, (("A", "Mesh Island", "Island Index"), ("B", "Repeat Input", "B"), )),
            "Group Input": ("NodeGroupInput", (-2229.46, 8.36), None, ()),
            "Group Output": ("NodeGroupOutput", (545.97, 121.78), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-441.71, 5.29), None, (("Depth", "Group Input", "Depth"), ("Geometry", "Separate Geometry.001", "Selection"), ("Offset Even", "Group Input", "Offset Even"), ("Thickness", "Group Input", "Thickness"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (216.08, 135.78), None, (("Geometry", "Repeat Output", "Geometry"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (-198.7, 305.69), None, (("Geometry", "Group.001", "Geometry"), ("Geometry", "Repeat Input", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-193.83, 259.8), None, (("Value", "Repeat Input", "B"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (385.76, 137.54), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (-1296.71, 186.7), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-852.29, 368.82), None, (("Iterations", "Sample Index", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (14.47, 278.83), None, (("B", "Math", "Value"), ("Geometry", "Join Geometry.001", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-1089.41, 355.98), None, (("Geometry", "Separate Geometry", "Selection"), ("Value", "Mesh Island", "Island Count"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1293.16, 347.77), None, (("Geometry", "Split Edges", "Mesh"), ("Selection", "Capture Attribute.010", "Output"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-669.59, 148.58), None, (("Geometry", "Separate Geometry", "Selection"), ("Selection", "Compare", "Result"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (-1474.44, 339.46), None, (("Mesh", "Capture Attribute.010", "Geometry"), ("Selection", "Group Input", "Individual"), )),
        }