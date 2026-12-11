from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CombInternalBezierChain import CombInternalBezierChain


class SPCombsInternalCurve(CustomGeometryGroup):
    _name = "SP - Combs Internal Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_combs_internal_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        scale = tree.inputs.float("Scale", 5.0, min_value=0.0, max_value=10_000.0)
        simplify = tree.inputs.float("Simplify", 1.0, min_value=0.5, max_value=10_000.0)
        outer_curve = tree.inputs.boolean("Outer Curve", False)
        compress = tree.inputs.boolean("Compress", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        math_1 = (g.DomainSize(geometry=geometry, component="CURVE").o.point_count - 1.0).props(hide=True)
        repeat_zone = g.RepeatZone(math_1)
        geometry_2 = repeat_zone.items.geometry(name="Geometry")
        integer = repeat_zone.items.integer(name="Integer")
        comb_internal_bezier_chain = CombInternalBezierChain(Geometry=geometry, Scale=scale, Simplify=simplify, **{"outer curve": outer_curve}, Compress=compress, Segment=integer.current).props(width=201.91)
        g.JoinGeometry((geometry_2.current, comb_internal_bezier_chain)) >> geometry_2.next
        integer.current + 1.0 >> integer.next
        join_geometry = g.JoinGeometry((geometry, geometry_2.result))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-1869.69, -245.7), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-2113.69, 87.94), None, ()),
            "Group Output": ("NodeGroupOutput", (-261.45, 41.71), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (-1261.94, -115.18), None, (("Compress", "Group Input", "Compress"), ("Geometry", "Group Input", "Geometry"), ("Scale", "Group Input", "Scale"), ("Segment", "Repeat Input", "Integer"), ("Simplify", "Group Input", "Simplify"), ("outer curve", "Group Input", "Outer Curve"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (-610.74, 138.63), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Repeat Output", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (-997.65, 2.18), None, (("Geometry", "Group.006", "Geometry"), ("Geometry", "Repeat Input", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-970.99, -96.15), None, (("Value", "Repeat Input", "Integer"), )),
            "Math.001": ("ShaderNodeMath", (-1672.38, -245.55), None, (("Value", "Domain Size", "Point Count"), )),
            "Repeat Input": ("GeometryNodeRepeatInput", (-1437.48, 52.47), None, (("Iterations", "Math.001", "Value"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (-799.33, 65.89), None, (("Geometry", "Join Geometry.001", "Geometry"), ("Integer", "Math", "Value"), )),
        }