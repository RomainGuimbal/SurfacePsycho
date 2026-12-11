from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPNURBSSegmentToBezierSegmentsIntern import SPNURBSSegmentToBezierSegmentsIntern


class SPNURBSSegmentToBezierSegmentsClosure(CustomGeometryGroup):
    _name = "SP - NURBS Segment to Bezier segments [Closure]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 290, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        output_type = tree.inputs.menu("Output Type", "Bezier Chain", optional_label=True, structure_type="SINGLE", force_non_field=True)
        closure = tree.outputs.closure("Closure")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry = closure_zone.outputs.geometry("Geometry")
        sp_nurbs_segment_to_bezier_segments_intern = SPNURBSSegmentToBezierSegmentsIntern(**{"NURBS Segment": segment.output, "Segment Info": segment_info.output}).props(width=355.66)
        menu_switch = g.MenuSwitch.geometry(output_type, {"NURBS Form": sp_nurbs_segment_to_bezier_segments_intern.o.nurbs_form, "Bezier Chain": sp_nurbs_segment_to_bezier_segments_intern.o.bezier_chain})
        separate_bundle = g.SeparateBundle(segment_info.output)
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
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        switch = g.Compare.integer.equal(segment_type.output, 1).o.result.switch.geometry(g.RemoveNamedAttribute(geometry=segment.output, name="Degree").props(width=170.0), menu_switch)
        switch >> geometry.input

        closure_zone.closure >> closure

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Closure Input": ("NodeClosureInput", (-559.1, -124.96), None, ()),
            "Closure Output": ("NodeClosureOutput", (524.11, -56.19), None, (("Geometry", "Switch.009", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (-65.99, 156.96), None, (("A", "Separate Bundle.001", "Segment Type"), )),
            "Group Input": ("NodeGroupInput", (-114.21, -468.92), None, ()),
            "Group Output": ("NodeGroupOutput", (749.1, 0.0), None, (("Closure", "Closure Output", "Closure"), )),
            "Group.007": ("GeometryNodeGroup", (-268.37, -136.12), None, (("NURBS Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (149.31, -131.44), None, (("Bezier Chain", "Group.007", "Bezier Chain"), ("Menu", "Group Input", "Output Type"), ("NURBS Form", "Group.007", "NURBS Form"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (-121.27, -6.2), None, (("Geometry", "Closure Input", "Segment"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-236.42, 104.58), None, (("Bundle", "Closure Input", "Segment Info"), )),
            "Switch.009": ("GeometryNodeSwitch", (354.44, -18.46), None, (("False", "Remove Named Attribute.001", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "Menu Switch", "Output"), )),
        }