from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCubicBezierComb import SPCubicBezierComb
from nodebpy_lib.SegmentSelect import SegmentSelect
from nodebpy_lib.SplineSelect import SplineSelect


class CombInternalBezierChain(CustomGeometryGroup):
    _name = "Comb Internal Bezier Chain"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.comb_internal_bezier_chain", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        scale = tree.inputs.float("Scale", 5.0, min_value=0.0, max_value=10_000.0)
        simplify = tree.inputs.float("Simplify", 1.0, min_value=0.5, max_value=10_000.0)
        outer_curve = tree.inputs.boolean("outer curve", False)
        compress = tree.inputs.boolean("Compress", True)
        spline = tree.inputs.integer("Spline", 0)
        segment = tree.inputs.integer("Segment", 0)
        geometry_1 = tree.outputs.geometry("Geometry")

        segment_select = SegmentSelect(Spline=SplineSelect(Curves=geometry, Index=spline), Index=segment).props(width=247.86)
        with g.Frame():
            curve_handle_positions = g.CurveHandlePositions().props(width=150.0, hide=True)
            index = g.Index()
            position = g.Position()
            reroute = g.Reroute(input=segment_select.o.segment).props(width=19.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(reroute_1, g.EndpointSelection(end_size=0))
            sample_index = g.SampleIndex.spline.vector(separate_geometry.o.selection, curve_handle_positions.o.right, index, clamp=True).props(hide=True)
            sample_index_1 = g.SampleIndex.spline.vector(separate_geometry.o.selection, position, index, clamp=True).props(hide=True)
            separate_geometry_1 = g.SeparateGeometry.point(reroute_1, g.EndpointSelection(0))
            sample_index_2 = g.SampleIndex.spline.vector(separate_geometry_1.o.selection, position, index, clamp=True).props(hide=True)
            sample_index_3 = g.SampleIndex.spline.vector(separate_geometry_1.o.selection, curve_handle_positions.o.left, index, clamp=True).props(hide=True)
        (
            SPCubicBezierComb(Geometry=reroute, P0=sample_index_1, P1=sample_index, P2=sample_index_3, P3=sample_index_2, Scale=scale, Simplify=simplify, **{"Outer Curve": outer_curve}, Compress=compress).props(width=277.96)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve Handle Positions": ("GeometryNodeInputCurveHandlePositions", (214.18, -199.45), "Frame.006", ()),
            "Endpoint Selection": ("GeometryNodeCurveEndpointSelection", (34.96, -80.59), "Frame.006", ()),
            "Endpoint Selection.001": ("GeometryNodeCurveEndpointSelection", (33.61, -326.41), "Frame.006", ()),
            "Frame.006": ("NodeFrame", (752.42, 315.0), None, ()),
            "Group Input": ("NodeGroupInput", (-14.71, -123.68), None, ()),
            "Group Output": ("NodeGroupOutput", (1909.37, -2.28), None, (("Geometry", "Group.003", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (274.9, 41.71), None, (("Curves", "Group Input", "Geometry"), ("Index", "Group Input", "Spline"), )),
            "Group.002": ("GeometryNodeGroup", (447.57, 40.94), None, (("Index", "Group Input", "Segment"), ("Spline", "Group.001", "Spline"), )),
            "Group.003": ("GeometryNodeGroup", (1583.82, 3.9), None, (("Compress", "Group Input", "Compress"), ("Geometry", "Reroute.001", "Output"), ("Outer Curve", "Group Input", "outer curve"), ("P0", "Sample Index.008", "Value"), ("P1", "Sample Index.007", "Value"), ("P2", "Sample Index.006", "Value"), ("P3", "Sample Index.005", "Value"), ("Scale", "Group Input", "Scale"), ("Simplify", "Group Input", "Simplify"), )),
            "Index.007": ("GeometryNodeInputIndex", (427.14, -182.8), "Frame.006", ()),
            "Position.001": ("GeometryNodeInputPosition", (219.35, -238.07), "Frame.006", ()),
            "Reroute": ("NodeReroute", (138.81, -267.37), "Frame.006", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (35.21, -272.9), "Frame.006", (("Input", "Group.002", "Segment"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (597.19, -254.27), "Frame.006", (("Geometry", "Separate Geometry.001", "Selection"), ("Index", "Index.007", "Index"), ("Value", "Position.001", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (597.19, -212.27), "Frame.006", (("Geometry", "Separate Geometry.001", "Selection"), ("Index", "Index.007", "Index"), ("Value", "Curve Handle Positions", "Left"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (597.19, -170.27), "Frame.006", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.007", "Index"), ("Value", "Curve Handle Positions", "Right"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (597.19, -128.27), "Frame.006", (("Geometry", "Separate Geometry", "Selection"), ("Index", "Index.007", "Index"), ("Value", "Position.001", "Position"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (219.35, -30.26), "Frame.006", (("Geometry", "Reroute", "Output"), ("Selection", "Endpoint Selection", "Selection"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (219.35, -303.36), "Frame.006", (("Geometry", "Reroute", "Output"), ("Selection", "Endpoint Selection.001", "Selection"), )),
        }