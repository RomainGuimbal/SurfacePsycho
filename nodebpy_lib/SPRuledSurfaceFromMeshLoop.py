from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CornerAngle import CornerAngle
from nodebpy_lib.SPInterpolateBezierPatch import SPInterpolateBezierPatch
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex


class SPRuledSurfaceFromMeshLoop(CustomGeometryGroup):
    _name = "SP - Ruled Surface from Mesh Loop"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_ruled_surface_from_mesh_loop", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        mesh_target = tree.inputs.object("Mesh Target")
        interpolate = tree.inputs.boolean("Interpolate", False, description="For the patch to pass by each point", structure_type="SINGLE", force_non_field=True)
        menu = tree.inputs.menu("Menu", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        remove_named_attribute = g.RemoveNamedAttribute(geometry=g.ObjectInfo(object=mesh_target, transform_space="RELATIVE").props(hide=True).o.geometry, pattern_mode="Wildcard", name="*").props(width=170.0, warning_propagation="NONE")
        for_each = g.ForEachGeometryElementZone(geometry=g.Reroute(input=geometry).props(width=19.0))
        position = for_each.items.vector(g.Position(), "Position")
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        with g.Frame("Isolate Nearest face"):
            compare = g.Compare.integer.equal(g.Index(), g.SampleNearest.face(remove_named_attribute, position.output))
            separate_geometry = (
                g.Reroute(input=remove_named_attribute.o.geometry).props(width=19.0)
                >> g.SeparateGeometry.face(selection=compare)
            )
        with g.Frame():
            capture = g.CaptureAttribute.corner(geometry=separate_geometry.o.selection)
            value = capture.items.float(CornerAngle(**{"Corner index": g.Index()}).props(width=206.08).o.clamped_angle, "Value")
            sample_index = (
                capture.o.geometry
                >> g.SortElements.point(sort_weight=value.output)
                >> g.SeparateGeometry.point(selection=g.Index() < 4)
                >> g.ConvexHull()
                >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())
            )
            set_position = g.SetPosition(geometry=g.Grid(vertices_x=2, vertices_y=2).props(hide=True), position=sample_index).props(hide_inputs=["Selection", "Offset"])
        _reroute = g.Reroute().props(label="Chordal is broken ? Or Runge's ?", width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=interpolate).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        (
            (g.DomainSize(reroute_2).o.point_count > 4).switch.geometry(reroute_2, set_position)
            >> geometry_2.input
        )
        sp_reorder_grid_index = SPReorderGridIndex(Geometry=g.MergeByDistance(geometry=geometry_2.output, distance=0.0001)).props(width=239.13)
        sp_interpolate_bezier_patch = SPInterpolateBezierPatch(Geometry=sp_reorder_grid_index, Menu=g.Reroute(input=menu).props(width=19.0)).props(width=272.84)
        (
            reroute_1.o.output.switch.geometry(sp_reorder_grid_index, sp_interpolate_bezier_patch)
            >> g.SetShadeSmooth.edge()
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (468.99, -30.2), "Frame.001", (("Geometry", "Separate Geometry", "Selection"), ("Value", "Group.003", "Clamped Angle"), )),
            "Compare": ("FunctionNodeCompare", (220.32, -148.95), "Frame", (("A", "Index", "Index"), ("B", "Sample Nearest", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (2361.34, 870.23), None, (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (658.99, -222.09), "Frame.001", (("A", "Index.004", "Index"), )),
            "Convex Hull": ("GeometryNodeConvexHull", (1038.99, -126.15), "Frame.001", (("Geometry", "Separate Geometry.001", "Selection"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (2171.34, 870.23), None, (("Geometry", "Reroute.005", "Output"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (486.5, 596.49), None, (("Geometry", "Reroute", "Output"), ("Position", "Position", "Position"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (2766.34, 745.44), None, (("Geometry", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (703.06, 788.66), None, ()),
            "Frame.001": ("NodeFrame", (942.35, 349.41), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (1231.29, -106.87), "Frame.001", ()),
            "Group": ("GeometryNodeGroup", (3146.34, 838.79), None, (("Geometry", "Merge by Distance", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (54.0, 665.35), None, ()),
            "Group Output": ("NodeGroupOutput", (4304.63, 926.12), None, (("Geometry", "Set Shade Smooth.001", "Mesh"), )),
            "Group.002": ("GeometryNodeGroup", (3447.97, -27.41), None, (("Geometry", "Group", "Geometry"), ("Menu", "Reroute.006", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (219.96, -64.29), "Frame.001", (("Corner index", "Index.002", "Index"), )),
            "Index": ("GeometryNodeInputIndex", (30.32, -136.01), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (29.96, -134.64), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (1038.99, -350.56), "Frame.001", ()),
            "Index.004": ("GeometryNodeInputIndex", (468.99, -296.15), "Frame.001", ()),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2956.34, 745.44), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "Object Info": ("GeometryNodeObjectInfo", (281.5, 762.92), None, (("Object", "Group Input", "Mesh Target"), )),
            "Position": ("GeometryNodeInputPosition", (281.5, 457.39), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (1038.99, -250.79), "Frame.001", ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (471.5, 782.09), None, (("Geometry", "Object Info", "Geometry"), )),
            "Reroute": ("NodeReroute", (421.5, 630.19), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (3816.75, -102.9), None, ()),
            "Reroute.002": ("NodeReroute", (360.32, -41.06), "Frame", (("Input", "Remove Named Attribute", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (2121.34, 639.09), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.006": ("NodeReroute", (281.5, -132.82), None, (("Input", "Group Input", "Menu"), )),
            "Reroute.007": ("NodeReroute", (281.5, 946.81), None, (("Input", "Group Input", "Interpolate"), )),
            "Reroute.008": ("NodeReroute", (3862.13, 946.81), None, (("Input", "Reroute.007", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1228.99, -165.33), "Frame.001", (("Geometry", "Convex Hull", "Convex Hull"), ("Index", "Index.003", "Index"), ("Value", "Position.002", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (30.32, -235.77), "Frame", (("Geometry", "Remove Named Attribute", "Geometry"), ("Sample Position", "For Each Geometry Element Input", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (443.36, -77.47), "Frame", (("Geometry", "Reroute.002", "Output"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (848.99, -126.15), "Frame.001", (("Geometry", "Sort Elements", "Geometry"), ("Selection", "Compare.002", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (1440.47, -66.81), "Frame.001", (("Geometry", "Grid", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Set Shade Smooth.001": ("GeometryNodeSetShadeSmooth", (4114.63, 926.12), None, (("Mesh", "Switch.001", "Output"), )),
            "Sort Elements": ("GeometryNodeSortElements", (658.99, -30.2), "Frame.001", (("Geometry", "Capture Attribute", "Geometry"), ("Sort Weight", "Capture Attribute", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2576.34, 745.44), None, (("False", "Reroute.005", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Set Position", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (3924.63, 926.12), None, (("False", "Group", "Geometry"), ("Switch", "Reroute.008", "Output"), ("True", "Group.002", "Geometry"), )),
        }