from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPWireSegmentsPCountsNOLOOPBUTSLOW(CustomGeometryGroup):
    _name = "SP - Wire Segments P Counts (NO LOOP BUT SLOW)"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 290, "node_tool_idname": "geometry.sp_wire_segments_p_counts_no_loop_but_slow_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        segment_index = tree.inputs.integer("Segment index", 0)
        segment_count = tree.inputs.integer("Segment Count", 0, structure_type="SINGLE", force_non_field=True)
        closed = tree.inputs.boolean("Closed", False)
        cp_count = tree.outputs.integer("CP Count")

        integer_math = g.IntegerMath.subtract(g.DomainSize(geometry).o.point_count - segment_count, (~closed).props(hide=True))
        boolean_math = g.NamedAttribute.boolean("Endpoints").o.attribute | g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)
        integer_math_1 = g.IntegerMath.multiply(boolean_math, g.Index())
        capture = g.CaptureAttribute.point(geometry=geometry)
        value = capture.items.integer(integer_math_1, "Value")
        sample_index = (
            capture.o.geometry
            >> g.SortElements.point(sort_weight=integer_math_1)
            >> g.SampleIndex.point.integer(value=value.output, index=g.Index().o.index + integer_math)
        )
        sample_index_1 = g.SampleIndex.edge.integer(geometry, g.AccumulateField.edge.integer(group_id=segment_index).o.total, sample_index)
        (
            (g.Index() >= segment_count).switch.integer(g.IntegerMath(value=sample_index_1, value_001=sample_index_1 > 0))
            >> cp_count
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.003": ("GeometryNodeAccumulateField", (1402.68, 282.25), None, (("Group ID", "Group Input", "Segment index"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (421.53, -141.87), None, (("Boolean", "Named Attribute", "Attribute"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (989.08, -231.12), None, (("Boolean", "Group Input", "Closed"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (866.66, -30.61), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Integer Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1883.28, 108.14), None, (("A", "Sample Index.008", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (237.73, -259.73), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.003": ("FunctionNodeCompare", (2202.07, 9.08), None, (("A", "Index.002", "Index"), ("B", "Group Input", "Segment Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (808.26, -272.7), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (175.5, 160.48), None, ()),
            "Group Output": ("NodeGroupOutput", (2599.14, 21.46), None, (("CP Count", "Switch", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (427.11, -281.39), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (1063.85, -444.01), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (1953.56, -143.04), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (2099.79, 191.18), None, (("Value", "Sample Index.008", "Value"), ("Value#1", "Compare", "Result"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (604.8, -157.15), None, (("Value", "Boolean Math", "Boolean"), ("Value#1", "Index", "Index"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (990.5, -282.55), None, (("Value", "Domain Size", "Point Count"), ("Value#1", "Group Input", "Segment Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (1350.65, -318.7), None, (("Value", "Index.001", "Index"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (1170.7, -290.46), None, (("Value", "Integer Math.002", "Value"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (232.48, -116.07), None, ()),
            "Sample Index.008": ("GeometryNodeSampleIndex", (1665.66, 193.7), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Sample Index.009", "Value"), ("Value", "Accumulate Field.003", "Total"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (1525.05, -129.34), None, (("Geometry", "Sort Elements", "Geometry"), ("Index", "Integer Math.003", "Value"), ("Value", "Capture Attribute", "Value"), )),
            "Sort Elements": ("GeometryNodeSortElements", (1060.56, -17.11), None, (("Geometry", "Capture Attribute", "Geometry"), ("Sort Weight", "Integer Math.001", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (2418.34, 133.85), None, (("False", "Integer Math", "Value"), ("Switch", "Compare.003", "Result"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (72.14, -308.45), None, ()),
        }