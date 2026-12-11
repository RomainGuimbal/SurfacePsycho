from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.MergeInvalidQuads import MergeInvalidQuads
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class Insetish(CustomGeometryGroup):
    _name = "Insetish"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.insetish", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        input = tree.inputs.geometry("Input")
        input_1 = tree.inputs.float("Input", 0.0)
        mesh = tree.outputs.geometry("Mesh")
        top = tree.outputs.boolean("Top")

        with g.Frame("Inward"):
            domain_size = g.DomainSize(input).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            index = g.Index()
            sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=g.MeshToCurve(input)).props(width=335.46)
            position = g.Position()
            reroute = g.Reroute(input=sp_mean_plane_of_curve.o.normal).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            vector_math = position.o.position - reroute.o.output * (position.o.position - sp_mean_plane_of_curve.o.offset).dot(reroute)
            vector_math_1 = (vector_math.point.at((index.o.index - 1.0) % domain_size.o.point_count) - vector_math).props(label="edge1")
            reroute_2 = g.Reroute(input=g.Reroute(input=vector_math_1).props(width=19.0).o.output).props(width=19.0)
            vector_math_2 = (vector_math.point.at((index.o.index + 1.0) % domain_size.o.point_count) - vector_math).props(label="edge2")
            reroute_3 = g.Reroute(input=g.Reroute(input=vector_math_2).props(width=19.0).o.output).props(width=19.0)
            vector_math_3 = vector_math_1.normalize()
            vector_math_4 = vector_math_2.normalize()
            vector_math_5 = reroute_2.o.output.cross(reroute_3)
            with g.Frame("Even length"):
                reroute_4 = g.Reroute(input=input_1).props(width=19.0)
                math_1 = reroute_4.o.output / (vector_math_5.length().atan2(reroute_2.o.output.dot(reroute_3)) / 2.0).sin()
                switch = g.Switch.float(True, reroute_4, math_1)
            with g.Frame("Invert if not toward interior"):
                switch_1 = (vector_math_5.dot(reroute_1) > 0.0).switch.float(1.0, -1.0)
            switch_2 = g.Compare.float.equal(vector_math_3.dot(vector_math_4), -1.0, 0.000001).o.result.switch.vector((vector_math_3 + vector_math_4) * switch_1, vector_math_3.cross(reroute_1))
            vector_math_6 = switch_2.normalize() * switch
        extrude_mesh = g.ExtrudeMesh.edges(input, offset=vector_math_6.point.evaluate())
        (
            MergeInvalidQuads(Geometry=extrude_mesh, **{"Top Faces": True, "Wire edges": extrude_mesh.o.top}).props(width=198.19)
            >> mesh
        )
        viewer = g.Viewer()
        viewer.items.geometry(input, "Input")
        viewer.items.boolean(extrude_mesh.o.top & extrude_mesh.o.side, "Value")

        extrude_mesh.o.top >> top

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (2304.23, -270.71), None, (("Boolean", "Extrude Mesh", "Top"), ("Boolean#1", "Extrude Mesh", "Side"), )),
            "Compare": ("FunctionNodeCompare", (3285.18, -253.0), "Frame.005", (("A", "Vector Math.032", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (202.45, -39.58), "Frame.009", (("A", "Vector Math.028", "Value"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (140.09, -347.17), "Frame.005", (("Geometry", "Group Input", "Input"), )),
            "Evaluate at Index.004": ("GeometryNodeFieldAtIndex", (1262.31, -440.64), "Frame.005", (("Index", "Math.014", "Value"), ("Value", "Vector Math.025", "Vector"), )),
            "Evaluate at Index.007": ("GeometryNodeFieldAtIndex", (1261.34, -790.9), "Frame.005", (("Index", "Math.015", "Value"), ("Value", "Vector Math.025", "Vector"), )),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (1903.45, -254.54), None, (("Value", "Vector Math.029", "Vector"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (2100.98, 2.56), None, (("Mesh", "Group Input", "Input"), ("Offset", "Evaluate on Domain", "Value"), )),
            "Frame.004": ("NodeFrame", (2347.41, -1120.47), "Frame.005", ()),
            "Frame.005": ("NodeFrame", (-2230.94, -78.96), None, ()),
            "Frame.009": ("NodeFrame", (2419.94, -609.76), "Frame.005", ()),
            "Group": ("GeometryNodeGroup", (2357.34, -93.35), None, (("Geometry", "Extrude Mesh", "Mesh"), ("Wire edges", "Extrude Mesh", "Top"), )),
            "Group Input": ("NodeGroupInput", (-2532.84, -67.99), None, ()),
            "Group Output": ("NodeGroupOutput", (2732.05, 6.67), None, (("Mesh", "Group", "Geometry"), ("Top", "Extrude Mesh", "Top"), )),
            "Group.005": ("GeometryNodeGroup", (198.57, -56.28), "Frame.005", (("Geometry", "Mesh to Curve", "Curve"), )),
            "Index.006": ("GeometryNodeInputIndex", (30.06, -783.47), "Frame.005", ()),
            "Math": ("ShaderNodeMath", (433.66, -145.34), "Frame.004", (("Value", "Math.018", "Value"), )),
            "Math.007": ("ShaderNodeMath", (227.1, -608.03), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.013": ("ShaderNodeMath", (224.99, -844.95), "Frame.005", (("Value", "Index.006", "Index"), )),
            "Math.014": ("ShaderNodeMath", (402.75, -508.51), "Frame.005", (("Value", "Math.007", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.015": ("ShaderNodeMath", (423.88, -847.82), "Frame.005", (("Value", "Math.013", "Value"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Math.016": ("ShaderNodeMath", (749.34, -145.34), "Frame.004", (("Value", "Reroute.004", "Output"), ("Value#1", "Math.017", "Value"), )),
            "Math.017": ("ShaderNodeMath", (591.5, -145.34), "Frame.004", (("Value", "Math", "Value"), )),
            "Math.018": ("ShaderNodeMath", (275.83, -145.34), "Frame.004", (("Value", "Vector Math.030", "Value"), ("Value#1", "Vector Math.031", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (45.44, -56.82), "Frame.005", (("Mesh", "Group Input", "Input"), )),
            "Position.002": ("GeometryNodeInputPosition", (431.21, -673.98), "Frame.005", ()),
            "Reroute.004": ("NodeReroute", (604.7, -41.06), "Frame.004", (("Input", "Group Input", "Input#1"), )),
            "Reroute.008": ("NodeReroute", (656.89, -172.13), "Frame.005", (("Input", "Group.005", "Normal"), )),
            "Reroute.012": ("NodeReroute", (2285.03, -836.78), "Frame.005", (("Input", "Reroute.008", "Output"), )),
            "Reroute.015": ("NodeReroute", (1676.45, -1131.43), "Frame.005", (("Input", "Vector Math.002", "Vector"), )),
            "Reroute.016": ("NodeReroute", (1700.9, -1112.93), "Frame.005", (("Input", "Vector Math.001", "Vector"), )),
            "Reroute.017": ("NodeReroute", (1878.31, -1347.84), "Frame.005", (("Input", "Reroute.016", "Output"), )),
            "Reroute.018": ("NodeReroute", (1859.21, -1372.78), "Frame.005", (("Input", "Reroute.015", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (369.11, -35.93), "Frame.009", (("Switch", "Compare.004", "Result"), )),
            "Switch.003": ("GeometryNodeSwitch", (998.01, -71.62), "Frame.004", (("False", "Reroute.004", "Output"), ("True", "Math.016", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (3584.61, -529.6), "Frame.005", (("False", "Vector Math.034", "Vector"), ("Switch", "Compare", "Result"), ("True", "Vector Math.033", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1486.27, -534.25), "Frame.005", (("Vector", "Evaluate at Index.004", "Value"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1483.91, -671.79), "Frame.005", (("Vector", "Evaluate at Index.007", "Value"), ("Vector#1", "Vector Math.025", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1828.62, -567.26), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (1664.8, -541.7), "Frame.005", (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.005": ("ShaderNodeVectorMath", (1653.92, -657.48), "Frame.005", (("Vector", "Vector Math.002", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (3748.43, -536.82), "Frame.005", (("Vector", "Switch.004", "Output"), )),
            "Vector Math.008": ("ShaderNodeVectorMath", (976.4, -149.32), "Frame.005", (("Scale", "Vector Math.009", "Value"), ("Vector", "Reroute.008", "Output"), )),
            "Vector Math.009": ("ShaderNodeVectorMath", (813.28, -251.32), "Frame.005", (("Vector", "Vector Math.026", "Vector"), ("Vector#1", "Reroute.008", "Output"), )),
            "Vector Math.025": ("ShaderNodeVectorMath", (1064.67, -663.84), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Vector Math.008", "Vector"), )),
            "Vector Math.026": ("ShaderNodeVectorMath", (640.43, -364.44), "Frame.005", (("Vector", "Position.002", "Position"), ("Vector#1", "Group.005", "Offset"), )),
            "Vector Math.027": ("ShaderNodeVectorMath", (2018.53, -1168.51), "Frame.005", (("Vector", "Reroute.017", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.028": ("ShaderNodeVectorMath", (30.15, -64.29), "Frame.009", (("Vector", "Vector Math.027", "Vector"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.029": ("ShaderNodeVectorMath", (3919.05, -541.04), "Frame.005", (("Scale", "Switch.003", "Output"), ("Vector", "Vector Math.006", "Vector"), )),
            "Vector Math.030": ("ShaderNodeVectorMath", (33.09, -80.45), "Frame.004", (("Vector", "Vector Math.027", "Vector"), )),
            "Vector Math.031": ("ShaderNodeVectorMath", (30.11, -199.92), "Frame.004", (("Vector", "Reroute.017", "Output"), ("Vector#1", "Reroute.018", "Output"), )),
            "Vector Math.032": ("ShaderNodeVectorMath", (3083.53, -309.97), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Vector Math.005", "Vector"), )),
            "Vector Math.033": ("ShaderNodeVectorMath", (2585.01, -870.65), "Frame.005", (("Vector", "Vector Math.004", "Vector"), ("Vector#1", "Reroute.012", "Output"), )),
            "Vector Math.034": ("ShaderNodeVectorMath", (3341.02, -521.73), "Frame.005", (("Scale", "Switch.002", "Output"), ("Vector", "Vector Math.003", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (-2371.53, 54.53), None, (("Input", "Group Input", "Input"), ("Value", "Boolean Math", "Boolean"), )),
        }