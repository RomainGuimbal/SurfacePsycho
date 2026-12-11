from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSplitNURBSSegment import SPSplitNURBSSegment
from nodebpy_lib.utils.knot_and_param.SPParamterForSequencialTrims import SPParamterForSequencialTrims


class SPTrimRangeNURBSSegment(CustomGeometryGroup):
    _name = "SP - Trim Range NURBS Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_trim_range_nurbs_segment", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        end_1 = tree.inputs.float("End 1", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        end_2 = tree.inputs.float("End 2", 1.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        clamped = tree.inputs.boolean("Clamped", True)
        cyclic = tree.inputs.boolean("Cyclic", False)
        knot_name = tree.inputs.string("Knot Name", "Knot")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "Multiplicity")
        auto_knot_method = tree.inputs.integer("Auto Knot Method", 0, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("skip condition"):
            boolean_math = (g.Compare.float.equal(end_1, 1.0, 0.0).o.result & g.Compare.float.equal(end_2, 1.0, 0.0)).props(width=100.0, hide=True)
        sp_paramter_for_sequencial_trims = SPParamterForSequencialTrims(**{"End 1": end_1, "End 2": end_2}).props(width=260.0)
        reroute = g.Reroute(input=auto_knot_method).props(width=19.0)
        reroute_1 = g.Reroute(input=knot_name).props(width=19.0)
        reroute_2 = g.Reroute(input=multiplicity_name).props(width=19.0)
        reroute_3 = g.Reroute(input=clamped).props(width=19.0)
        reroute_4 = g.Reroute(input=cyclic).props(width=19.0)
        reroute_5 = g.Reroute(input=geometry).props(width=19.0)
        sp_split_nurbs_segment = SPSplitNURBSSegment(**{"NURBS Segment": reroute_5}, Parameter=(1.0 - sp_paramter_for_sequencial_trims.o.factor_1).props(hide=True), Invert=True, **{"Segment Info": SPSegmentInfo(**{"Segment CP": geometry}).props(width=210.0)}, Clamped=reroute_3, Cyclic=reroute_4, **{"Knot Name": reroute_1, "Multiplicity Name": reroute_2, "Auto Knot Method": reroute}).props(width=304.58)
        sp_split_nurbs_segment_1 = SPSplitNURBSSegment(**{"NURBS Segment": sp_split_nurbs_segment.o.segment_1}, Parameter=(1.0 - sp_paramter_for_sequencial_trims.o.factor_2).props(hide=True), **{"Segment Info": SPSegmentInfo(**{"Segment CP": sp_split_nurbs_segment.o.segment_1}).props(width=210.0)}, Clamped=reroute_3, Cyclic=reroute_4, **{"Knot Name": reroute_1, "Multiplicity Name": reroute_2, "Auto Knot Method": reroute}).props(width=304.58)
        switch = boolean_math.switch.geometry(sp_split_nurbs_segment_1.o.segment_1, reroute_5)
        (
            g.Reroute(input=sp_paramter_for_sequencial_trims.o.null_curve).props(width=19.0).o.output.switch.geometry(switch)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(switch, "Output")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (401.2, -178.34), "Frame.002", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Compare": ("FunctionNodeCompare", (206.64, -36.25), "Frame.002", (("A", "Group Input.001", "End 1"), )),
            "Compare.003": ("FunctionNodeCompare", (206.16, -216.35), "Frame.002", (("A", "Group Input.001", "End 2"), )),
            "Frame.002": ("NodeFrame", (1105.94, 279.04), None, ()),
            "Group Input": ("NodeGroupInput", (-275.03, -192.34), None, ()),
            "Group Output": ("NodeGroupOutput", (2134.88, -95.47), None, (("Geometry", "Switch.004", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-21.42, -577.7), None, (("End 1", "Group Input", "End 1"), ("End 2", "Group Input", "End 2"), )),
            "Group.009": ("GeometryNodeGroup", (583.85, -288.43), None, (("Auto Knot Method", "Reroute.008", "Output"), ("Clamped", "Reroute.012", "Output"), ("Cyclic", "Reroute.013", "Output"), ("Knot Name", "Reroute.010", "Output"), ("Multiplicity Name", "Reroute.011", "Output"), ("NURBS Segment", "Reroute.016", "Output"), ("Parameter", "Math.012", "Value"), ("Segment Info", "SP - Segment Info.001", "Segment Info"), )),
            "Group.010": ("GeometryNodeGroup", (1225.86, -288.43), None, (("Auto Knot Method", "Reroute.008", "Output"), ("Clamped", "Reroute.012", "Output"), ("Cyclic", "Reroute.013", "Output"), ("Knot Name", "Reroute.010", "Output"), ("Multiplicity Name", "Reroute.011", "Output"), ("NURBS Segment", "Group.009", "Segment 1"), ("Parameter", "Math.011", "Value"), ("Segment Info", "SP - Segment Info.002", "Segment Info"), )),
            "Math.011": ("ShaderNodeMath", (1001.51, -621.36), None, (("Value#1", "Group.002", "Factor 2"), )),
            "Math.012": ("ShaderNodeMath", (378.23, -437.88), None, (("Value#1", "Group.002", "Factor 1"), )),
            "Reroute.008": ("NodeReroute", (408.1, -583.59), None, (("Input", "Group Input", "Auto Knot Method"), )),
            "Reroute.009": ("NodeReroute", (1563.19, -683.49), None, (("Input", "Group.002", "Null Curve"), )),
            "Reroute.010": ("NodeReroute", (413.77, -543.42), None, (("Input", "Group Input", "Knot Name"), )),
            "Reroute.011": ("NodeReroute", (413.77, -563.81), None, (("Input", "Group Input", "Multiplicity Name"), )),
            "Reroute.012": ("NodeReroute", (413.77, -502.63), None, (("Input", "Group Input", "Clamped"), )),
            "Reroute.013": ("NodeReroute", (413.77, -523.02), None, (("Input", "Group Input", "Cyclic"), )),
            "Reroute.016": ("NodeReroute", (455.2, -230.6), None, (("Input", "Group Input", "Geometry"), )),
            "SP - Segment Info.001": ("GeometryNodeGroup", (194.52, -274.24), None, (("Segment CP", "Group Input", "Geometry"), )),
            "SP - Segment Info.002": ("GeometryNodeGroup", (955.05, -381.15), None, (("Segment CP", "Group.009", "Segment 1"), )),
            "Switch": ("GeometryNodeSwitch", (1739.9, -90.5), None, (("False", "Group.010", "Segment 1"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Reroute.016", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (1947.13, -83.73), None, (("False", "Switch", "Output"), ("Switch", "Reroute.009", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (2135.94, -171.86), None, (("Output", "Switch", "Output"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (30.32, -137.56),
                "parent": "Frame.002",
                "links": [
                    ("End 1", "Compare", "A"),
                    ("End 2", "Compare.003", "A"),
                ],
            },
        ]