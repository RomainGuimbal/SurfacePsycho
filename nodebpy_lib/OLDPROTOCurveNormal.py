from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPAvoidSharpTwist import SPAvoidSharpTwist
from nodebpy_lib.utils.SPIsolateSegment import SPIsolateSegment
from nodebpy_lib.utils.SPWireInfo import SPWireInfo
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class OLDPROTOCurveNormal(CustomGeometryGroup):
    _name = "OLD PROTO Curve Normal "
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_curve_normal", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        avoid_sharp_twist = tree.inputs.boolean("Avoid sharp twist", False, structure_type="SINGLE", force_non_field=True)
        invert = tree.inputs.boolean("Invert", False)
        closed = tree.inputs.boolean("Closed", False)
        geometry_1 = tree.outputs.geometry("Geometry")
        normal = tree.outputs.vector("Normal")
        tangent = tree.outputs.vector("Tangent")

        sp_wire_info = SPWireInfo(**{"Is Closed": closed}).props(width=328.6)
        curve_to_mesh = ((geometry >> g.MeshToCurve()).props(hide=True) >> g.CurveToMesh()).props(hide=True)
        reroute = g.Reroute(input=invert).props(width=19.0)
        sample_index = g.SampleIndex.point.integer(curve_to_mesh, sp_wire_info.o.segment_count).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=g.Points(sample_index).props(hide=True))
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        normal_1 = for_each.generated_items.vector(name="Normal")
        velocity = for_each.generated_items.vector(name="Velocity")
        sp_isolate_segment = SPIsolateSegment(Wire=curve_to_mesh, **{"Segment index": sp_wire_info.o.segment_index, "Segment Count": sample_index, "Closed Wire": closed}, Segment=for_each.index).props(width=269.96)
        reroute_1 = g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0)
        domain_size = g.DomainSize(reroute_1).props(width=100.0, hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        math_1 = (g.Index().o.index / (domain_size.o.point_count - 1).props(hide=True)).props(width=100.0, hide=True)
        sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": reroute_1, "Parameter Support": reroute_1}, Parameter=math_1, **{"Segment Info": SPSegmentInfo(**{"Segment CP": sp_isolate_segment.o.segment}).props(width=180.0)}).props(width=180.0)
        sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives(Velocity=sp_segment_derivatives.o.velocity, Acceleration=sp_segment_derivatives.o.acceleration).props(width=244.78)
        capture = g.CaptureAttribute.point(geometry=g.Reroute(input=sp_isolate_segment.o.segment).props(width=19.0))
        normal_2 = capture.items.vector(sp_curve_normal_from_derivatives, "Normal")
        velocity_1 = capture.items.vector(sp_segment_derivatives.o.velocity, "Velocity")
        capture.o.geometry >> geometry_2.input
        normal_2.output >> normal_1.input
        velocity_1.output >> velocity.input
        (
            SPAvoidSharpTwist(Enable=avoid_sharp_twist, Vector=g.SampleIndex.point.vector(geometry_2.output, normal_1.output, g.Index())).props(width=256.58)
            >> normal
        )
        vector_math = g.NamedAttribute.vector("Bezier Normal").o.attribute * reroute.o.output.switch.float(1.0, -1.0)
        with g.Frame("Straight"):
            index = g.Index()
            math_2 = (index.o.index + 1.0).props(hide=True)
            named_attribute = g.NamedAttribute.integer("Count")
            compare = g.Compare.integer.equal(named_attribute.o.attribute, 2)
            boolean_math = compare.o.result & g.Compare.integer.equal(named_attribute.o.attribute.point.at(math_2), 2)
            compare_1 = g.Compare.integer.equal(named_attribute.o.attribute.point.at((index.o.index - 1.0).props(hide=True)), 2)
            _boolean_math_1 = compare_1.o.result & compare
            reroute_2 = g.Reroute(input=vector_math).props(width=19.0)
            _vector_math_1 = boolean_math.switch.vector(reroute_2, reroute_2.o.output.point.at(math_2)).normalize()
        _vector_math_2 = g.NamedAttribute.vector("Bezier Tangent").o.attribute * reroute.o.output.switch.float(1.0, -1.0)

        geometry_2.output >> geometry_1
        velocity.output >> tangent

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (853.51, -313.84), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (849.07, -66.35), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare", "Result"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (620.04, 76.61), None, (("Geometry", "Reroute.002", "Output"), ("Normal", "Group.007", "Normal"), ("Velocity", "SP - Segment Derivatives", "Velocity"), )),
            "Compare": ("FunctionNodeCompare", (650.25, -203.34), "Frame", (("A", "Named Attribute.002", "Attribute"), )),
            "Compare.001": ("FunctionNodeCompare", (638.78, -368.42), "Frame", (("A", "Evaluate at Index", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (658.21, -36.19), "Frame", (("A", "Evaluate at Index.002", "Value"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (-1218.96, -30.45), None, (("Curve", "Mesh to Curve.003", "Curve"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-46.03, -640.6), None, (("Geometry", "Reroute.003", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (470.44, -344.97), "Frame", (("Index", "Math.002", "Value"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (919.81, -652.1), "Frame", (("Index", "Math.002", "Value"), ("Value", "Reroute", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (475.91, -41.62), "Frame", (("Index", "Math.003", "Value"), ("Value", "Named Attribute.002", "Attribute"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-726.88, 216.8), None, (("Geometry", "Points", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (831.16, 118.9), None, (("Geometry", "Capture Attribute", "Geometry"), ("Normal", "Capture Attribute", "Normal"), ("Velocity", "Capture Attribute", "Velocity"), )),
            "Frame": ("NodeFrame", (1126.59, 1224.56), None, ()),
            "Group Input": ("NodeGroupInput", (-1604.86, -39.41), None, ()),
            "Group Output": ("NodeGroupOutput", (2942.75, -197.63), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Normal", "Group.005", "Vector"), ("Tangent", "For Each Geometry Element Output", "Velocity"), )),
            "Group.001": ("GeometryNodeGroup", (-1369.86, -191.41), None, (("Is Closed", "Group Input", "Closed"), )),
            "Group.004": ("GeometryNodeGroup", (-526.24, 152.77), None, (("Closed Wire", "Group Input", "Closed"), ("Segment", "For Each Geometry Element Input", "Index"), ("Segment Count", "Sample Index.001", "Value"), ("Segment index", "Group.001", "Segment Index"), ("Wire", "Curve to Mesh.001", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (2279.41, -406.61), None, (("Enable", "Group Input", "Avoid sharp twist"), ("Vector", "Sample Index", "Value"), )),
            "Group.007": ("GeometryNodeGroup", (324.41, -93.69), None, (("Acceleration", "SP - Segment Derivatives", "Acceleration"), ("Velocity", "SP - Segment Derivatives", "Velocity"), )),
            "Index": ("GeometryNodeInputIndex", (30.22, -330.54), "Frame", ()),
            "Index.001": ("GeometryNodeInputIndex", (1847.28, -418.91), None, ()),
            "Index.005": ("GeometryNodeInputIndex", (73.32, -586.12), None, ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (75.9, -649.35), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (256.15, -450.21), "Frame", (("Value", "Index", "Index"), )),
            "Math.003": ("ShaderNodeMath", (264.13, -235.24), "Frame", (("Value", "Index", "Index"), )),
            "Math.018": ("ShaderNodeMath", (236.27, -629.05), None, (("Value", "Index.005", "Index"), ("Value#1", "Integer Math.001", "Value"), )),
            "Mesh to Curve.003": ("GeometryNodeMeshToCurve", (-1216.38, 18.22), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1056.47, -318.27), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (1054.48, -611.78), None, ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (261.35, -283.37), "Frame", ()),
            "Points": ("GeometryNodePoints", (-1000.37, 135.13), None, (("Count", "Sample Index.001", "Value"), )),
            "Reroute": ("NodeReroute", (588.13, -913.29), "Frame", (("Input", "Vector Math", "Vector"), )),
            "Reroute.001": ("NodeReroute", (870.64, -659.63), None, (("Input", "Group Input", "Invert"), )),
            "Reroute.002": ("NodeReroute", (110.11, 95.72), None, (("Input", "Group.004", "Segment"), )),
            "Reroute.003": ("NodeReroute", (-3.41, -350.59), None, (("Input", "Group.004", "Segment"), )),
            "SP - Segment Derivatives": ("GeometryNodeGroup", (90.5, -11.28), None, (("Control Geom", "Reroute.003", "Output"), ("Parameter", "Math.018", "Value"), ("Parameter Support", "Reroute.003", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (-308.59, -363.92), None, (("Segment CP", "Group.004", "Segment"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2086.74, -265.01), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Index.001", "Index"), ("Value", "For Each Geometry Element Output", "Normal"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (-1024.53, 63.15), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Value", "Group.001", "Segment Count"), )),
            "Switch": ("GeometryNodeSwitch", (1054.32, -455.77), None, (("Switch", "Reroute.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1059.94, -752.35), None, (("Switch", "Reroute.001", "Output"), )),
            "Switch.003": ("GeometryNodeSwitch", (1088.18, -345.19), "Frame", (("False", "Reroute", "Output"), ("Switch", "Boolean Math", "Boolean"), ("True", "Evaluate at Index.001", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1311.72, -328.71), None, (("Scale", "Switch", "Output"), ("Vector", "Named Attribute", "Attribute"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (1318.44, -662.08), None, (("Scale", "Switch.001", "Output"), ("Vector", "Named Attribute.001", "Attribute"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (1447.15, -770.25), "Frame", (("Vector", "Switch.003", "Output"), )),
        }