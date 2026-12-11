from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateWireIntern import SPInterpolateWireIntern
from nodebpy_lib.SPPrepareWire import SPPrepareWire


class SPInterpolateContour(CustomGeometryGroup):
    _name = "SP - Interpolate Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_interpolate_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        contour_control_points = tree.inputs.geometry("Contour Control Points")
        parametrization = tree.inputs.menu("Parametrization", "Uniform", optional_label=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", True, structure_type="SINGLE", force_non_field=True)
        sampled_contour = tree.outputs.geometry("Sampled Contour")

        menu_switch = g.MenuSwitch.integer(parametrization, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3, "Foley": 4})
        with g.Frame("TODO"):
            _menu_switch_1 = g.MenuSwitch.integer(items={"Uniform Clamped": 0, "Uniform Unclamped": 1, "Rolling Average on Parameter": 2}).props(label="Knot", width=231.57)
        mesh_island = g.MeshIsland()
        sample_index = g.SampleIndex.point.integer(contour_control_points, mesh_island.o.island_count).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(hide=True))
        mesh = for_each.generated_items.geometry(name="Mesh")
        with g.Frame("Isolate wire"):
            separate_geometry = g.SeparateGeometry.point(contour_control_points, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=259.48)
        sp_interpolate_wire_intern = SPInterpolateWireIntern(Wire=sp_prepare_wire, **{"Segment Index": sp_prepare_wire.o.segment_index, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"Closed Wire": sp_prepare_wire.o.is_closed, "Parametrization Method": menu_switch.o.output, "Knot Method": menu_switch.o.output, "Overwrite Knot": overwrite_knot}).props(width=259.48)
        sp_interpolate_wire_intern >> mesh.input

        mesh.output >> sampled_contour

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.004": ("FunctionNodeCompare", (30.3, -40.28), "Frame.001", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (4620.91, -580.3), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (5668.28, -671.95), None, (("Mesh", "Group.004", "Wire"), )),
            "Frame": ("NodeFrame", (4914.53, -1030.73), None, ()),
            "Frame.001": ("NodeFrame", (4790.65, -492.53), None, ()),
            "Group Input": ("NodeGroupInput", (4040.41, -746.68), None, ()),
            "Group Output": ("NodeGroupOutput", (5866.43, -750.17), None, (("Sampled Contour", "For Each Geometry Element Output", "Mesh"), )),
            "Group.003": ("GeometryNodeGroup", (5035.13, -590.73), None, (("Wire", "Separate Geometry.003", "Selection"), )),
            "Group.004": ("GeometryNodeGroup", (5356.54, -684.01), None, (("Clamped", "Group.003", "Clamped"), ("Closed Wire", "Group.003", "Is Closed"), ("Knot Method", "Menu Switch.001", "Output"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Parametrization Method", "Menu Switch.001", "Output"), ("Segment Count", "Group.003", "Segment Count"), ("Segment Index", "Group.003", "Segment Index"), ("Wire", "Group.003", "Wire"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (4465.27, -880.11), None, (("Menu", "Group Input", "Parametrization"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (30.0, -35.8), "Frame", ()),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (4283.92, -516.9), None, ()),
            "Points.003": ("GeometryNodePoints", (4448.27, -677.17), None, (("Count", "Sample Index.003", "Value"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (4449.07, -626.54), None, (("Geometry", "Group Input", "Contour Control Points"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (42.24, -174.66), "Frame.001", (("Geometry", "Group Input", "Contour Control Points"), ("Selection", "Compare.004", "Result"), )),
        }