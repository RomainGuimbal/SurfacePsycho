from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEigenValuesOf2x2Matrix(CustomGeometryGroup):
    _name = "SP - Eigen Values of 2x2 Matrix"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_eigen_values_of_2x2_matrix", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        tree.collapse = True

        a = tree.inputs.float("a", 0.0)
        b = tree.inputs.float("b", 0.0)
        c_ = tree.inputs.float("c", 0.0)
        d = tree.inputs.float("d", 0.0)
        n_1 = tree.outputs.float("λ1")
        n_2 = tree.outputs.float("λ2")

        with g.Frame("Determinant"):
            math_1 = a * d - b * c_
        with g.Frame("Trace/2"):
            mix = g.Mix.float(0.5, a, d)
        math_2 = (mix.o.result_float * mix.o.result_float - math_1).sqrt()
        mix.o.result_float + math_2 >> n_1
        mix.o.result_float - math_2 >> n_2

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-257.82, -107.12), None, ()),
            "Frame.001": ("NodeFrame", (-273.18, 31.85), None, ()),
            "Group Input": ("NodeGroupInput", (-462.46, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (697.41, 34.8), None, (("λ1", "Math", "Value"), ("λ2", "Math.001", "Value"), )),
            "Math": ("ShaderNodeMath", (491.76, 18.17), None, (("Value", "Mix.001", "Result"), ("Value#1", "Math.007", "Value"), )),
            "Math.001": ("ShaderNodeMath", (491.84, -19.56), None, (("Value", "Mix.001", "Result"), ("Value#1", "Math.007", "Value"), )),
            "Math.002": ("ShaderNodeMath", (29.99, -40.07), "Frame", (("Value", "Group Input", "a"), ("Value#1", "Group Input", "d"), )),
            "Math.003": ("ShaderNodeMath", (29.99, -78.66), "Frame", (("Value", "Group Input", "b"), ("Value#1", "Group Input", "c"), )),
            "Math.004": ("ShaderNodeMath", (200.52, -60.44), "Frame", (("Value", "Math.002", "Value"), ("Value#1", "Math.003", "Value"), )),
            "Math.005": ("ShaderNodeMath", (-49.2, -57.96), None, (("Value", "Mix.001", "Result"), ("Value#1", "Mix.001", "Result"), )),
            "Math.006": ("ShaderNodeMath", (113.72, -71.33), None, (("Value", "Math.005", "Value"), ("Value#1", "Math.004", "Value"), )),
            "Math.007": ("ShaderNodeMath", (282.69, -66.99), None, (("Value", "Math.006", "Value"), )),
            "Mix.001": ("ShaderNodeMix", (30.37, -45.25), "Frame.001", (("A", "Group Input", "a"), ("B", "Group Input", "d"), )),
        }