from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates
from nodebpy_lib.utils.uv_utils.SPGridUVMap import SPGridUVMap


class SPNotCoonPatchIntern(CustomGeometryGroup):
    _name = "SP - Not Coon Patch [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        grid = tree.inputs.geometry("Grid", description="Points to modify the positions of")
        u_count = tree.inputs.integer("U Count", 0)
        v_count = tree.inputs.integer("V Count", 0)
        grid_1 = tree.outputs.geometry("Grid")

        sp_grid_coordinates = SPGridCoordinates(**{"U Count": u_count})
        integer_math = ((sp_grid_coordinates.o.index_v * u_count).props(hide=True) + (u_count - 1).props(hide=True)).props(hide=True)
        integer_math_1 = (sp_grid_coordinates.o.index_u + (u_count * (v_count - 1).props(hide=True)).props(hide=True)).props(hide=True)
        position = g.Position()
        position_1 = g.Position()
        evaluate_at_index = position_1.o.position.point.at((sp_grid_coordinates.o.index_v * u_count).props(hide=True))
        uv_map = SPGridUVMap(**{"U Count": u_count, "V Count": v_count}).o.uv_map
        mix = g.Mix.vector(uv_map.y, position.o.position.point.at(sp_grid_coordinates.o.index_u), position.o.position.point.at(integer_math_1), clamp_factor=False)
        mix_1 = g.Mix.vector(uv_map.x, evaluate_at_index, position_1.o.position.point.at(integer_math), clamp_factor=False)
        (
            grid
            >> g.SetPosition(selection=g.Compare.integer.not_equal(g.EdgeNeighbors(), 1), position=g.Mix.vector(0.5, mix.o.result_vector, mix_1.o.result_vector, clamp_factor=False).o.result_vector)
            >> grid_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (529.2, -294.34), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (348.74, -339.94), None, ()),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-41.92, 407.06), None, (("Index", "Group", "Index U"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (-41.53, 245.44), None, (("Index", "Integer Math", "Value"), ("Value", "Position", "Position"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (-41.61, 77.51), None, (("Index", "Integer Math.006", "Value"), ("Value", "Position.001", "Position"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (-41.22, -84.12), None, (("Index", "Integer Math.001", "Value"), ("Value", "Position.001", "Position"), )),
            "Group": ("GeometryNodeGroup", (-778.45, 249.01), None, (("U Count", "Group Input", "U Count"), )),
            "Group Input": ("NodeGroupInput", (-1135.37, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1144.06, -193.53), None, (("Grid", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-793.07, 440.81), None, (("U Count", "Group Input", "U Count"), ("V Count", "Group Input", "V Count"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-230.26, 150.95), None, (("Value", "Group", "Index U"), ("Value#1", "Integer Math.004", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-230.26, -177.91), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (-431.92, -209.15), None, (("Value", "Group Input", "U Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-428.55, -166.79), None, (("Value", "Group", "Index V"), ("Value#1", "Group Input", "U Count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-388.76, 123.23), None, (("Value", "Group Input", "U Count"), ("Value#1", "Integer Math.005", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (-546.37, 101.05), None, (("Value", "Group Input", "V Count"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (-230.26, -14.68), None, (("Value", "Group", "Index V"), ("Value#1", "Group Input", "U Count"), )),
            "Mix": ("ShaderNodeMix", (194.36, 409.22), None, (("A#1", "Evaluate at Index", "Value"), ("B#1", "Evaluate at Index.001", "Value"), ("Factor", "Separate XYZ", "Y"), )),
            "Mix.001": ("ShaderNodeMix", (377.79, 281.89), None, (("A#1", "Mix", "Result#1"), ("B#1", "Mix.002", "Result#1"), )),
            "Mix.002": ("ShaderNodeMix", (194.67, 79.66), None, (("A#1", "Evaluate at Index.002", "Value"), ("B#1", "Evaluate at Index.003", "Value"), ("Factor", "Separate XYZ", "X"), )),
            "Position": ("GeometryNodeInputPosition", (-230.26, 220.69), None, ()),
            "Position.001": ("GeometryNodeInputPosition", (-232.37, -83.57), None, ()),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (-633.21, 431.75), None, (("Vector", "Group.001", "UV Map"), )),
            "Set Position": ("GeometryNodeSetPosition", (961.76, -198.94), None, (("Geometry", "Group Input", "Grid"), ("Position", "Mix.001", "Result#1"), ("Selection", "Compare", "Result"), )),
        }