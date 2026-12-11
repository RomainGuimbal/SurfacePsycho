from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPEvaluateInterpolatedPatchSingleDirection(CustomGeometryGroup):
    _name = "SP - Evaluate Interpolated Patch [Single Direction]"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 310, "node_tool_idname": "geometry.sp_evaluate_interpolated_patch_single_direction_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        sample_grid = tree.inputs.geometry("Sample Grid")
        position = tree.inputs.vector("Position", (0.0, 0.0, 0.0), hide_value=True)
        value = tree.inputs.float("Value", 0.0, hide_value=True)
        interpolation_direction_count = tree.inputs.integer("Interpolation Direction Count", 0, structure_type="SINGLE", force_non_field=True)
        other_direction_count = tree.inputs.integer("Other Direction Count", 4, min_value=0, structure_type="SINGLE", force_non_field=True)
        value_1 = tree.outputs.vector("Value")

        integer_math = ((interpolation_direction_count * other_direction_count).props(hide=True) * interpolation_direction_count).props(width=100.0, hide=True)
        integer_math_1 = (interpolation_direction_count * interpolation_direction_count).props(width=100.0, hide=True)
        points = g.Points(count=integer_math, radius=0.0).props(width=100.0, hide=True)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": interpolation_direction_count})
        sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": integer_math_1})
        integer_math_2 = (sp_grid_coordinates.o.index_u + (interpolation_direction_count * sp_grid_coordinates_1.o.index_v).props(hide=True)).props(hide=True)
        sample_index = g.SampleIndex.point.vector(sample_grid, position, integer_math_2).props(label="Q", hide=True)
        vector_math = sample_index.o.value * g.SampleIndex.point.float(points, value, sp_grid_coordinates_1.o.index_u)
        accumulate_field = vector_math.point.total(sp_grid_coordinates.o.index_v).props(hide_outputs=["Leading", "Trailing"])
        sample_index_1 = g.SampleIndex.point.vector(points, accumulate_field, (interpolation_direction_count * g.Index()).props(hide=True)).props(hide=True)

        sample_index_1 >> value_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (500.0, 200.0), None, (("Group ID", "SP - Grid Coordinates", "Index V"), ("Value", "Vector Math", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-820.0, 240.0), None, ()),
            "Group Output": ("NodeGroupOutput", (840.0, 260.0), None, (("Value", "Sample Index.002", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (320.0, -340.0), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-600.0, -140.0), None, (("Value", "Group Input", "Interpolation Direction Count"), ("Value#1", "Group Input", "Other Direction Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-400.0, -140.0), None, (("Value", "Integer Math", "Value"), ("Value#1", "Group Input", "Interpolation Direction Count"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-580.0, -240.0), None, (("Value", "Group Input", "Interpolation Direction Count"), ("Value#1", "Group Input", "Interpolation Direction Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-220.0, -180.0), None, (("Value", "Group Input", "Interpolation Direction Count"), ("Value#1", "SP - Grid Coordinates.001", "Index V"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-20.0, 0.0), None, (("Value", "SP - Grid Coordinates", "Index U"), ("Value#1", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (500.0, -320.0), None, (("Value", "Group Input", "Interpolation Direction Count"), ("Value#1", "Index", "Index"), )),
            "Points": ("GeometryNodePoints", (-200.0, 160.0), None, (("Count", "Integer Math.001", "Value"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (-220.0, 0.0), None, (("U Count", "Group Input", "Interpolation Direction Count"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (-420.0, -240.0), None, (("U Count", "Integer Math.002", "Value"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (160.0, 200.0), None, (("Geometry", "Group Input", "Sample Grid"), ("Index", "Integer Math.004", "Value"), ("Value", "Group Input", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (160.0, 120.0), None, (("Geometry", "Points", "Points"), ("Index", "SP - Grid Coordinates.001", "Index U"), ("Value", "Group Input", "Value"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (680.0, 240.0), None, (("Geometry", "Points", "Points"), ("Index", "Integer Math.005", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Vector Math": ("ShaderNodeVectorMath", (320.0, 200.0), None, (("Scale", "Sample Index.001", "Value"), ("Vector", "Sample Index", "Value"), )),
        }