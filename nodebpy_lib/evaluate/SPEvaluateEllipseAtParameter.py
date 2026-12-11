from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEvaluateEllipseAtParameter(CustomGeometryGroup):
    _name = "SP - Evaluate Ellipse at Parameter"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_evaluate_ellipse_at_parameter", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        scaled_basis = tree.inputs.matrix("Scaled Basis")
        parameter = tree.inputs.float("Parameter", 0.5, description="Pseudo angle", min_value=-10_000.0, max_value=10_000.0)
        vector = tree.outputs.vector("Vector", subtype="XYZ")

        combine_xyz = g.CombineXYZ(x=parameter.cos().props(hide=True), y=parameter.sin().props(hide=True)).props(hide_inputs=["Z"])
        combine_xyz.o.vector.transform(scaled_basis) >> vector