from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed


class PROTOInset3(CustomGeometryGroup):
    _name = "PROTO inset 3"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes_011", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        position = g.Position()
        reroute = g.Reroute(input=g.CurveToMesh(g.MeshToCurve(geometry)).o.mesh).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        mix = g.Mix.vector(0.5, position, position.o.position.point.at((g.Index().o.index + 1.0) % domain_size.o.point_count))
        boolean_math = ~SPIsWireClosed(**{"Wire Control Geom": g.Reroute(input=geometry).props(width=19.0)}).o.is_closed
        boolean_math_1 = g.Compare.integer.equal(g.Index(), domain_size.o.point_count - 1.0).o.result & boolean_math
        reroute_1 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
        delete_geometry = g.DeleteGeometry.point(g.SetPosition(geometry=reroute, position=mix.o.result_vector), boolean_math_1)
        _extrude_mesh = g.ExtrudeMesh.vertices(delete_geometry, offset=g.Normal(True).o.normal, offset_scale=0.08999999)
        reroute_2 = g.Reroute(input=delete_geometry.o.geometry).props(width=19.0)
        join_geometry = g.JoinGeometry((reroute_2, g.MeshToPoints(mesh=reroute_2, radius=0.0), reroute_1))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (803.04, -414.73), None, (("Boolean", "Compare", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (421.09, -561.25), None, (("Boolean", "Group", "Is Closed"), )),
            "Compare": ("FunctionNodeCompare", (605.4, -359.96), None, (("A", "Index.001", "Index"), ("B", "Math.002", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-755.07, -0.47), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (992.23, -164.72), None, (("Geometry", "Set Position", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-327.97, -418.72), None, (("Geometry", "Reroute", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (20.45, -209.92), None, (("Index", "Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (1604.95, -295.88), None, (("Mesh", "Delete Geometry", "Geometry"), ("Offset", "Normal", "Normal"), )),
            "Group": ("GeometryNodeGroup", (147.25, -615.17), None, (("Wire Control Geom", "Reroute.002", "Output"), )),
            "Group Input": ("NodeGroupInput", (-1134.4, -100.82), None, ()),
            "Group Output": ("NodeGroupOutput", (2741.31, -27.56), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-518.82, -265.63), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (427.7, -320.25), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2355.08, 23.28), None, (("Geometry", "Mesh to Points", "Points"), ("Geometry", "Reroute.001", "Output"), ("Geometry", "Reroute.003", "Output"), )),
            "Math": ("ShaderNodeMath", (-330.61, -239.55), None, (("Value", "Index", "Index"), )),
            "Math.001": ("ShaderNodeMath", (-144.72, -237.49), None, (("Value", "Math", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Math.002": ("ShaderNodeMath", (423.62, -390.98), None, (("Value", "Domain Size", "Point Count"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-939.61, -5.9), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Points": ("GeometryNodeMeshToPoints", (2090.34, -95.65), None, (("Mesh", "Reroute.001", "Output"), )),
            "Mix": ("ShaderNodeMix", (211.89, -51.23), None, (("A#1", "Position", "Position"), ("B#1", "Evaluate at Index", "Value"), )),
            "Normal": ("GeometryNodeInputNormal", (1223.2, -456.27), None, ()),
            "Position": ("GeometryNodeInputPosition", (-127.34, -88.41), None, ()),
            "Reroute": ("NodeReroute", (-328.53, -58.58), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.001": ("NodeReroute", (2031.44, -106.28), None, (("Input", "Delete Geometry", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (-159.74, -695.1), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.003": ("NodeReroute", (2176.32, 149.88), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.004": ("NodeReroute", (-64.32, 219.93), None, (("Input", "Reroute", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (389.62, 39.63), None, (("Geometry", "Reroute", "Output"), ("Position", "Mix", "Result#1"), )),
        }