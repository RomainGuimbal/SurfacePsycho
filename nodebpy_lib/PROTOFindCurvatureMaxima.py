from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPFindInflexionCurvatureMaxima import SPFindInflexionCurvatureMaxima
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOFindCurvatureMaxima(CustomGeometryGroup):
    _name = "PROTO find curvature maxima"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.proto_find_curvature_maxima", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        _distance_from_origin = tree.inputs.float("Distance from Origin", 0.5, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", -6, min_value=-10, max_value=16, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.11000001, min_value=0.0, max_value=10_000.0)
        compress = tree.inputs.boolean("Compress", False)
        count = tree.inputs.integer("Count", 32, description="Number of vertices on the line", min_value=1, max_value=10000)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_line = g.MeshLine(count)
        math_1 = g.Math.divide(g.Index().o.index + 1, g.DomainSize(mesh_line).props(hide=True).o.point_count + 1, use_clamp=True)
        sp_prepare_wire = SPPrepareWire(Wire=geometry).props(width=180.0)
        reroute = g.Reroute(input=sp_prepare_wire.o.wire).props(width=19.0)
        sp_find_inflexion_curvature_maxima = SPFindInflexionCurvatureMaxima(Points=mesh_line, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": math_1}, CP=reroute).props(width=283.83, warning_propagation="ERRORS")
        capture = g.CaptureAttribute.point(geometry=sp_find_inflexion_curvature_maxima)
        parameter = capture.items.float(sp_find_inflexion_curvature_maxima.o.parameter, "Parameter")
        with g.Frame("Clamped points"):
            compare = g.Compare.float.equal(sp_find_inflexion_curvature_maxima.o.parameter, 0.0, 0.0).props(hide=True)
            compare_1 = g.Compare.float.equal(sp_find_inflexion_curvature_maxima.o.parameter, 1.0, 0.0).props(hide=True)
            boolean_math = (compare.o.result | compare_1).props(hide=True)
        boolean_math_1 = ((~boolean_math).props(hide=True) & sp_find_inflexion_curvature_maxima.o.achieved_tolerance).props(hide=True)
        sp_curve_meshing = SPCurveMeshing(Geometry=reroute, Resolution=54, Combs=True, Scale=scale, Compress=compress).props(width=244.24)
        separate_geometry = (
            capture.o.geometry
            >> g.SeparateGeometry.point(selection=boolean_math_1)
        )
        integer_math = (g.DomainSize(separate_geometry.o.selection).props(hide=True).o.point_count - 1).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": integer_math, "Segment Count": sp_prepare_wire.o.segment_count}, Clamped=sp_prepare_wire.o.clamped, **{"On Closed Wire": sp_prepare_wire.o.is_closed}).props(width=210.0)
        sample_index = g.SampleIndex.point.float(separate_geometry.o.selection, parameter.output, g.Index()).props(hide=True)
        mesh_to_points = (
            SPEvaluateSegment(**{"Segment CP": reroute, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sample_index, "Segment Info": sp_segment_info}).props(width=236.95)
            >> g.MeshToPoints(radius=0.02)
        )
        join_geometry = g.JoinGeometry((sp_curve_meshing, mesh_to_points))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (189.49, -61.79), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1184.64, 114.16), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Group.003", "Achieved Tolerance"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (1020.38, 155.46), None, (("Boolean", "Boolean Math", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (745.23, -238.82), None, (("Geometry", "Group.003", "Points"), ("Parameter", "Group.003", "Parameter"), )),
            "Compare": ("FunctionNodeCompare", (30.15, -45.19), "Frame", (("A", "Group.003", "Parameter"), )),
            "Compare.001": ("FunctionNodeCompare", (33.74, -84.59), "Frame", (("A", "Group.003", "Parameter"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-245.59, -459.9), None, (("Geometry", "Mesh Line", "Mesh"), )),
            "Domain Size.004": ("GeometryNodeAttributeDomainSize", (1213.51, -288.81), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (641.12, 215.03), None, ()),
            "Group Input": ("NodeGroupInput", (-918.34, -80.21), None, ()),
            "Group Output": ("NodeGroupOutput", (2836.16, -77.82), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (399.66, -71.34), None, (("CP", "Reroute", "Output"), ("Initial Guess", "Math", "Value"), ("Iterations", "Group Input", "Iterations"), ("Points", "Mesh Line", "Mesh"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.012": ("GeometryNodeGroup", (2033.21, -293.1), None, (("Custom Evaluation Points", "Sample Index.004", "Value"), ("Segment CP", "Reroute", "Output"), ("Segment Info", "SP - Segment Info", "Segment Info"), )),
            "Index": ("GeometryNodeInputIndex", (-292.18, -668.29), None, ()),
            "Index.004": ("GeometryNodeInputIndex", (977.17, -387.54), None, ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (1220.21, -336.86), None, (("Value", "Domain Size.004", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (-58.95, -620.84), None, (("Value", "Index", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (-60.27, -476.4), None, (("Value", "Domain Size.002", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2653.93, -74.4), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "SP - Crop or Extend Curve.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (147.06, -285.59), None, (("Value", "Integer Math.003", "Value"), ("Value#1", "Integer Math.004", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (-430.94, -225.32), None, (("Count", "Group Input", "Count"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (2421.32, -154.85), None, (("Mesh", "Group.012", "Meshed"), )),
            "Reroute": ("NodeReroute", (-24.49, -10.65), None, (("Input", "SP - Prepare Wire", "Wire"), )),
            "SP - Crop or Extend Curve.001": ("GeometryNodeGroup", (1979.45, 133.01), None, (("Compress", "Group Input", "Compress"), ("Geometry", "Reroute", "Output"), ("Scale", "Group Input", "Scale"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-585.13, 174.77), None, (("Wire", "Group Input", "Geometry"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (1452.32, -512.18), None, (("Clamped", "SP - Prepare Wire", "Clamped"), ("Fallback Resolution", "Integer Math.002", "Value"), ("On Closed Wire", "SP - Prepare Wire", "Is Closed"), ("Segment CP", "Reroute", "Output"), ("Segment Count", "SP - Prepare Wire", "Segment Count"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (1213.1, -394.72), None, (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.004", "Index"), ("Value", "Capture Attribute", "Parameter"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (967.54, -152.7), None, (("Geometry", "Capture Attribute", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
        }