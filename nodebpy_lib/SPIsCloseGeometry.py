from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPIsCloseGeometry(CustomGeometryGroup):
    _name = "SP - Is Close Geometry"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_is_close_geometry", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.geometry("Target")
        max_distance = tree.inputs.float("Max Distance", 0.01, min_value=-10_000.0, max_value=10_000.0)
        result = tree.outputs.boolean("Result")

        position = g.Position()
        vector_math = g.SampleIndex.point.vector(target, position, g.SampleNearest.point(target, position)).o.value.distance(position)
        (
            geometry
            >> g.SampleIndex.point.boolean(value=vector_math < max_distance, index=g.Index())
            >> result
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.001": ("FunctionNodeCompare", (305.46, -104.52), None, (("A", "Vector Math", "Value"), ("B", "Group Input", "Max Distance"), )),
            "Group Input": ("NodeGroupInput", (-531.21, -8.33), None, ()),
            "Group Output": ("NodeGroupOutput", (680.36, 19.83), None, (("Result", "Sample Index", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (297.84, -267.76), None, ()),
            "Position": ("GeometryNodeInputPosition", (-470.22, -332.88), None, ()),
            "Sample Index": ("GeometryNodeSampleIndex", (471.24, 70.99), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Index", "Index"), ("Value", "Compare.001", "Result"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (-84.16, -76.29), None, (("Geometry", "Group Input", "Target"), ("Index", "Sample Nearest.003", "Index"), ("Value", "Position", "Position"), )),
            "Sample Nearest.003": ("GeometryNodeSampleNearest", (-296.18, -175.83), None, (("Geometry", "Group Input", "Target"), ("Sample Position", "Position", "Position"), )),
            "Vector Math": ("ShaderNodeVectorMath", (108.07, -171.41), None, (("Vector", "Sample Index.002", "Value"), ("Vector#1", "Position", "Position"), )),
        }