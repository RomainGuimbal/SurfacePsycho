from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.OLDCropEllipse import OLDCropEllipse
from nodebpy_lib.SPCropCircle import SPCropCircle
from nodebpy_lib.SPCropCircleArc import SPCropCircleArc
from nodebpy_lib.SPCropEllipse import SPCropEllipse
from nodebpy_lib.SPTrimRangeBezierSegmentIntern import SPTrimRangeBezierSegmentIntern
from nodebpy_lib.SPTrimRangeNURBSSegment import SPTrimRangeNURBSSegment


class SPCropSegment(CustomGeometryGroup):
    _name = "SP - Crop Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_crop_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        knot_name = tree.inputs.string("Knot Name", "Knot")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        segment_info = tree.inputs.bundle("Segment Info")
        output = tree.outputs.geometry("Output")

        sp_crop_ellipse = SPCropEllipse(**{"Curve CP": input, "End 1": end_1, "End 2": end_2}).props(width=304.58)
        _old_crop_ellipse = OLDCropEllipse().props(width=304.58)
        reroute = g.Reroute(input=end_2).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_trim_range_bezier_segment_intern = SPTrimRangeBezierSegmentIntern(Geometry=input, **{"End 1": end_1, "End 2": reroute}, Rational=rational.output).props(width=304.58)
        sp_trim_range_nurbs_segment = SPTrimRangeNURBSSegment(Geometry=input, **{"End 1": end_1, "End 2": reroute}, Clamped=clamped.output, Cyclic=cyclic.output, **{"Knot Name": knot_name, "Multiplicity Name": multiplicity_name, "Auto Knot Method": auto_knot_method}).props(width=304.58)
        (
            g.IndexSwitch.geometry(segment_type.output, (sp_trim_range_bezier_segment_intern, sp_trim_range_nurbs_segment, SPCropCircleArc(Geometry=input, **{"End 1": end_1, "End 2": end_2}).props(width=304.58), SPCropCircle(Geometry=input, **{"End 1": end_1, "End 2": end_2}).props(width=304.58), sp_crop_ellipse, sp_crop_ellipse))
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-600.17, 113.09), None, ()),
            "Group Output": ("NodeGroupOutput", (613.83, 0.0), None, (("Output", "Index Switch.002", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (-84.13, 162.06), None, (("End 1", "Group Input", "End 1"), ("End 2", "Reroute.031", "Output"), ("Geometry", "Group Input", "Input"), ("Rational", "Separate Bundle", "Rational"), )),
            "Group.015": ("GeometryNodeGroup", (-85.31, -25.0), None, (("Auto Knot Method", "Group Input", "Auto Knot Method"), ("Clamped", "Separate Bundle", "Clamped"), ("Cyclic", "Separate Bundle", "Cyclic"), ("End 1", "Group Input", "End 1"), ("End 2", "Reroute.031", "Output"), ("Geometry", "Group Input", "Input"), ("Knot Name", "Group Input", "Knot Name"), ("Multiplicity Name", "Group Input", "Multiplicity Name"), )),
            "Group.016": ("GeometryNodeGroup", (-84.02, -456.41), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), ("Geometry", "Group Input", "Input"), )),
            "Group.017": ("GeometryNodeGroup", (-84.61, -617.19), None, (("Curve CP", "Group Input", "Input"), ("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), )),
            "Group.018": ("GeometryNodeGroup", (-87.38, -297.49), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), ("Geometry", "Group Input", "Input"), )),
            "Group.019": ("GeometryNodeGroup", (-88.6, -793.12), None, ()),
            "Index Switch.002": ("GeometryNodeIndexSwitch", (423.83, 104.56), None, (("0", "Group.008", "Geometry"), ("1", "Group.015", "Geometry"), ("2", "Group.018", "Geometry"), ("3", "Group.016", "Geometry"), ("4", "Group.017", "Curve CP"), ("5", "Group.017", "Curve CP"), ("Index", "Separate Bundle", "Segment Type"), )),
            "Reroute.031": ("NodeReroute", (-124.42, 17.75), None, (("Input", "Group Input", "End 2"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-355.18, 513.92), None, (("Bundle", "Group Input", "Segment Info"), )),
        }