from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveMeshing import SPCurveMeshing
from nodebpy_lib.SPNormalizedContinuousBezier import SPNormalizedContinuousBezier
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTO2(CustomGeometryGroup):
    _name = "PROTO 2"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_002", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        tension = tree.inputs.float("Tension", 1.0, min_value=-100.0, max_value=100.0)
        parameter = tree.inputs.float("Parameter", 0.0, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        continuity_level = tree.inputs.integer("Continuity level", 4, min_value=0, max_value=4)
        control_edges = tree.inputs.boolean("Control Edges", True)
        compress = tree.inputs.boolean("Compress", True, structure_type="SINGLE", force_non_field=True)
        scale = tree.inputs.float("Scale", 0.01, min_value=0.0, max_value=10_000.0, structure_type="SINGLE", force_non_field=True)
        unclamped_single_segment = tree.inputs.boolean("Unclamped single segment", False, structure_type="SINGLE", force_non_field=True)
        resolution = tree.inputs.integer("Resolution", 61, min_value=1, max_value=256, structure_type="SINGLE", subtype="", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        mesh_to_curve = g.MeshToCurve(geometry)
        curve_to_mesh = g.CurveToMesh(mesh_to_curve)
        sp_curve_meshing = SPCurveMeshing(Geometry=curve_to_mesh, Resolution=resolution, **{"Control Polygon": control_edges}, Combs=True, Scale=scale, Compress=compress, **{"Unclamped single segment": unclamped_single_segment}).props(width=245.81)
        attribute_statistic = g.AttributeStatistic.point.float(curve_to_mesh, attribute=g.NamedAttribute.boolean("Endpoints").o.attribute)
        sample_index = g.SampleIndex.spline.boolean(mesh_to_curve, g.IsSplineCyclic()).props(hide=True)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": curve_to_mesh, "Fallback Resolution": 0}, Clamped=~unclamped_single_segment & (~sample_index.o.value | (attribute_statistic.o.sum > 0.0)), **{"On Closed Wire": sample_index}).props(width=210.0)
        sp_normalized_continuous_bezier = SPNormalizedContinuousBezier(**{"Control Geom": curve_to_mesh}, Parameter=parameter, **{"Continuity level": continuity_level}, Tension=tension, **{"Segment Info": sp_segment_info}).props(width=296.14)
        sp_curve_meshing_1 = SPCurveMeshing(Geometry=sp_normalized_continuous_bezier, Resolution=96, **{"Control Polygon": True}, Combs=True, Scale=scale, Compress=compress).props(width=243.13)
        join_geometry = g.JoinGeometry((sp_curve_meshing, sp_curve_meshing_1))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-995.15, -837.93), None, (("Attribute", "Named Attribute", "Attribute"), ("Geometry", "Curve to Mesh", "Mesh"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (-616.2, -768.82), None, (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Compare", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-836.42, -739.86), None, (("Boolean", "Sample Index.005", "Value"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (-602.09, -639.02), None, (("Boolean", "Group Input", "Unclamped single segment"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (-452.09, -673.68), None, (("Boolean", "Boolean Math.002", "Boolean"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Compare": ("FunctionNodeCompare", (-803.92, -931.47), None, (("A", "Attribute Statistic", "Sum"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-599.45, -137.27), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (170.41, -434.8), None, (("Continuity level", "Group Input", "Continuity level"), ("Control Geom", "Curve to Mesh", "Mesh"), ("Parameter", "Group Input", "Parameter"), ("Segment Info", "Group.002", "Segment Info"), ("Tension", "Group Input", "Tension"), )),
            "Group Input": ("NodeGroupInput", (-988.31, -255.89), None, ()),
            "Group Output": ("NodeGroupOutput", (1102.54, -357.51), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (-214.07, -647.74), None, (("Clamped", "Boolean Math.003", "Boolean"), ("On Closed Wire", "Sample Index.005", "Value"), ("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.004": ("GeometryNodeGroup", (621.24, -470.44), None, (("Compress", "Group Input", "Compress"), ("Geometry", "Group", "Geometry"), ("Scale", "Group Input", "Scale"), )),
            "Group.005": ("GeometryNodeGroup", (620.75, -113.02), None, (("Compress", "Group Input", "Compress"), ("Control Polygon", "Group Input", "Control Edges"), ("Geometry", "Curve to Mesh", "Mesh"), ("Resolution", "Group Input", "Resolution"), ("Scale", "Group Input", "Scale"), ("Unclamped single segment", "Group Input", "Unclamped single segment"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (-1027.81, -657.3), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (923.03, -308.57), None, (("Geometry", "Group.004", "Geometry"), ("Geometry", "Group.005", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-751.42, -136.54), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1169.44, -1055.82), None, ()),
            "Sample Index.005": ("GeometryNodeSampleIndex", (-839.0, -683.49), None, (("Geometry", "Mesh to Curve", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
        }