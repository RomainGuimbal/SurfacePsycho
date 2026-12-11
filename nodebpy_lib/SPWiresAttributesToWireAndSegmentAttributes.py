from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPWiresAttributesToWireAndSegmentAttributes(CustomGeometryGroup):
    _name = "SP - Wires Attributes to Wire and Segment Attributes"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 320}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wires_instances = tree.inputs.geometry("Wires Instances", description="The original input geometry with potentially new attributes that are output by the zone")
        is_closed = tree.inputs.boolean("Is Closed", False, description="Attribute on the geometry above")
        segment_count = tree.inputs.integer("Segment Count", 0, description="Attribute on the geometry above")
        unclamped_periodic = tree.inputs.boolean("Unclamped periodic", False, description="Attribute on the geometry above")
        wire_of_segment = tree.inputs.integer("Wire of segment", 0)
        wire_segment_count = tree.outputs.integer("Wire Segment Count")
        clamped = tree.outputs.boolean("Clamped")
        closed_wire = tree.outputs.boolean("Closed Wire")

        reroute = g.Reroute(input=wire_of_segment).props(width=19.0)
        reroute_1 = g.Reroute(input=wires_instances).props(width=19.0)
        sample_index = g.SampleIndex.instance.boolean(reroute_1, g.Reroute(input=is_closed).props(width=19.0), reroute)
        sample_index_1 = g.SampleIndex.instance.integer(reroute_1, g.Reroute(input=segment_count).props(width=19.0), reroute)
        sample_index_2 = g.SampleIndex.instance.boolean(reroute_1, g.Reroute(input=unclamped_periodic).props(width=19.0), reroute)
        with g.Frame("Disabled because cannot diff clamped and uncl.  single seg "):
            _reroute_2 = g.Reroute().props(label="Single unclamped unsupported", width=19.0)
            with g.Frame("Single open segment"):
                boolean_math = ((sample_index_1 <= 1).props(hide=True) & (~sample_index.o.value).props(hide=True)).props(hide=True)
            boolean_math_1 = (sample_index_2.o.value | boolean_math).props(hide=True, mute=True)
        (~boolean_math_1).props(hide=True) >> clamped

        sample_index_1 >> wire_segment_count
        sample_index >> closed_wire

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (30.36, -78.55), "Frame", (("Boolean", "Sample Index.003", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (669.46, -16.88), None, (("Boolean", "Boolean Math.005", "Boolean"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (201.25, -57.64), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (466.35, -39.94), "Frame.001", (("Boolean", "Sample Index.005", "Value"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (32.33, -40.24), "Frame", (("A", "Sample Index.004", "Value"), )),
            "Frame": ("NodeFrame", (30.18, -61.41), "Frame.001", ()),
            "Frame.001": ("NodeFrame", (3.71, 22.59), None, ()),
            "Group Input": ("NodeGroupInput", (-559.66, 56.29), None, ()),
            "Group Output": ("NodeGroupOutput", (880.78, 23.28), None, (("Clamped", "Boolean Math.002", "Boolean"), ("Closed Wire", "Sample Index.003", "Value"), ("Wire Segment Count", "Sample Index.004", "Value"), )),
            "Reroute.001": ("NodeReroute", (534.75, -97.91), "Frame.001", ()),
            "Reroute.016": ("NodeReroute", (-296.32, -113.04), None, (("Input", "Group Input", "Wire of segment"), )),
            "Reroute.024": ("NodeReroute", (-291.85, -31.56), None, (("Input", "Group Input", "Unclamped periodic"), )),
            "Reroute.027": ("NodeReroute", (-291.85, 41.56), None, (("Input", "Group Input", "Wires Instances"), )),
            "Reroute.028": ("NodeReroute", (-291.85, -7.19), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.029": ("NodeReroute", (-291.85, 17.19), None, (("Input", "Group Input", "Is Closed"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (-193.4, -219.99), None, (("Geometry", "Reroute.027", "Output"), ("Index", "Reroute.016", "Output"), ("Value", "Reroute.029", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (-199.82, 254.97), None, (("Geometry", "Reroute.027", "Output"), ("Index", "Reroute.016", "Output"), ("Value", "Reroute.028", "Output"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-194.49, 8.79), None, (("Geometry", "Reroute.027", "Output"), ("Index", "Reroute.016", "Output"), ("Value", "Reroute.024", "Output"), )),
        }