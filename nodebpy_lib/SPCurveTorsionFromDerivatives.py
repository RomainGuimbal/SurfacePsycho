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

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (429.5, -240.19), "Frame.008", (("A", "Vector Math.026", "Value"), )),
            "Frame.008": ("NodeFrame", (-223.94, 95.33), None, ()),
            "Group Input": ("NodeGroupInput", (-560.87, -180.74), None, ()),
            "Group Output": ("NodeGroupOutput", (642.91, 37.15), None, (("τ", "Switch", "Output"), )),
            "Math.011": ("ShaderNodeMath", (438.28, -69.71), "Frame.008", (("Value", "Vector Math.025", "Value"), ("Value#1", "Vector Math.026", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (430.42, 41.18), None, (("False", "Math.011", "Value"), ("Switch", "Compare", "Result"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (30.0, -107.05), "Frame.008", (("Vector", "Group Input", "Velocity"), ("Vector#1", "Group Input", "Acceleration"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (227.95, -35.99), "Frame.008", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Group Input", "Jerk"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (224.9, -171.9), "Frame.008", (("Vector", "Vector Math.023", "Vector"), ("Vector#1", "Vector Math.023", "Vector"), )),
        }