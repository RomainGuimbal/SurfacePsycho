from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.math_utils.SPMeanPlane import SPMeanPlane


class PROTO10(CustomGeometryGroup):
    _name = "PROTO 10"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.proto_010", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.float("Input", 0.0)
        mesh = tree.outputs.geometry("Mesh")
        top = tree.outputs.boolean("Top")

        edge_vertices = g.EdgeVertices()
        reroute = g.Reroute(input=input).props(width=18.0)
        with g.Frame("Interior Bisector"):
            boolean = g.Boolean()
            index = g.Index()
            position = g.Position()
            reroute_1 = g.Reroute(input=input_1).props(width=18.0)
            domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            reroute_2 = g.Reroute(input=SPMeanPlane(Geometry=reroute).props(width=335.46).o.offset).props(width=18.0)
            reroute_3 = g.Reroute(input=g.Vector((0.0, 0.0, 1.0)).o.vector).props(width=18.0)
            vector_math = position.o.position - reroute_3.o.output * (position.o.position - reroute_2).dot(reroute_3)
            vector_math_1 = (vector_math.point.at((index.o.index - 1.0) % domain_size.o.point_count) - vector_math).normalize()
            vector_math_2 = (vector_math.point.at((index.o.index + 1.0) % domain_size.o.point_count) - vector_math).normalize()
            with g.Frame("Invert if not toward interior"):
                vector_math_3 = vector_math_1.cross(vector_math_2)
                switch = (vector_math_3.dot(reroute_3) > 0.0).switch.float(1.0, -1.0)
            with g.Frame("Even length"):
                reroute_4 = g.Reroute(input=reroute_1.o.output).props(width=18.0)
                math_1 = reroute_4.o.output / (vector_math_3.length().atan2(vector_math_1.dot(vector_math_2)) / 2.0).sin()
                switch_1 = g.Reroute(input=boolean.o.boolean).props(width=18.0).o.output.switch.float(reroute_4, math_1)
            vector_math_4 = (vector_math_1 + vector_math_2).normalize() * (switch * switch_1)
            _vector = g.Vector((0.0, 0.0, 0.0))
        reroute_5 = g.Reroute(input=reroute.o.output).props(width=18.0)
        reroute_6 = g.Reroute(input=edge_vertices.o.position_1 - edge_vertices.o.position_2).props(width=18.0)
        evaluate_at_index = reroute_6.o.output.point.at((g.Index().o.index + 1.0) % g.DomainSize(reroute_5).o.point_count)
        _vector_math_5 = g.Mix.vector(0.5, reroute_6.o.output.normalize(), evaluate_at_index.normalize() * -1.0).o.result_vector.normalize()
        extrude_mesh = (
            g.Reroute(input=reroute_5.o.output).props(width=18.0)
            >> g.ExtrudeMesh.edges(offset=vector_math_4.point.evaluate())
        )

        extrude_mesh >> mesh
        extrude_mesh.o.top >> top

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean": ("FunctionNodeInputBool", (1747.5, -991.72), "Frame.007", ()),
            "Compare.008": ("FunctionNodeCompare", (425.75, -43.74), "Frame.008", (("A", "Vector Math.021", "Value"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-61.77, -534.69), None, (("Geometry", "Reroute", "Output"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (169.83, -216.65), "Frame.007", (("Geometry", "Reroute.011", "Output"), )),
            "Edge Vertices": ("GeometryNodeInputMeshEdgeVertices", (300.39, -448.3), None, ()),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (773.06, -509.75), None, (("Index", "Math", "Value"), ("Value", "Reroute.003", "Output"), )),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (1435.72, -375.13), "Frame.007", (("Index", "Math.004", "Value"), ("Value", "Vector Math.018", "Vector"), )),
            "Evaluate at Index.006": ("GeometryNodeFieldAtIndex", (1445.72, -740.35), "Frame.007", (("Index", "Math.008", "Value"), ("Value", "Vector Math.018", "Vector"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (1910.84, -469.89), None, (("Value", "Vector Math.022", "Vector"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (2153.08, -603.84), None, (("Mesh", "Reroute.004", "Output"), ("Offset", "Evaluate on Domain", "Value"), )),
            "Frame.006": ("NodeFrame", (2081.3, -993.8), "Frame.007", ()),
            "Frame.007": ("NodeFrame", (-2056.74, 1020.16), None, ()),
            "Frame.008": ("NodeFrame", (2106.42, -666.98), "Frame.007", ()),
            "Group Input": ("NodeGroupInput", (-2353.08, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2343.08, 0.0), None, (("Mesh", "Extrude Mesh", "Mesh"), ("Top", "Extrude Mesh", "Top"), )),
            "Group.003": ("GeometryNodeGroup", (115.06, -52.1), "Frame.007", (("Geometry", "Reroute.011", "Output"), )),
            "Index.005": ("GeometryNodeInputIndex", (161.06, -650.28), None, ()),
            "Index.007": ("GeometryNodeInputIndex", (30.24, -628.63), "Frame.007", ()),
            "Math": ("ShaderNodeMath", (550.33, -613.42), None, (("Value", "Math.007", "Value"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Math.001": ("ShaderNodeMath", (396.95, -164.02), "Frame.006", (("Value", "Math.012", "Value"), )),
            "Math.004": ("ShaderNodeMath", (576.16, -443.0), "Frame.007", (("Value", "Math.005", "Value"), ("Value#1", "Domain Size.004", "Point Count"), )),
            "Math.005": ("ShaderNodeMath", (400.52, -542.53), "Frame.007", (("Value", "Index.007", "Index"), )),
            "Math.006": ("ShaderNodeMath", (420.33, -738.57), "Frame.007", (("Value", "Index.007", "Index"), )),
            "Math.007": ("ShaderNodeMath", (322.2, -620.81), None, (("Value", "Index.005", "Index"), )),
            "Math.008": ("ShaderNodeMath", (612.25, -770.35), "Frame.007", (("Value", "Math.006", "Value"), ("Value#1", "Domain Size.004", "Point Count"), )),
            "Math.009": ("ShaderNodeMath", (3148.54, -662.08), "Frame.007", (("Value", "Switch.001", "Output"), ("Value#1", "Switch", "Output"), )),
            "Math.010": ("ShaderNodeMath", (791.35, -183.17), "Frame.006", (("Value", "Reroute.007", "Output"), ("Value#1", "Math.011", "Value"), )),
            "Math.011": ("ShaderNodeMath", (573.18, -196.5), "Frame.006", (("Value", "Math.001", "Value"), )),
            "Math.012": ("ShaderNodeMath", (233.96, -151.97), "Frame.006", (("Value", "Vector Math.023", "Value"), ("Value#1", "Vector Math.024", "Value"), )),
            "Mix": ("ShaderNodeMix", (1397.89, -441.59), None, (("A#1", "Vector Math.005", "Vector"), ("B#1", "Vector Math.006", "Vector"), )),
            "Position.004": ("GeometryNodeInputPosition", (604.63, -608.48), "Frame.007", ()),
            "Reroute": ("NodeReroute", (-656.02, -1019.64), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.001": ("NodeReroute", (834.28, -131.78), "Frame.007", (("Input", "Vector", "Vector"), )),
            "Reroute.002": ("NodeReroute", (601.37, -45.09), "Frame.006", (("Input", "Boolean", "Boolean"), )),
            "Reroute.003": ("NodeReroute", (708.37, -488.61), None, (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.004": ("NodeReroute", (990.25, -876.01), None, (("Input", "Reroute", "Output"), )),
            "Reroute.005": ("NodeReroute", (641.87, -255.93), "Frame.007", (("Input", "Group.003", "Offset"), )),
            "Reroute.006": ("NodeReroute", (1963.56, -1152.49), "Frame.007", (("Input", "Group Input", "Input#1"), )),
            "Reroute.007": ("NodeReroute", (604.78, -73.04), "Frame.006", (("Input", "Reroute.006", "Output"), )),
            "Reroute.011": ("NodeReroute", (-2153.08, 732.68), None, (("Input", "Group Input", "Input"), )),
            "Switch": ("GeometryNodeSwitch", (998.09, -103.6), "Frame.006", (("False", "Reroute.007", "Output"), ("Switch", "Reroute.002", "Output"), ("True", "Math.010", "Value"), )),
            "Switch.001": ("GeometryNodeSwitch", (592.41, -40.09), "Frame.008", (("Switch", "Compare.008", "Result"), )),
            "Vector": ("FunctionNodeInputVector", (574.49, -40.31), "Frame.007", ()),
            "Vector Math.002": ("ShaderNodeVectorMath", (539.59, -432.9), None, (("Vector", "Edge Vertices", "Position 1"), ("Vector#1", "Edge Vertices", "Position 2"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (956.03, -511.21), None, (("Vector", "Evaluate at Index.004", "Value"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (960.7, -391.56), None, (("Vector", "Reroute.003", "Output"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (1201.22, -576.55), None, (("Vector", "Vector Math.004", "Vector"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (1583.85, -462.02), None, (("Vector", "Mix", "Result#1"), )),
            "Vector Math.010": ("ShaderNodeVectorMath", (1659.69, -468.75), "Frame.007", (("Vector", "Evaluate at Index.005", "Value"), ("Vector#1", "Vector Math.018", "Vector"), )),
            "Vector Math.011": ("ShaderNodeVectorMath", (1657.33, -606.28), "Frame.007", (("Vector", "Evaluate at Index.006", "Value"), ("Vector#1", "Vector Math.018", "Vector"), )),
            "Vector Math.012": ("ShaderNodeVectorMath", (2002.03, -501.75), "Frame.007", (("Vector", "Vector Math.013", "Vector"), ("Vector#1", "Vector Math.014", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (1834.27, -470.67), "Frame.007", (("Vector", "Vector Math.010", "Vector"), )),
            "Vector Math.014": ("ShaderNodeVectorMath", (1827.33, -591.98), "Frame.007", (("Vector", "Vector Math.011", "Vector"), )),
            "Vector Math.015": ("ShaderNodeVectorMath", (2179.57, -494.85), "Frame.007", (("Vector", "Vector Math.012", "Vector"), )),
            "Vector Math.016": ("ShaderNodeVectorMath", (1149.82, -83.81), "Frame.007", (("Scale", "Vector Math.017", "Value"), ("Vector", "Reroute.001", "Output"), )),
            "Vector Math.017": ("ShaderNodeVectorMath", (986.69, -185.82), "Frame.007", (("Vector", "Vector Math.019", "Vector"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.018": ("ShaderNodeVectorMath", (1262.0, -583.38), "Frame.007", (("Vector", "Position.004", "Position"), ("Vector#1", "Vector Math.016", "Vector"), )),
            "Vector Math.019": ("ShaderNodeVectorMath", (813.85, -298.94), "Frame.007", (("Vector", "Position.004", "Position"), ("Vector#1", "Reroute.005", "Output"), )),
            "Vector Math.020": ("ShaderNodeVectorMath", (30.09, -77.61), "Frame.008", (("Vector", "Vector Math.013", "Vector"), ("Vector#1", "Vector Math.014", "Vector"), )),
            "Vector Math.021": ("ShaderNodeVectorMath", (253.45, -68.45), "Frame.008", (("Vector", "Vector Math.020", "Vector"), ("Vector#1", "Reroute.001", "Output"), )),
            "Vector Math.022": ("ShaderNodeVectorMath", (3318.52, -468.92), "Frame.007", (("Scale", "Math.009", "Value"), ("Vector", "Vector Math.015", "Vector"), )),
            "Vector Math.023": ("ShaderNodeVectorMath", (33.16, -112.43), "Frame.006", (("Vector", "Vector Math.020", "Vector"), )),
            "Vector Math.024": ("ShaderNodeVectorMath", (30.19, -231.9), "Frame.006", (("Vector", "Vector Math.013", "Vector"), ("Vector#1", "Vector Math.014", "Vector"), )),
            "Vector.001": ("FunctionNodeInputVector", (415.77, -218.13), "Frame.007", ()),
        }