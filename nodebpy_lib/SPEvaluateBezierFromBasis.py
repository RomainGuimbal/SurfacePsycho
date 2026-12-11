from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPEvaluateBezierFromBasis(CustomGeometryGroup):
    _name = "SP - Evaluate Bezier from Basis"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_evaluate_bezier_from_basis", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom = tree.inputs.geometry("Geom")
        size = tree.inputs.integer("Size", 0)
        basis = tree.inputs.float("Basis", 0.0)
        geometry = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=size).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        points = g.Points(count=(reroute_1.o.output * reroute_1).props(width=100.0, hide=True), radius=0.0).props(hide=True)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_2})
        reroute_3 = g.Reroute(input=g.Reroute(input=geom).props(width=19.0).o.output).props(width=19.0)
        vector_math = g.SampleIndex.point.vector(reroute_3, g.Position(), sp_grid_coordinates.o.index_u).o.value * basis
        accumulate_field = vector_math.point.total(g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)).props(hide_outputs=["Leading", "Trailing"])
        sample_index = g.SampleIndex.point.vector(points, accumulate_field, g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output * g.Index())
        set_position = g.SetPosition(geometry=reroute_3, position=sample_index)

        set_position >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (330.56, 42.57), None, (("Group ID", "Reroute.013", "Output"), ("Value", "Vector Math", "Vector"), )),
            "Group Input": ("NodeGroupInput", (-939.61, 33.26), None, ()),
            "Group Output": ("NodeGroupOutput", (1038.64, 335.56), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-217.98, 32.16), None, (("U Count", "Reroute.009", "Output"), )),
            "Index.006": ("GeometryNodeInputIndex", (112.04, -240.48), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (326.87, -122.87), None, (("Value", "Reroute.011", "Output"), ("Value#1", "Index.006", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-414.7, 148.99), None, (("Value", "Reroute", "Output"), ("Value#1", "Reroute", "Output"), )),
            "Points": ("GeometryNodePoints", (-290.67, 149.37), None, (("Count", "Integer Math.001", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (-217.83, 100.45), None, ()),
            "Reroute": ("NodeReroute", (-431.29, 133.54), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.002": ("NodeReroute", (-579.96, 228.07), None, (("Input", "Group Input", "Geom"), )),
            "Reroute.008": ("NodeReroute", (-755.44, -135.24), None, (("Input", "Group Input", "Size"), )),
            "Reroute.009": ("NodeReroute", (-344.11, -136.42), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.011": ("NodeReroute", (-269.17, -209.06), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.012": ("NodeReroute", (-115.98, 228.46), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.013": ("NodeReroute", (7.08, -89.07), None, (("Input", "Group.002", "Index V"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-34.51, 200.15), None, (("Geometry", "Reroute.012", "Output"), ("Index", "Group.002", "Index U"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (559.29, 193.28), None, (("Geometry", "Points", "Points"), ("Index", "Integer Math", "Value"), ("Value", "Accumulate Field", "Total"), )),
            "Set Position": ("GeometryNodeSetPosition", (755.44, 266.61), None, (("Geometry", "Reroute.012", "Output"), ("Position", "Sample Index.002", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (162.66, 44.6), None, (("Scale", "Group Input", "Basis"), ("Vector", "Sample Index.001", "Value"), )),
        }