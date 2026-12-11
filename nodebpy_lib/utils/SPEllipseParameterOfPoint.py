from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEllipseParameterOfPoint(CustomGeometryGroup):
    _name = "SP - Ellipse Parameter of Point"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_ellipse_parameter_of_point", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        vector = tree.inputs.vector("Vector", (0.0, 0.0, 0.0), subtype="XYZ")
        scaled_basis = tree.inputs.matrix("Scaled Basis")
        parameter_angle = tree.outputs.float("Parameter Angle", subtype="ANGLE")

        _reroute = g.Reroute().props(label="Pseudo angle, between -pi and pi", width=19.0)
        vector_1 = vector.transform(scaled_basis.invert())
        vector_1.y.atan2(vector_1.x) >> parameter_angle