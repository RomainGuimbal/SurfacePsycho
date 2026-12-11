from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPMeanLengthOfRowColumn(CustomGeometryGroup):
    _name = "SP - Mean length of row/column"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_mean_length_of_row_column", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        row_mean_length = tree.outputs.float("Row mean length")
        column_mean_length = tree.outputs.float("Column mean length")

        reroute = g.Reroute(input=input).props(width=19.0)
        domain_size = g.DomainSize(reroute)
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute})
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": sp_retrieve_grid_size.o.u_count}, Index=g.Index())
        with g.Frame():
            index = g.Index()
            position = g.Position()
            compare = g.Compare.integer.equal(g.Math.floored_modulo(index, sp_retrieve_grid_size.o.u_count), 0)
            switch = compare.o.result.switch.vector(position.o.position - position.o.position.point.at(index.o.index - 1.0), (0.0, 0.0, 0.0))
            accumulate_field = switch.length().point.total(sp_grid_coordinates.o.index_v)
        with g.Frame():
            index_1 = g.Index()
            position_1 = g.Position()
            reroute_1 = g.Reroute(input=sp_retrieve_grid_size.o.u_count).props(width=19.0)
            evaluate_at_index = position_1.o.position.point.at(g.Math.subtract(index_1, reroute_1).o.value % domain_size.o.point_count)
            switch_1 = (index_1 < reroute_1).switch.vector(position_1.o.position - evaluate_at_index, (0.0, 0.0, 0.0))
            accumulate_field_1 = switch_1.length().point.total(sp_grid_coordinates.o.index_u)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute_2, accumulate_field)
        sample_index_1 = g.SampleIndex.point.float(reroute_2, accumulate_field_1)

        sample_index >> row_mean_length
        sample_index_1 >> column_mean_length

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (1165.17, -103.23), "Frame", (("Group ID", "Group.001", "Index V"), ("Value", "Vector Math", "Value"), )),
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (1308.82, -117.84), "Frame.001", (("Group ID", "Group.001", "Index U"), ("Value", "Vector Math.005", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (636.33, -197.0), "Frame", (("A", "Math.001", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (773.86, -30.43), "Frame.001", (("A", "Index.002", "Index"), ("B", "Reroute.001", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-845.56, -584.01), None, (("Geometry", "Reroute", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (442.51, -125.66), "Frame", (("Index", "Math", "Value"), ("Value", "Position.001", "Position"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (614.2, -204.96), "Frame.001", (("Index", "Math.004", "Value"), ("Value", "Position.002", "Position"), )),
            "Frame": ("NodeFrame", (-313.41, 215.47), None, ()),
            "Frame.001": ("NodeFrame", (-419.29, -362.65), None, ()),
            "Group Input": ("NodeGroupInput", (-1258.13, -514.28), None, ()),
            "Group Output": ("NodeGroupOutput", (1393.49, -220.9), None, (("Column mean length", "Sample Index.001", "Value"), ("Row mean length", "Sample Index", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (-685.77, -239.52), None, (("Index", "Index", "Index"), ("U Count", "Group.002", "U Count"), )),
            "Group.002": ("GeometryNodeGroup", (-878.6, -306.48), None, (("Mesh Grid", "Reroute", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-877.01, -452.6), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (30.14, -241.83), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.25, -319.87), "Frame.001", ()),
            "Math": ("ShaderNodeMath", (225.76, -157.69), "Frame", (("Value", "Index.001", "Index"), )),
            "Math.001": ("ShaderNodeMath", (445.2, -288.84), "Frame", (("Value", "Index.001", "Index"), ("Value#1", "Group.002", "U Count"), )),
            "Math.003": ("ShaderNodeMath", (264.34, -296.89), "Frame.001", (("Value", "Index.002", "Index"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.004": ("ShaderNodeMath", (433.44, -320.75), "Frame.001", (("Value", "Math.003", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Position.001": ("GeometryNodeInputPosition", (226.21, -56.91), "Frame", ()),
            "Position.002": ("GeometryNodeInputPosition", (435.5, -226.55), "Frame.001", ()),
            "Reroute": ("NodeReroute", (-958.15, -504.83), None, (("Input", "Group Input", "Input"), )),
            "Reroute.001": ("NodeReroute", (144.73, -390.16), "Frame.001", (("Input", "Group.002", "U Count"), )),
            "Reroute.002": ("NodeReroute", (1081.15, -336.57), None, (("Input", "Reroute", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1171.17, -16.14), None, (("Geometry", "Reroute.002", "Output"), ("Value", "Accumulate Field", "Total"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1173.97, -273.14), None, (("Geometry", "Reroute.002", "Output"), ("Value", "Accumulate Field.001", "Total"), )),
            "Switch": ("GeometryNodeSwitch", (819.8, -77.79), "Frame", (("False", "Vector Math.003", "Vector"), ("Switch", "Compare.001", "Result"), )),
            "Switch.001": ("GeometryNodeSwitch", (974.69, -106.25), "Frame.001", (("False", "Vector Math.004", "Vector"), ("Switch", "Compare.002", "Result"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1001.36, -131.86), "Frame", (("Vector", "Switch", "Output"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (634.36, -30.39), "Frame", (("Vector", "Position.001", "Position"), ("Vector#1", "Evaluate at Index", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (786.69, -210.31), "Frame.001", (("Vector", "Position.002", "Position"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1149.25, -107.16), "Frame.001", (("Vector", "Switch.001", "Output"), )),
        }