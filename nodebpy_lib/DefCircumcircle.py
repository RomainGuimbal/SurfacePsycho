from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Len2 import Len2


class DefCircumcircle(CustomGeometryGroup):
    _name = "def. circumcircle"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.def_circumcircle", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        a = tree.inputs.vector("a", (0.0, 0.0, 0.0))
        b = tree.inputs.vector("b", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        c_ = tree.inputs.vector("c", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")
        center = tree.outputs.vector("Center")
        radius = tree.outputs.float("Radius")

        vector_math = (b - a).props(label="ab")
        reroute = g.Reroute(input=Len2(Vector=g.Reroute(input=vector_math).props(width=19.0)).props(width=136.0).o.value).props(width=19.0)
        vector_math_1 = (c_ - a).props(label="ac")
        reroute_1 = g.Reroute(input=vector_math_1).props(width=19.0)
        reroute_2 = g.Reroute(input=vector_math.cross(vector_math_1).props(label="ab X ac")).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        math_1 = (0.5 / Len2(Vector=g.Reroute(input=reroute_3.o.output).props(width=19.0)).props(width=136.0)).props(width=164.19)
        vector_math_2 = reroute_2.o.output.cross(g.Reroute(input=vector_math).props(width=19.0)).props(label="ab X ac  X  ab")
        vector_math_3 = (vector_math_2 * Len2(Vector=reroute_1).props(width=136.0)).props(label="abXac X ab *  len2(ac)", width=162.22)
        vector_math_4 = (reroute_1.o.output.cross(reroute_3).props(label="ac  X   ab X ac ") * g.Reroute(input=reroute.o.output).props(width=19.0)).props(label="ac   X   abXac *  len2(ab)", width=162.22)
        vector_math_5 = (vector_math_3 + vector_math_4) * math_1
        g.Reroute(input=a).props(width=19.0).o.output + vector_math_5 >> center
        vector_math_5.length() >> radius

        geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (448.84, -114.78), None, (("Vector", "Reroute.006", "Output"), )),
            "Group Input.002": ("NodeGroupInput", (-370.29, -34.64), None, ()),
            "Group Output": ("NodeGroupOutput", (1492.05, 170.05), None, (("Center", "Vector Math.009", "Vector"), ("Geometry", "Group Input.001", "Geometry"), ("Radius", "Vector Math.010", "Value"), )),
            "Group.001": ("GeometryNodeGroup", (257.64, 108.38), None, (("Vector", "Reroute.001", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (257.64, -367.46), None, (("Vector", "Reroute.010", "Output"), )),
            "Math": ("ShaderNodeMath", (663.44, -312.85), None, (("Value#1", "Group.002", "Value"), )),
            "Reroute": ("NodeReroute", (1144.34, 117.39), None, (("Input", "Group Input.001", "a"), )),
            "Reroute.001": ("NodeReroute", (-9.22, 21.58), None, (("Input", "Vector Math", "Vector"), )),
            "Reroute.003": ("NodeReroute", (166.11, -28.83), None, (("Input", "Vector Math.003", "Vector"), )),
            "Reroute.004": ("NodeReroute", (-5.52, -157.21), None, (("Input", "Vector Math", "Vector"), )),
            "Reroute.005": ("NodeReroute", (166.11, -333.95), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.006": ("NodeReroute", (204.08, -201.16), None, (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.008": ("NodeReroute", (614.97, 71.82), None, (("Input", "Group.001", "Value"), )),
            "Reroute.009": ("NodeReroute", (614.97, -277.92), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.010": ("NodeReroute", (166.11, -459.09), None, (("Input", "Reroute.005", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-185.76, 21.1), None, (("Vector", "Group Input.002", "b"), ("Vector#1", "Group Input.002", "a"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-185.76, -154.92), None, (("Vector", "Group Input.003", "c"), ("Vector#1", "Group Input.003", "a"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (663.44, -0.81), None, (("Scale", "Group", "Value"), ("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-0.53, 6.95), None, (("Vector", "Vector Math", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (257.64, -44.52), None, (("Vector", "Reroute.003", "Output"), ("Vector#1", "Reroute.004", "Output"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (257.64, -217.94), None, (("Vector", "Reroute.006", "Output"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (663.44, -163.48), None, (("Scale", "Reroute.009", "Output"), ("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (859.77, -42.77), None, (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.006", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (1046.28, -90.21), None, (("Scale", "Math", "Value"), ("Vector", "Vector Math.007", "Vector"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (1244.02, 125.34), None, (("Vector", "Reroute", "Output"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1233.58, -33.72), None, (("Vector", "Vector Math.008", "Vector"), )),
        }

        # Restore the authored extra Group Input instances.
        tree.group_input_splits = [
            {
                "name": "Group Input.001",
                "location": (-370.29, 175.96),
                "parent": None,
                "links": [
                    ("Geometry", "Group Output", "Geometry"),
                    ("a", "Reroute", "Input"),
                ],
            },
            {
                "name": "Group Input.003",
                "location": (-370.29, -200.97),
                "parent": None,
                "links": [
                    ("a", "Vector Math.001", "Vector#1"),
                    ("c", "Vector Math.001", "Vector"),
                ],
            },
        ]