from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateControlGridSide import SPIsolateControlGridSide
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuild3DSegment import SPRebuild3DSegment
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom


class SPRebuildSegmentOfBezierPatchTrim3DSpace(CustomGeometryGroup):
    _name = "SP - Rebuild Segment of Bezier Patch Trim [3D Space]"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 320, "node_tool_idname": "geometry.sp_rebuild_segment_of_bezier_patch_trim", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_bezier_patch = tree.inputs.geometry("Meshed Bezier patch")
        segment = tree.inputs.integer("Segment", 0, structure_type="SINGLE", force_non_field=True)
        grid_info = tree.inputs.bundle("Grid Info")
        segment_cp = tree.outputs.geometry("Segment CP")

        with g.Frame("Rebuild UV edge"):
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": meshed_bezier_patch, "Keep Position Global": True, "Degree Name": "Contour Degree", "IsClamped Name": "IsClamped_trim_contour"}).props(width=316.33, warning_propagation="NONE")
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=segment).props(width=316.33)
            separate_bundle = g.SeparateBundle(grid_info)
            grid = separate_bundle.items.geometry("Grid", structure_type="")
            separate_bundle.items.integer("Degree U", structure_type="SINGLE")
            separate_bundle.items.integer("Degree V", structure_type="SINGLE")
            u_count = separate_bundle.items.integer("U Count", structure_type="SINGLE")
            v_count = separate_bundle.items.integer("V Count", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped U", structure_type="SINGLE")
            separate_bundle.items.boolean("Clamped V", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic U", structure_type="SINGLE")
            separate_bundle.items.boolean("Cyclic V", structure_type="SINGLE")
            sp_isolate_control_grid_side = SPIsolateControlGridSide(**{"Control Grid": grid.output, "U Count": u_count.output, "V Count": v_count.output}, Side=segment % 4).props(width=200.0)
        compare = g.Compare.integer.equal(g.DomainSize(geometry=sp_rebuild_contour_control_geom, component="INSTANCES").o.instance_count, 0)
        sp_rebuild_3d_segment = SPRebuild3DSegment(**{"UV Segment": sp_isolate_segment_from_flat_list.o.segment, "Segment Info": sp_isolate_segment_from_flat_list.o.segment_info, "Grid Info": grid_info}).props(width=297.48)
        (
            compare.o.result.switch.geometry(sp_rebuild_3d_segment, g.Reroute(input=sp_isolate_control_grid_side.o.selection).props(width=19.0))
            >> segment_cp
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-823.0, 635.69), None, (("A", "Domain Size", "Instance Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-986.03, 613.15), None, (("Geometry", "Group.004", "Prepared Wires"), )),
            "Frame.001": ("NodeFrame", (-1843.41, 807.92), None, ()),
            "Group Input": ("NodeGroupInput", (-2368.1, 205.16), None, ()),
            "Group Output": ("NodeGroupOutput", (-38.49, 332.5), None, (("Segment CP", "Switch.002", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-866.93, 277.63), None, (("Grid Info", "Group Input", "Grid Info"), ("Segment Info", "Group.005", "Segment Info"), ("UV Segment", "Group.005", "Segment"), )),
            "Group.004": ("GeometryNodeGroup", (30.2, -332.04), "Frame.001", (("Target meshed Curve", "Group Input", "Meshed Bezier patch"), )),
            "Group.005": ("GeometryNodeGroup", (453.85, -378.52), "Frame.001", (("Segment", "Group Input", "Segment"), ("Wires", "Group.004", "Prepared Wires"), )),
            "Group.006": ("GeometryNodeGroup", (249.84, -41.86), "Frame.001", (("Control Grid", "Separate Bundle.005", "Grid"), ("Side", "Integer Math.004", "Value"), ("U Count", "Separate Bundle.005", "U Count"), ("V Count", "Separate Bundle.005", "V Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (58.76, -174.7), "Frame.001", (("Value", "Group Input", "Segment"), )),
            "Reroute.002": ("NodeReroute", (-929.27, 720.59), None, (("Input", "Group.006", "Selection"), )),
            "Separate Bundle.005": ("NodeSeparateBundle", (60.86, -36.2), "Frame.001", (("Bundle", "Group Input", "Grid Info"), )),
            "Switch.002": ("GeometryNodeSwitch", (-280.09, 378.57), None, (("False", "Group.003", "3D Segment"), ("Switch", "Compare", "Result"), ("True", "Reroute.002", "Output"), )),
        }