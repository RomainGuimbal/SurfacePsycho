from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSegmentIdOnMeshed(CustomGeometryGroup):
    _name = "SP - Segment id on meshed"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_segment_id_on_meshed", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        mesh = tree.inputs.geometry("Mesh")
        wire_attribute_support = tree.inputs.geometry("Wire Attribute Support")
        segment_count_per_wire = tree.inputs.integer("Segment Count per Wire", 0)
        mesh_1 = tree.outputs.geometry("Mesh")

        sample_index = g.SampleIndex.point.integer(wire_attribute_support, segment_count_per_wire.point.trailing(), g.Index())
        integer_math = g.NamedAttribute.integer("segment_id").o.attribute + sample_index.o.value.edge.at(g.NamedAttribute.integer("wire_id").o.attribute)
        (
            (mesh >> g.StoreNamedAttribute.edge.integer(name="segment_id", value=integer_math)).props(width=140.0)
            >> mesh_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (-440.6, -75.09), None, (("Value", "Group Input", "Segment Count per Wire"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (112.4, -65.46), None, (("Index", "Named Attribute.001", "Attribute"), ("Value", "Sample Index.014", "Value"), )),
            "Group Input": ("NodeGroupInput", (-731.83, 171.2), None, ()),
            "Group Output": ("NodeGroupOutput", (691.35, 138.86), None, (("Mesh", "Store Named Attribute.001", "Geometry"), )),
            "Index.006": ("GeometryNodeInputIndex", (-447.76, -283.58), None, ()),
            "Integer Math.004": ("FunctionNodeIntegerMath", (296.04, 33.54), None, (("Value", "Named Attribute", "Attribute"), ("Value#1", "Evaluate at Index", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (113.77, 74.99), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-116.69, -241.97), None, ()),
            "Sample Index.014": ("GeometryNodeSampleIndex", (-118.37, -31.08), None, (("Geometry", "Group Input", "Wire Attribute Support"), ("Index", "Index.006", "Index"), ("Value", "Accumulate Field.001", "Trailing"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (489.19, 186.12), None, (("Geometry", "Group Input", "Mesh"), ("Value", "Integer Math.004", "Value"), )),
        }