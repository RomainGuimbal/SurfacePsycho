from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPMeanPlane import SPMeanPlane


class SPInsetIsh(CustomGeometryGroup):
    _name = "SP - Inset-ish"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.insetish", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.float("Input", 0.0)
        even = tree.inputs.boolean("Even", True)
        mesh = tree.outputs.geometry("Mesh")
        offset = tree.outputs.vector("Offset")

        domain_size = g.DomainSize(input).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        sp_mean_plane = SPMeanPlane(Geometry=input).props(width=335.46)
        index = g.Index()
        position = g.Position()
        reroute = g.Reroute(input=sp_mean_plane.o.normal).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        vector_math = position.o.position - reroute.o.output * (position.o.position - sp_mean_plane.o.offset).dot(reroute)
        vector_math_1 = (vector_math.point.at((index.o.index - 1.0) % domain_size.o.point_count) - vector_math).props(label="edge1")
        reroute_2 = g.Reroute(input=vector_math_1).props(width=19.0)
        vector_math_2 = (vector_math.point.at((index.o.index + 1.0) % domain_size.o.point_count) - vector_math).props(label="edge2")
        reroute_3 = g.Reroute(input=vector_math_2).props(width=19.0)
        vector_math_3 = vector_math_1.normalize()
        vector_math_4 = vector_math_2.normalize()
        vector_math_5 = vector_math_3 + vector_math_4
        with g.Frame("Unclosed Case"):
            with g.Frame("Wrong"):
                math_1 = g.Compare.integer.not_equal(g.Index(), 0).o.result * 2.0
            vector_math_6 = vector_math_1 + vector_math_2
            with g.Frame("FAILS WITH ORIENT/3D"):
                combine_xyz = g.CombineXYZ(x=vector_math_6.y, y=vector_math_6.x - math_1)
            compare = g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1)
            switch = compare.o.result.switch.vector(vector_math_5, combine_xyz)
        vector_math_7 = reroute_2.o.output.cross(reroute_3)
        with g.Frame("Invert if not toward interior"):
            switch_1 = (vector_math_7.dot(reroute_1) > 0.0).switch.float(1.0, -1.0)
        boolean_math = (even & (~compare.o.result).props(hide=True)).props(hide=True)
        with g.Frame("Even length"):
            reroute_4 = g.Reroute(input=input_1).props(width=19.0)
            math_2 = reroute_4.o.output / (vector_math_7.length().atan2(reroute_2.o.output.dot(reroute_3)) / 2.0).sin()
            switch_2 = boolean_math.switch.float(reroute_4, math_2)
        switch_3 = g.Compare.float.equal(vector_math_3.dot(vector_math_4), -1.0, 0.000001).o.result.switch.vector(switch * switch_1, vector_math_3.cross(reroute_1))
        vector_math_8 = switch_3.normalize() * switch_2
        (
            g.Reroute(input=input).props(width=19.0)
            >> g.SetPosition(offset=vector_math_8)
            >> mesh
        )

        vector_math_8 >> offset

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (3219.23, -957.91), "Frame.005", (("Boolean", "Group Input", "Even"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (3031.37, -989.97), "Frame.005", (("Boolean", "Compare.002", "Result"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (402.12, -41.12), "Frame.001", (("X", "Separate XYZ", "Y"), ("Y", "Math.001", "Value"), )),
            "Compare": ("FunctionNodeCompare", (3347.57, -240.65), "Frame.005", (("A", "Vector Math.032", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (768.92, -85.78), "Frame", (("A", "Vertex Neighbors.001", "Vertex Count"), )),
            "Compare.003": ("FunctionNodeCompare", (214.12, -47.21), "Frame.002", (("A", "Index", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (202.45, -39.58), "Frame.009", (("A", "Vector Math.028", "Value"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (140.09, -264.17), "Frame.005", (("Geometry", "Group Input", "Input"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (1262.31, -357.64), "Frame.005", (("Index", "Math.014", "Value"), ("Value", "Vector Math.025", "Vector"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (1261.34, -707.9), "Frame.005", (("Index", "Math.015", "Value"), ("Value", "Vector Math.025", "Vector"), )),
            "Frame": ("NodeFrame", (-641.65, 431.54), None, ()),
            "Frame.001": ("NodeFrame", (404.47, -268.45), "Frame", ()),
            "Frame.002": ("NodeFrame", (30.18, -36.04), "Frame", ()),
            "Frame.004": ("NodeFrame", (2347.41, -1037.47), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-2230.94, -161.96), None, ()),
            "Frame.009": ("NodeFrame", (2419.94, -526.76), "Frame.005", ()),
            "Group Input": ("NodeGroupInput", (-2532.84, -67.99), None, ()),
            "Group Output": ("NodeGroupOutput", (2727.87, -185.46), None, (("Mesh", "Set Position", "Geometry"), ("Offset", "Vector Math.029", "Vector"), )),
            "Group.005": ("GeometryNodeGroup", (161.9, -36.0), "Frame.005", (("Geometry", "Group Input", "Input"), )),
            "Index": ("GeometryNodeInputIndex", (30.14, -115.96), "Frame.002", ()),
            "Index.006": ("GeometryNodeInputIndex", (30.06, -700.47), "Frame.005", ()),
            "Math": ("ShaderNodeMath", (433.66, -145.34), "Frame.004", (("Value", "Math.018", "Value"), )),
            "Math.001": ("ShaderNodeMath", (221.89, -36.67), "Frame.001", (("Value", "Separate XYZ", "X"), ("Value#1", "Math.002", "Value"), )),
            "Math.002": ("ShaderNodeMath", (370.56, -35.96), "Frame.002", (("Value", "Compare.003", "Result"), )),
            "Math.007": ("ShaderNodeMath", (227.1, -525.03), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.013": ("ShaderNodeMath", (224.99, -761.95), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.014": ("ShaderNodeMath", (402.75, -425.51), "Frame.005", (("Value", "Math.007", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.015": ("ShaderNodeMath", (423.88, -764.82), "Frame.005", (("Value", "Math.013", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.016": ("ShaderNodeMath", (749.34, -145.34), "Frame.004", (("Value", "Reroute.004", "Output"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (591.5, -145.34), "Frame.004", (("Value", "Math", "Value"), )),
            "Math.018": ("ShaderNodeMath", (275.83, -145.34), "Frame.004", (("Value", "Vector Math.030", "Value"), ("Value#1", "Vector Math.031", "Value"), )),
            "Position.002": ("GeometryNodeInputPosition", (431.21, -590.98), "Frame.005", ()),
            "Reroute": ("NodeReroute", (1920.23, -124.68), None, (("Input", "Group Input", "Input"), )),
            "Reroute.004": ("NodeReroute", (604.7, -41.06), "Frame.004", (("Input", "Group Input", "Input#1"), )),
            "Reroute.008": ("NodeReroute", (656.89, -89.13), "Frame.005", (("Input", "Group.005", "Normal"), )),
            "Reroute.012": ("NodeReroute", (2285.03, -753.78), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.017": ("NodeReroute", (1878.31, -1264.84), "Frame.005", (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.018": ("NodeReroute", (1859.21, -1289.78), "Frame.005", (("Input", "Vector Math.002", "Vector"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (30.26, -35.97), "Frame.001", (("Vector", "Vector Math.007", "Vector"), )),
            "Set Position": ("GeometryNodeSetPosition", (2323.07, -211.21), None, (("Geometry", "Reroute", "Output"), ("Offset", "Vector Math.029", "Vector"), )),
            "Switch.002": ("GeometryNodeSwitch", (369.11, -35.93), "Frame.009", (("Switch", "Compare.004", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (998.01, -71.62), "Frame.004", (("False", "Reroute.004", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Math.016", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (3584.61, -446.6), "Frame.005", (("False", "Vector Math.034", "Vector"), ("Switch", "Compare", "Result"), ("True", "Vector Math.033", "Vector"), )),
            "Switch.005": ("GeometryNodeSwitch", (1236.44, -283.01), "Frame", (("False", "Vector Math.003", "Vector"), ("Switch", "Compare.002", "Result"), ("True", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1486.27, -451.25), "Frame.005", (("Vector", "Evaluate at Index.004", "Value"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1483.91, -588.79), "Frame.005", (("Vector", "Evaluate at Index.007", "Value"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1849.4, -474.12), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1664.8, -458.7), "Frame.005", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1653.92, -574.48), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (3748.43, -453.82), "Frame.005", (("Vector", "Switch.004", "Output"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (248.64, -325.64), "Frame", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (976.4, -66.32), "Frame.005", (("Scale", "Vector Math.009", "Value"), ("Vector", "Reroute.008", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (813.28, -168.32), "Frame.005", (("Vector", "Vector Math.026", "Vector"), ("Vector#1", "Reroute.008", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (1064.67, -580.84), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (640.43, -281.44), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Group.005", "Offset"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (2018.53, -1085.51), "Frame.005", (("Vector", "Reroute.017", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (30.15, -64.29), "Frame.009", (("Vector", "Vector Math.027", "Vector"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (3919.05, -458.04), "Frame.005", (("Scale", "Switch.003", "Output"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (33.09, -80.45), "Frame.004", (("Vector", "Vector Math.027", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (30.11, -199.92), "Frame.004", (("Vector", "Reroute.017", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (3182.42, -269.36), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (2585.01, -787.65), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (3341.02, -438.73), "Frame.005", (("Scale", "Switch.002", "Output"), ("Vector", "Switch.005", "Output"), )),
            "Vertex Neighbors.001": ("GeometryNodeInputMeshVertexNeighbors", (593.61, -145.88), "Frame", ()),
        }