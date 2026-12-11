from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEllipseArcInfo import SPEllipseArcInfo
from nodebpy_lib.evaluate.SPEvaluateEllipseAtParameter import SPEvaluateEllipseAtParameter
from nodebpy_lib.utils.SPEllipseParameterOfPoint import SPEllipseParameterOfPoint


class SPReprojectEllipseArcEndsIntern(CustomGeometryGroup):
    _name = "SP - Reproject Ellipse Arc Ends [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_reproject_ellipse_arc_ends", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        cp_1 = tree.outputs.geometry("CP")

        sp_ellipse_arc_info = SPEllipseArcInfo(CP=cp)
        position = g.Position()
        sp_ellipse_parameter_of_point = SPEllipseParameterOfPoint(Vector=g.Position(), **{"Scaled Basis": sp_ellipse_arc_info.o.scaled_basis}).props(width=271.13)
        sp_evaluate_ellipse_at_parameter = SPEvaluateEllipseAtParameter(**{"Scaled Basis": sp_ellipse_arc_info.o.scaled_basis}, Parameter=sp_ellipse_parameter_of_point).props(width=239.5)
        index_switch = g.IndexSwitch.vector(g.Index(), (sp_evaluate_ellipse_at_parameter, position, position, position, sp_evaluate_ellipse_at_parameter))
        set_position = g.SetPosition(geometry=cp, position=index_switch)

        set_position >> cp_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-1044.26, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (671.43, 0.0), None, (("CP", "Set Position", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-174.32, -161.74), None, (("Parameter", "Group.020", "Parameter Angle"), ("Scaled Basis", "Group.005", "Scaled Basis"), )),
            "Group.005": ("GeometryNodeGroup", (-844.26, -185.86), None, (("CP", "Group Input", "CP"), )),
            "Group.020": ("GeometryNodeGroup", (-531.99, -98.71), None, (("Scaled Basis", "Group.005", "Scaled Basis"), ("Vector", "Position.003", "Position"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (296.09, 50.28), None, (("0", "Group.002", "Vector"), ("1", "Position.002", "Position"), ("2", "Position.002", "Position"), ("3", "Position.002", "Position"), ("4", "Group.002", "Vector"), ("Index", "Index.002", "Index"), )),
            "Index.002": ("GeometryNodeInputIndex", (51.62, 2.44), None, ()),
            "Position.002": ("GeometryNodeInputPosition", (92.96, -87.52), None, ()),
            "Position.003": ("GeometryNodeInputPosition", (-731.68, -91.58), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (481.42, 161.74), None, (("Geometry", "Group Input", "CP"), ("Position", "Index Switch.001", "Output"), )),
        }