from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCurveTorsionFromDerivatives(CustomGeometryGroup):
    _name = "SP - Curve Torsion from Derivatives"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 230, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        velocity = tree.inputs.vector("Velocity", (0.0, 0.0, 0.0))
        acceleration = tree.inputs.vector("Acceleration", (0.0, 0.0, 0.0))
        jerk = tree.inputs.vector("Jerk", (0.0, 0.0, 0.0))
        node = tree.outputs.float("τ")

        with g.Frame("torsion"):
            vector_math = velocity.cross(acceleration)
            vector_math_1 = vector_math.dot(vector_math)
            compare = g.Compare.float.equal(vector_math_1, 0.0, 0.00001)
            math_1 = vector_math.dot(jerk) / vector_math_1
        compare.o.result.switch.float(math_1) >> node