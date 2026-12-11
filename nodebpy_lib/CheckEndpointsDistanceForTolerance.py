from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class CheckEndpointsDistanceForTolerance(CustomGeometryGroup):
    _name = "Check endpoints distance for tolerance"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.check_endpoints_distance_for_tolerance", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.geometry("Input")
        last_index = tree.inputs.integer("Last Index", 0, structure_type="SINGLE", force_non_field=True)
        last_index_1 = tree.inputs.integer("Last Index", 0, structure_type="SINGLE", force_non_field=True)
        tolerance_exponent = tree.inputs.integer("Tolerance Exponent", 0, structure_type="SINGLE", force_non_field=True)
        boolean = tree.outputs.boolean("Boolean")

        with g.Frame("Tolerence"):
            position = g.Position()
            reroute = g.Reroute(input=10.0 ** tolerance_exponent).props(width=19.0)
            reroute_1 = g.Reroute(input=input).props(width=19.0)
            reroute_2 = g.Reroute(input=input_1).props(width=19.0)
            sample_index = g.SampleIndex.point.vector(reroute_1, position).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute_1, position, (last_index - 1).props(hide=True)).props(hide=True)
            sample_index_2 = g.SampleIndex.point.vector(reroute_2, position).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(reroute_2, position, (last_index_1 - 1).props(hide=True)).props(hide=True)
            vector_math = sample_index_2.o.value.distance(sample_index_1).props(hide=True)
            boolean_math = ((sample_index.o.value.distance(sample_index_3).props(hide=True) <= reroute) & (vector_math <= reroute)).props(width=100.0, hide=True)
            boolean_math_1 = ((sample_index.o.value.distance(sample_index_2).props(hide=True) <= reroute) & (sample_index_1.o.value.distance(sample_index_3).props(hide=True) <= reroute)).props(width=100.0, hide=True)
            (boolean_math | boolean_math_1).props(hide=True) >> boolean
        viewer = g.Viewer()
        viewer.items.geometry(input, "Geometry")
        viewer.items.float(vector_math, "Value")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.003": ("FunctionNodeBooleanMath", (783.99, -169.0), "Frame.001", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.003", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (781.94, -496.25), "Frame.001", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (805.92, -337.35), "Frame.001", (("Boolean", "Boolean Math.003", "Boolean"), ("Boolean#1", "Boolean Math.005", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (604.4, -40.02), "Frame.001", (("A", "Vector Math", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.003": ("FunctionNodeCompare", (607.66, -205.63), "Frame.001", (("A", "Vector Math.001", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.004": ("FunctionNodeCompare", (602.35, -367.27), "Frame.001", (("A", "Vector Math.002", "Value"), ("B", "Reroute.001", "Output"), )),
            "Compare.005": ("FunctionNodeCompare", (605.61, -532.88), "Frame.001", (("A", "Vector Math.003", "Value"), ("B", "Reroute.001", "Output"), )),
            "Frame.001": ("NodeFrame", (-399.18, -124.32), None, ()),
            "Group Input": ("NodeGroupInput", (-712.81, -203.82), None, ()),
            "Group Output": ("NodeGroupOutput", (623.19, 0.0), None, (("Boolean", "Boolean Math.006", "Boolean"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (30.16, -310.38), "Frame.001", (("Value", "Group Input", "Last Index#1"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (73.01, -111.57), "Frame.001", (("Value", "Group Input", "Last Index"), )),
            "Math.008": ("ShaderNodeMath", (85.7, -452.85), "Frame.001", (("Value#1", "Group Input", "Tolerance Exponent"), )),
            "Position": ("GeometryNodeInputPosition", (231.87, -155.03), "Frame.001", ()),
            "Reroute.001": ("NodeReroute", (503.26, -486.46), "Frame.001", (("Input", "Math.008", "Value"), )),
            "Reroute.004": ("NodeReroute", (181.37, -50.66), "Frame.001", (("Input", "Group Input", "Input"), )),
            "Reroute.009": ("NodeReroute", (202.53, -271.82), "Frame.001", (("Input", "Group Input", "Input#1"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (242.59, -45.32), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (242.59, -95.02), "Frame.001", (("Geometry", "Reroute.004", "Output"), ("Index", "Integer Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (242.59, -264.33), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (242.59, -311.24), "Frame.001", (("Geometry", "Reroute.009", "Output"), ("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Vector Math": ("ShaderNodeVectorMath", (440.25, -64.62), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (439.37, -282.5), "Frame.001", (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Sample Index.001", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (443.24, -568.39), "Frame.001", (("Vector", "Sample Index", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (437.32, -609.75), "Frame.001", (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.003", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (202.47, -37.68), None, (("Geometry", "Group Input", "Input"), ("Value", "Vector Math.001", "Value"), )),
        }