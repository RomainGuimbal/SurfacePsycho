from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateBsplineSegment import SPInterpolateBsplineSegment
from nodebpy_lib.SPParametrizeSegmentSamples import SPParametrizeSegmentSamples
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class SPResampleSelection(CustomGeometryGroup):
    _name = "SP - Resample Selection"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_resample_selection", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        added_vertices = tree.inputs.integer("Added Vertices", 1)
        degree = tree.inputs.integer("Degree", 3, structure_type="SINGLE", force_non_field=True)
        menu = tree.inputs.menu("Menu", "Uniform", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(menu, {"Uniform": 0, "Chord-length": 1, "Centripetal": 2, "Chebyshev": 3})
        reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.Selection().o.boolean)
        curve_to_mesh = (
            separate_geometry
            >> g.MeshToCurve()
            >> g.SeparateGeometry.spline(selection=g.Compare.integer.equal(g.Index(), 0).props(hide=True))
            >> g.CurveToMesh()
        )
        domain_size = g.DomainSize(curve_to_mesh).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        store_named_attribute = g.StoreNamedAttribute.point.integer(curve_to_mesh, name="Degree", value=degree).props(width=140.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute, "Fallback Resolution": domain_size.o.point_count + g.Reroute(input=added_vertices).props(width=19.0) - 1, "Segment Count": 0, "Auto Knot Method": reroute}).props(width=180.0)
        reroute_1 = g.Reroute(input=store_named_attribute.o.geometry).props(width=19.0)
        sp_parametrize_segment_samples = SPParametrizeSegmentSamples(**{"Segment CP": reroute_1}, Method=reroute).props(width=285.56)
        sp_interpolate_bspline_segment = SPInterpolateBsplineSegment(Geometry=reroute_1, t_k=sp_parametrize_segment_samples.o.t_k, **{"Is Symmetric": sp_parametrize_segment_samples.o.is_symmetric, "Segment Info": sp_segment_info}).props(width=305.84)
        sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": sp_interpolate_bspline_segment, "Segment Info": sp_segment_info})
        join_geometry = g.JoinGeometry((separate_geometry.o.inverted, sp_evaluate_segment))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-291.77, 73.45), None, (("A", "Index", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (128.91, 244.12), None, (("Curve", "Separate Geometry.001", "Selection"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (405.04, 91.56), None, (("Geometry", "Curve to Mesh", "Mesh"), )),
            "Group": ("GeometryNodeGroup", (953.2, -162.45), None, (("Auto Knot Method", "Reroute.003", "Output"), ("Fallback Resolution", "Integer Math.001", "Value"), ("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1015.97, 1.55), None, ()),
            "Group Output": ("NodeGroupOutput", (2919.31, 49.1), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (2249.23, -0.57), None, (("Segment CP", "Group.005", "Geometry"), ("Segment Info", "Group", "Segment Info"), )),
            "Group.003": ("GeometryNodeGroup", (1100.33, -607.5), None, (("Method", "Reroute.003", "Output"), ("Segment CP", "Reroute.007", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (1709.65, -217.82), None, (("Geometry", "Reroute.007", "Output"), ("Is Symmetric", "Group.003", "Is Symmetric"), ("Segment Info", "Group", "Segment Info"), ("t_k", "Group.003", "t_k"), )),
            "Index": ("GeometryNodeInputIndex", (-447.22, 91.79), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (582.08, 97.08), None, (("Value", "Domain Size", "Point Count"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (743.36, 90.67), None, (("Value", "Integer Math", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2498.34, 202.18), None, (("Geometry", "Group.001", "Meshed"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (29.15, -343.77), None, (("Menu", "Group Input", "Menu"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-228.71, 276.36), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Reroute.001": ("NodeReroute", (491.98, -74.25), None, (("Input", "Group Input", "Added Vertices"), )),
            "Reroute.003": ("NodeReroute", (343.69, -460.09), None, (("Input", "Menu Switch.001", "Output"), )),
            "Reroute.007": ("NodeReroute", (869.55, -598.61), None, (("Input", "Store Named Attribute", "Geometry"), )),
            "Selection": ("GeometryNodeToolSelection", (-791.39, 314.11), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-442.13, 409.7), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Selection", "Boolean"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (-32.64, 260.21), None, (("Geometry", "Mesh to Curve", "Curve"), ("Selection", "Compare", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (397.36, -141.58), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Value", "Group Input", "Degree"), )),
        }