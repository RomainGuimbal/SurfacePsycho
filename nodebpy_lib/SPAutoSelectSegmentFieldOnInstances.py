from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPAutoSelectSegmentFieldOnInstances(CustomGeometryGroup):
    _name = "SP - Auto Select Segment [Field on instances]"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 280, "node_tool_idname": "geometry.sp_auto_select_segment_field_on_instances_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        manual_index = tree.inputs.integer("Manual Index", 0, structure_type="SINGLE", force_non_field=True)
        target_geometry = tree.inputs.geometry("Target Geometry")
        support = tree.inputs.geometry("Support")
        sample_position = tree.inputs.vector("Sample Position", (0.0, 0.0, 0.0), hide_value=True, default_input="POSITION")
        segment_index = tree.outputs.integer("Segment Index")
        distance = tree.outputs.float("Distance")

        index = g.Index()
        reroute = g.Reroute(input=support).props(width=19.0)
        reroute_1 = g.Reroute(input=target_geometry).props(width=19.0)
        sample_index = g.SampleIndex.instance.integer(reroute, g.SampleNearest.edge(reroute_1, sample_position), index)
        sample_index_1 = g.SampleIndex.edge.integer(reroute_1, g.NamedAttribute.integer("segment_id").o.attribute, sample_index)
        auto.switch.integer(manual_index, sample_index_1) >> segment_index
        vector_math = sample_position.distance(g.SampleIndex.edge.vector(reroute_1, g.Position(), sample_index))
        sample_index_2 = g.SampleIndex.instance.float(reroute, vector_math, index)

        sample_index_2 >> distance

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-625.04, 186.55), None, ()),
            "Group Output": ("NodeGroupOutput", (798.3, 181.34), None, (("Distance", "Sample Index.007", "Value"), ("Segment Index", "Switch.010", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-344.63, -197.4), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-118.6, -159.88), None, ()),
            "Position": ("GeometryNodeInputPosition", (-125.47, -292.83), None, ()),
            "Reroute": ("NodeReroute", (-353.79, -163.24), None, (("Input", "Group Input", "Support"), )),
            "Reroute.011": ("NodeReroute", (-339.51, -63.23), None, (("Input", "Group Input", "Target Geometry"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (93.96, 71.58), None, (("Geometry", "Reroute.011", "Output"), ("Index", "Sample Index.005", "Value"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-116.96, 60.41), None, (("Geometry", "Reroute", "Output"), ("Index", "Index", "Index"), ("Value", "Sample Nearest", "Index"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (93.12, -141.48), None, (("Geometry", "Reroute.011", "Output"), ("Index", "Sample Index.005", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (508.76, -43.72), None, (("Geometry", "Reroute", "Output"), ("Index", "Index", "Index"), ("Value", "Vector Math", "Value"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (-311.59, 74.55), None, (("Geometry", "Reroute.011", "Output"), ("Sample Position", "Group Input", "Sample Position"), )),
            "Switch.010": ("GeometryNodeSwitch", (328.64, 259.2), None, (("False", "Group Input", "Manual Index"), ("Switch", "Group Input", "Auto"), ("True", "Sample Index.004", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (309.76, -72.22), None, (("Vector", "Group Input", "Sample Position"), ("Vector#1", "Sample Index.006", "Value"), )),
        }