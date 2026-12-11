from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTorusCP(CustomGeometryGroup):
    _name = "SP - Torus CP"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 130}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        center = tree.inputs.vector("Center", (0.0, 0.0, 0.0), subtype="TRANSLATION")
        major_radius = tree.inputs.float("Major Radius", 0.5, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        minor_radius = tree.inputs.float("Minor Radius", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        main_axis = tree.inputs.vector("Main Axis", (0.0, 0.0, 1.0), subtype="XYZ")
        origin_axis = tree.inputs.vector("Origin Axis", (1.0, 0.0, 0.0), subtype="XYZ")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame("TODO : use matrix properly"):
            _reroute = g.Reroute().props(width=19.0)
        vector_math = (center + origin_axis.normalize().props(hide=True) * major_radius).props(hide=True)
        vector_math_1 = (vector_math + main_axis.normalize().props(hide=True) * g.Reroute(input=minor_radius).props(width=19.0)).props(hide=True)
        (
            g.MeshLine.end_points(3).props(width=156.37)
            >> g.SetPosition(position=g.IndexSwitch.vector(g.Index(), (center, vector_math, vector_math_1)))
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-321.14, -430.32), None, ()),
            "Group Input": ("NodeGroupInput", (-1466.33, -100.06), None, ()),
            "Group Output": ("NodeGroupOutput", (297.45, 142.32), None, (("Geometry", "Set Position", "Geometry"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (-226.58, -132.9), None, (("0", "Group Input", "Center"), ("1", "Vector Math.002", "Vector"), ("2", "Vector Math", "Vector"), ("Index", "Index.006", "Index"), )),
            "Index.006": ("GeometryNodeInputIndex", (-423.16, -65.64), None, ()),
            "Mesh Line.006": ("GeometryNodeMeshLine", (-244.76, 176.73), None, ()),
            "Reroute": ("NodeReroute", (-1179.54, -494.51), None, (("Input", "Group Input", "Minor Radius"), )),
            "Reroute.001": ("NodeReroute", (35.21, -41.06), "Frame", ()),
            "Set Position": ("GeometryNodeSetPosition", (-31.19, 153.61), None, (("Geometry", "Mesh Line.006", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-564.08, -287.47), None, (("Vector", "Vector Math.002", "Vector"), ("Vector#1", "Vector Math.001", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-884.37, -401.36), None, (("Scale", "Reroute", "Output"), ("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (-725.33, -225.46), None, (("Vector", "Group Input", "Center"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (-898.16, -259.75), None, (("Scale", "Group Input", "Major Radius"), ("Vector", "Vector Math.005", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-1065.98, -445.03), None, (("Vector", "Group Input", "Main Axis"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (-1071.41, -292.52), None, (("Vector", "Group Input", "Origin Axis"), )),
        }