import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateBezierSegment import SPInterpolateBezierSegment


class SPBezierCircleFromMatrixInversion(CustomGeometryGroup):
    _name = "SP - Bezier Circle From Matrix inversion"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 260, "node_tool_idname": "geometry.sp_bezier_circle_from_matrix_inversion", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_degree = tree.inputs.integer("Segment Degree", 0)
        segment_count = tree.inputs.integer("Segment Count", 0)
        transform = tree.inputs.matrix("Transform")
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=math.tau / segment_count).props(label="Arc Angle", width=19.0)
        with g.Frame("Cubic, quarter arc"):
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            math_1 = reroute_1.o.output.cos()
            math_2 = reroute_1.o.output.sin()
            reroute_2 = g.Reroute(input=g.CombineXYZ(x=math_1, y=math_2).o.vector).props(width=19.0)
            reroute_3 = g.Reroute(input=(math.pi / (segment_count * 2)).tan() * 4.0).props(label="k", width=19.0)
            math_3 = reroute_3.o.output / 3.0
            vector = g.Vector((1.0, 0.0, 0.0))
            index_switch = g.IndexSwitch.vector(g.Index(), (vector, vector.o.vector + g.CombineXYZ(y=1.0).o.vector * math_3, reroute_2.o.output - g.CombineXYZ(x=0.0 - math_2, y=math_1).o.vector * math_3, reroute_2))
            set_position = g.SetPosition(geometry=g.MeshLine(count=4, offset=(0.0, 0.0, 0.0)).props(hide=True), position=index_switch)
        curve_to_mesh = g.CurveToMesh(g.Arc(resolution=segment_degree + 1, sweep_angle=reroute).props(width=264.79))
        reroute_4 = g.Reroute(input=segment_count).props(width=19.0)
        store_named_attribute = ((g.Compare.integer.equal(segment_degree, 3).o.result.switch.geometry(SPInterpolateBezierSegment(Geometry=curve_to_mesh).props(width=253.35), set_position) >> g.StoreNamedAttribute.point.float(selection=g.Compare.integer.equal(g.VertexNeighbors().o.vertex_count, 1), name="Endpoints", value=1.0)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Type")).props(width=140.0)
        realize_instances = (
            g.Points(reroute_4)
            >> g.InstanceOnPoints(instance=store_named_attribute, rotation=g.CombineXYZ(z=g.Index().o.index * reroute))
            >> g.RealizeInstances(realize_to_point_domain=True)
        )
        (
            (g.Compare.integer.equal(reroute_4, 1).o.result.switch.geometry(realize_instances, store_named_attribute) >> g.TransformGeometry(transform=transform, mode="Matrix")).props(width=140.0)
            >> output
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Arc": ("GeometryNodeCurveArc", (407.81, -339.75), None, (("Resolution", "Integer Math", "Value"), ("Sweep Angle", "Reroute.001", "Output"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (2441.13, -390.83), None, (("Z", "Math.002", "Value"), )),
            "Combine XYZ.002": ("ShaderNodeCombineXYZ", (841.32, -249.13), "Frame.001", ()),
            "Combine XYZ.003": ("ShaderNodeCombineXYZ", (1076.12, -731.52), "Frame.001", (("X", "Math.008", "Value"), ("Y", "Math", "Value"), )),
            "Combine XYZ.004": ("ShaderNodeCombineXYZ", (1255.34, -389.19), "Frame.001", (("X", "Math", "Value"), ("Y", "Math.007", "Value"), )),
            "Compare": ("FunctionNodeCompare", (1656.86, -50.04), None, (("A", "Group Input", "Segment Degree"), )),
            "Compare.001": ("FunctionNodeCompare", (1759.28, -293.36), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.002": ("FunctionNodeCompare", (2825.23, 99.69), None, (("A", "Reroute.004", "Output"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (701.89, -394.47), None, (("Curve", "Arc", "Curve"), )),
            "Frame.001": ("NodeFrame", (-346.24, 1003.27), None, ()),
            "Group Input": ("NodeGroupInput", (-1287.73, -8.27), None, ()),
            "Group Output": ("NodeGroupOutput", (3402.67, 9.68), None, (("Output", "Transform Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (867.8, -385.87), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Index": ("GeometryNodeInputIndex", (2082.22, -524.88), None, ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1738.67, -94.55), "Frame.001", (("0", "Vector", "Vector"), ("1", "Vector Math", "Vector"), ("2", "Vector Math.001", "Vector"), ("3", "Reroute.002", "Output"), ("Index", "Index.001", "Index"), )),
            "Index.001": ("GeometryNodeInputIndex", (1511.67, -111.28), "Frame.001", ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (2638.98, -165.15), None, (("Instance", "Store Named Attribute.001", "Geometry"), ("Points", "Points", "Points"), ("Rotation", "Combine XYZ", "Vector"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (221.4, -381.0), None, (("Value", "Group Input", "Segment Degree"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (30.08, -525.12), "Frame.001", (("Value", "Group Input", "Segment Count"), )),
            "Math": ("ShaderNodeMath", (684.17, -818.42), "Frame.001", (("Value", "Reroute", "Output"), )),
            "Math.001": ("ShaderNodeMath", (-617.84, -536.16), None, (("Value#1", "Group Input", "Segment Count"), )),
            "Math.002": ("ShaderNodeMath", (2276.78, -463.85), None, (("Value", "Index", "Index"), ("Value#1", "Reroute.001", "Output"), )),
            "Math.003": ("ShaderNodeMath", (381.9, -504.38), "Frame.001", (("Value", "Math.004", "Value"), )),
            "Math.004": ("ShaderNodeMath", (212.39, -497.81), "Frame.001", (("Value#1", "Integer Math.001", "Value"), )),
            "Math.005": ("ShaderNodeMath", (548.96, -488.12), "Frame.001", (("Value", "Math.003", "Value"), )),
            "Math.007": ("ShaderNodeMath", (683.9, -669.65), "Frame.001", (("Value", "Reroute", "Output"), )),
            "Math.008": ("ShaderNodeMath", (859.69, -645.69), "Frame.001", (("Value#1", "Math.007", "Value"), )),
            "Math.015": ("ShaderNodeMath", (845.29, -449.14), "Frame.001", (("Value", "Reroute.005", "Output"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1748.83, -55.82), "Frame.001", ()),
            "Points": ("GeometryNodePoints", (2435.03, -64.83), None, (("Count", "Reroute.004", "Output"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (2808.38, -142.75), None, (("Geometry", "Instance on Points", "Instances"), )),
            "Reroute": ("NodeReroute", (629.66, -882.49), "Frame.001", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-397.72, -573.64), None, (("Input", "Math.001", "Value"), )),
            "Reroute.002": ("NodeReroute", (1436.8, -430.64), "Frame.001", (("Input", "Combine XYZ.004", "Vector"), )),
            "Reroute.004": ("NodeReroute", (2388.27, -35.28), None, (("Input", "Group Input", "Segment Count"), )),
            "Reroute.005": ("NodeReroute", (763.51, -559.1), "Frame.001", (("Input", "Math.005", "Value"), )),
            "Set Position": ("GeometryNodeSetPosition", (1933.58, -36.1), "Frame.001", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2022.97, -217.54), None, (("Geometry", "Switch", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2176.51, -207.7), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (1873.52, -42.1), None, (("False", "Group.002", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Set Position", "Geometry"), )),
            "Switch.003": ("GeometryNodeSwitch", (3009.58, 63.43), None, (("False", "Realize Instances", "Geometry"), ("Switch", "Compare.002", "Result"), ("True", "Store Named Attribute.001", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (3247.36, 40.41), None, (("Geometry", "Switch.003", "Output"), ("Transform", "Group Input", "Transform"), )),
            "Vector": ("FunctionNodeInputVector", (1231.88, -169.36), "Frame.001", ()),
            "Vector Math": ("ShaderNodeVectorMath", (1506.66, -212.77), "Frame.001", (("Vector", "Vector", "Vector"), ("Vector#1", "Vector Math.002", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1496.04, -364.97), "Frame.001", (("Vector", "Reroute.002", "Output"), ("Vector#1", "Vector Math.003", "Vector"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1064.86, -298.45), "Frame.001", (("Scale", "Math.015", "Value"), ("Vector", "Combine XYZ.002", "Vector"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (1253.49, -545.06), "Frame.001", (("Scale", "Math.015", "Value"), ("Vector", "Combine XYZ.003", "Vector"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (1574.01, -356.27), None, ()),
        }