from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPConvertSegmentToNURBS import SPConvertSegmentToNURBS
from nodebpy_lib.SPEvaluateBezierSegment import SPEvaluateBezierSegment
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPSampleBezierSegmentPointCountTimes(CustomGeometryGroup):
    _name = "SP - Sample Bezier Segment Point Count times "
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280, "node_tool_idname": "geometry.sp_sample_bezier_segment_point_count_times_", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry)
        integer_math = domain_size.o.point_count - 1
        (
            SPEvaluateBezierSegment(**{"Control Geometry": geometry, "CP Count": domain_size.o.point_count}, Resolution=integer_math).props(width=265.87)
            >> geometry_1
        )
        store_named_attribute = g.StoreNamedAttribute.point.integer(geometry, name="Resolution", value=g.Switch.integer(false=integer_math)).props(width=140.0)
        reroute = g.Reroute(input=SPSegmentInfo(**{"Segment CP": store_named_attribute}).props(width=180.0).o.segment_info).props(width=19.0)
        with g.Frame("TODO"):
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": store_named_attribute, "Segment Info": reroute}).props(width=265.87)
        _sp_convert_segment_to_nurbs = SPConvertSegmentToNURBS(CVs=sp_evaluate_segment, **{"Segment Info": reroute}).props(width=265.87)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (-198.14, -168.72), None, (("Geometry", "Group Input", "Geometry"), )),
            "Frame": ("NodeFrame", (770.82, 434.68), None, ()),
            "Group Input": ("NodeGroupInput", (-471.87, -56.77), None, ()),
            "Group Output": ("NodeGroupOutput", (1781.97, -124.44), None, (("Geometry", "Group.006", "Meshed Bezier Segment"), )),
            "Group.006": ("GeometryNodeGroup", (685.27, -89.04), None, (("CP Count", "Domain Size.001", "Point Count"), ("Control Geometry", "Group Input", "Geometry"), ("Resolution", "Integer Math", "Value"), )),
            "Group.007": ("GeometryNodeGroup", (30.43, -36.3), "Frame", (("Segment CP", "Store Named Attribute", "Geometry"), ("Segment Info", "Reroute", "Output"), )),
            "Group.008": ("GeometryNodeGroup", (1156.18, 247.54), None, (("CVs", "Group.007", "Meshed"), ("Segment Info", "Reroute", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (67.44, -178.38), None, (("Value", "Domain Size.001", "Point Count"), )),
            "Reroute": ("NodeReroute", (747.07, 140.32), None, (("Input", "SP - Segment Info", "Segment Info"), )),
            "SP - Segment Info": ("GeometryNodeGroup", (407.14, 646.13), None, (("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (173.5, 248.93), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Switch", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (77.43, 58.93), None, (("False", "Integer Math", "Value"), )),
        }