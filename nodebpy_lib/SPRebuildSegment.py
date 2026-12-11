from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsolateSegmentFromFlatList import SPIsolateSegmentFromFlatList
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPRebuildSegmentOfBezierPatchTrim3DSpace import SPRebuildSegmentOfBezierPatchTrim3DSpace
from nodebpy_lib.utils.SPRebuildPatchControlGeom import SPRebuildPatchControlGeom
from nodebpy_lib.utils.attribute_utils.SPObjectType import SPObjectType
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPRebuildSegment(CustomGeometryGroup):
    _name = "SP - Rebuild Segment"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 160, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        object_transform = tree.inputs.matrix("Object Transform")
        meshed_geom = tree.inputs.geometry("Meshed Geom")
        segment = tree.inputs.integer("Segment", 0)
        segment_1 = tree.outputs.geometry("Segment")
        segment_info = tree.outputs.bundle("Segment Info")
        support_surface_info = tree.outputs.bundle("Support Surface Info")
        prepared_wires = tree.outputs.geometry("Prepared Wires")
        point_indices_in_curve = tree.outputs.integer("Point Indices in Curve")
        object_type = tree.outputs.integer("Object Type")

        sp_object_type = SPObjectType(**{"Object Geometry": meshed_geom}).props(width=200.0)
        with g.Frame():
            reroute = g.Reroute(input=sp_object_type.o.type).props(width=19.0)
            compare = g.Compare.integer.equal(reroute, SPObjectTypeID(**{"Object Type": "Curve"}).props(width=200.0)).props(hide=True)
            boolean_math = (g.Compare.integer.equal(reroute, SPObjectTypeID().props(width=200.0)).props(hide=True).o.result | compare).props(width=100.0, hide=True)
        sp_rebuild_patch_control_geom = SPRebuildPatchControlGeom(**{"Object Transform": object_transform, "Meshed Patch": meshed_geom}).props(width=280.06)
        reroute_1 = g.Reroute(input=segment).props(width=19.0)
        with g.Frame("flatpatch and curve"):
            sp_rebuild_contour_control_geom = SPRebuildContourControlGeom(**{"Target meshed Curve": meshed_geom}).props(width=295.62)
            sp_isolate_segment_from_flat_list = SPIsolateSegmentFromFlatList(Wires=sp_rebuild_contour_control_geom, Segment=reroute_1).props(width=227.86)
        with g.Frame("Rebuild segment"):
            reroute_2 = g.Reroute(input=boolean_math).props(width=19.0)
            sp_rebuild_segment_of_bezier_patch_trim_3d_space = SPRebuildSegmentOfBezierPatchTrim3DSpace(**{"Meshed Bezier patch": meshed_geom}, Segment=reroute_1, **{"Grid Info": sp_rebuild_patch_control_geom.o.geom_info}).props(width=335.67)
            (
                reroute_2.o.output.switch.geometry(sp_rebuild_segment_of_bezier_patch_trim_3d_space, sp_isolate_segment_from_flat_list.o.segment).props(width=100.0, hide=True)
                >> segment_1
            )
            (
                reroute_2.o.output.switch.bundle(true=sp_isolate_segment_from_flat_list.o.segment_info).props(width=100.0, hide=True)
                >> segment_info
            )
        (
            reroute_2.o.output.switch.integer(true=sp_isolate_segment_from_flat_list.o.point_indices_in_curve).props(width=100.0)
            >> point_indices_in_curve
        )

        sp_rebuild_patch_control_geom.o.geom_info >> support_surface_info
        sp_rebuild_contour_control_geom >> prepared_wires
        sp_object_type >> object_type

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (460.17, -116.19), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Compare": ("FunctionNodeCompare", (289.36, -99.25), "Frame", (("A", "Reroute", "Output"), ("B", "Group.004", "ID"), )),
            "Compare.001": ("FunctionNodeCompare", (289.68, -136.48), "Frame", (("A", "Reroute", "Output"), ("B", "Group.005", "ID"), )),
            "Frame": ("NodeFrame", (-370.06, 590.29), None, ()),
            "Frame.007": ("NodeFrame", (-522.53, -291.67), None, ()),
            "Frame.010": ("NodeFrame", (-138.71, 63.06), None, ()),
            "Group Input": ("NodeGroupInput", (-1120.75, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1011.16, 34.87), None, (("Object Type", "Group.003", "Type"), ("Point Indices in Curve", "Switch.005", "Output"), ("Prepared Wires", "Group.009", "Prepared Wires"), ("Segment", "Switch.004", "Output"), ("Segment Info", "Switch.006", "Output"), ("Support Surface Info", "Group.007", "Geom Info"), )),
            "Group.003": ("GeometryNodeGroup", (-630.73, 490.48), None, (("Object Geometry", "Group Input", "Meshed Geom"), )),
            "Group.004": ("GeometryNodeGroup", (30.35, -30.11), "Frame", ()),
            "Group.005": ("GeometryNodeGroup", (31.69, -141.23), "Frame", ()),
            "Group.007": ("GeometryNodeGroup", (-655.79, 324.5), None, (("Meshed Patch", "Group Input", "Meshed Geom"), ("Object Transform", "Group Input", "Object Transform"), )),
            "Group.009": ("GeometryNodeGroup", (30.05, -36.21), "Frame.007", (("Target meshed Curve", "Group Input", "Meshed Geom"), )),
            "Group.018": ("GeometryNodeGroup", (30.12, -41.42), "Frame.010", (("Grid Info", "Group.007", "Geom Info"), ("Meshed Bezier patch", "Group Input", "Meshed Geom"), ("Segment", "Reroute.015", "Output"), )),
            "Group.019": ("GeometryNodeGroup", (440.61, -85.04), "Frame.007", (("Segment", "Reroute.015", "Output"), ("Wires", "Group.009", "Prepared Wires"), )),
            "Reroute": ("NodeReroute", (260.26, -132.97), "Frame", (("Input", "Group.003", "Type"), )),
            "Reroute.001": ("NodeReroute", (380.78, -41.06), "Frame.010", (("Input", "Boolean Math", "Boolean"), )),
            "Reroute.015": ("NodeReroute", (-586.11, -71.01), None, (("Input", "Group Input", "Segment"), )),
            "Switch.004": ("GeometryNodeSwitch", (413.7, -119.97), "Frame.010", (("False", "Group.018", "Segment CP"), ("Switch", "Reroute.001", "Output"), ("True", "Group.019", "Segment"), )),
            "Switch.005": ("GeometryNodeSwitch", (573.08, -309.01), None, (("Switch", "Reroute.001", "Output"), ("True", "Group.019", "Point Indices in Curve"), )),
            "Switch.006": ("GeometryNodeSwitch", (416.78, -179.35), "Frame.010", (("Switch", "Reroute.001", "Output"), ("True", "Group.019", "Segment Info"), )),
        }