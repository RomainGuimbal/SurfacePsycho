from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.FlattenCP import FlattenCP
from nodebpy_lib.SPArcFromLine import SPArcFromLine
from nodebpy_lib.SPOffsetSegmentIntern import SPOffsetSegmentIntern
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.utils.SPOrientBack import SPOrientBack


class SPFlatNoodle(CustomGeometryGroup):
    _name = "SP - Flat Noodle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        radius = tree.inputs.float("Radius", 1.0, min_value=0.0, max_value=10_000.0, subtype="DISTANCE")
        round_cap_1 = tree.inputs.boolean("Round Cap 1", False, structure_type="SINGLE", force_non_field=True)
        round_cap_2 = tree.inputs.boolean("Round Cap 2", False, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 16, description="Which element to retrieve a value from on the geometry", min_value=1, structure_type="SINGLE", force_non_field=True)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        flatten_cp = FlattenCP(CP=geometry, Orient=True)
        integer_math = samples - 1
        position = g.Position()
        reroute = g.Reroute(input=g.CurveToMesh(g.MeshToCurve(flatten_cp.o.cp_flat).props(hide=True)).props(hide=True).o.mesh).props(width=19.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": reroute, "Fallback Resolution": integer_math, "Auto Knot Method": 1}).props(width=240.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=radius).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_3 = g.Reroute(input=g.Reroute(input=degree).props(width=19.0).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute.o.output).props(width=19.0)
        sp_offset_segment_intern = SPOffsetSegmentIntern(**{"Segment CP": reroute_4, "Segment Info": sp_segment_info}, Distance=reroute_1, Degree=reroute_3).props(width=240.0)
        sp_offset_segment_intern_1 = SPOffsetSegmentIntern(**{"Segment CP": reroute_4, "Segment Info": sp_segment_info}, Distance=reroute_1, Degree=reroute_3, Vector=(0.0, 0.0, -1.0)).props(width=240.0)
        reroute_5 = g.Reroute(input=sp_offset_segment_intern_1.o.segment_cp).props(width=19.0)
        reroute_6 = g.Reroute(input=sp_offset_segment_intern.o.segment_cp).props(width=19.0)
        sample_index = g.SampleIndex.point.vector(reroute_5, position).props(hide=True)
        sample_index_1 = g.SampleIndex.point.vector(reroute_5, position, reroute_2).props(hide=True)
        sample_index_2 = g.SampleIndex.point.vector(reroute_6, position).props(hide=True)
        sp_arc_from_line = SPArcFromLine(**{"Point 1": sample_index_2, "Point 2": sample_index}, Reverse=True).props(width=180.0)
        sample_index_3 = g.SampleIndex.point.vector(reroute_6, position, reroute_2).props(hide=True)
        sp_arc_from_line_1 = SPArcFromLine(**{"Point 1": sample_index_3, "Point 2": sample_index_1}).props(width=180.0)
        switch = round_cap_1.switch.geometry(g.MeshLine.end_points(2, sample_index_3, sample_index_1), sp_arc_from_line_1)
        switch_1 = round_cap_2.switch.geometry(g.MeshLine.end_points(2, sample_index_2, sample_index), sp_arc_from_line)
        merge_by_distance = (
            g.JoinGeometry((g.JoinGeometry((switch, switch_1)), sp_offset_segment_intern, sp_offset_segment_intern_1))
            >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.VertexNeighbors().o.vertex_count <= 1)
            >> g.MergeByDistance()
        )
        sp_orient_back = SPOrientBack(Input=merge_by_distance, Orient=True, Offset=flatten_cp.o.offset, Normal=flatten_cp.o.normal).props(width=240.0)
        SPPassTrough(Geom=sp_orient_back, All=geometry).props(width=240.0) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (2455.91, 11.37), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-741.33, 41.66), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (1239.26, 824.02), None, (("Point 1", "Sample Index.004", "Value"), ("Point 2", "Sample Index.002", "Value"), )),
            "Group Input": ("NodeGroupInput", (-1405.85, -11.3), None, ()),
            "Group Output": ("NodeGroupOutput", (3929.06, 65.74), None, (("Geometry", "Group.009", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (1233.04, 450.26), None, (("Point 1", "Sample Index.003", "Value"), ("Point 2", "Sample Index.001", "Value"), )),
            "Group.006": ("GeometryNodeGroup", (469.36, 220.22), None, (("Degree", "Reroute.002", "Output"), ("Distance", "Reroute.003", "Output"), ("Segment CP", "Reroute.008", "Output"), ("Segment Info", "Group.007", "Segment Info"), )),
            "Group.007": ("GeometryNodeGroup", (-323.9, -89.71), None, (("Fallback Resolution", "Integer Math", "Value"), ("Segment CP", "Reroute.001", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (453.5, -113.57), None, (("Degree", "Reroute.002", "Output"), ("Distance", "Reroute.003", "Output"), ("Segment CP", "Reroute.008", "Output"), ("Segment Info", "Group.007", "Segment Info"), )),
            "Group.009": ("GeometryNodeGroup", (3583.52, 119.92), None, (("All", "Group Input", "Geometry"), ("Geom", "Group.010", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (3115.19, 409.33), None, (("Input", "Merge by Distance", "Geometry"), ("Normal", "Group.012", "Normal"), ("Offset", "Group.012", "Offset"), )),
            "Group.012": ("GeometryNodeGroup", (-1172.48, 220.11), None, (("CP", "Group Input", "Geometry"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (-645.01, -179.19), None, (("Value", "Group Input", "Samples"), )),
            "Join Geometry.002": ("GeometryNodeJoinGeometry", (2473.25, 99.63), None, (("Geometry", "Group.006", "Segment CP"), ("Geometry", "Group.008", "Segment CP"), ("Geometry", "Join Geometry.003", "Geometry"), )),
            "Join Geometry.003": ("GeometryNodeJoinGeometry", (1954.12, 708.67), None, (("Geometry", "Switch", "Output"), ("Geometry", "Switch.001", "Output"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2865.36, 205.54), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (1245.41, 997.16), None, (("Offset", "Sample Index.002", "Value"), ("Start Location", "Sample Index.004", "Value"), )),
            "Mesh Line.001": ("GeometryNodeMeshLine", (1237.04, 643.96), None, (("Offset", "Sample Index.001", "Value"), ("Start Location", "Sample Index.003", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-911.64, 58.05), None, (("Mesh", "Group.012", "CP Flat"), )),
            "Position": ("GeometryNodeInputPosition", (659.6, 860.96), None, ()),
            "Reroute": ("NodeReroute", (-460.14, -13.94), None, (("Input", "Group Input", "Radius"), )),
            "Reroute.001": ("NodeReroute", (-464.82, 15.92), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.002": ("NodeReroute", (330.56, -55.08), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.003": ("NodeReroute", (330.83, -17.7), None, (("Input", "Reroute", "Output"), )),
            "Reroute.004": ("NodeReroute", (806.35, 734.56), None, (("Input", "Integer Math", "Value"), )),
            "Reroute.005": ("NodeReroute", (834.5, 632.59), None, (("Input", "Group.008", "Segment CP"), )),
            "Reroute.006": ("NodeReroute", (830.14, 687.7), None, (("Input", "Group.006", "Segment CP"), )),
            "Reroute.007": ("NodeReroute", (-471.4, -53.96), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.008": ("NodeReroute", (331.18, 8.55), None, (("Input", "Reroute.001", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (908.09, 670.03), None, (("Geometry", "Reroute.005", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (908.09, 771.41), None, (("Geometry", "Reroute.005", "Output"), ("Index", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (908.09, 720.72), None, (("Geometry", "Reroute.006", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (908.09, 822.11), None, (("Geometry", "Reroute.006", "Output"), ("Index", "Reroute.004", "Output"), ("Value", "Position", "Position"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2646.9, 160.05), None, (("Geometry", "Join Geometry.002", "Geometry"), ("Value", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1737.04, 802.1), None, (("False", "Mesh Line", "Mesh"), ("Switch", "Group Input", "Round Cap 1"), ("True", "Group", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1715.48, 616.85), None, (("False", "Mesh Line.001", "Mesh"), ("Switch", "Group Input", "Round Cap 2"), ("True", "Group.001", "Output"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (2286.07, -26.39), None, ()),
        }