from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.Insetish import Insetish


class PROTOFfffdsf5g(CustomGeometryGroup):
    _name = "PROTO ffffdsf5g"
    _tree_properties = {"node_tool_idname": "geometry.geometry_nodes_020", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        distance = tree.inputs.float("Distance", 0.03, min_value=0.0, subtype="DISTANCE")
        iterations = tree.inputs.integer("Iterations", 6, min_value=0)
        geometry_1 = tree.outputs.geometry("Geometry")

        evaluate_on_domain = g.EvaluateOnDomain.face.boolean(g.NamedAttribute.float("Endpoints").o.attribute.face.evaluate())
        repeat_zone = g.RepeatZone(iterations)
        geometry_2 = repeat_zone.items.geometry(geometry >> g.MeshToCurve() >> g.CurveToMesh(), "Geometry")
        top = repeat_zone.items.boolean(True, "Top")
        separate_geometry = g.SeparateGeometry.edge(geometry_2.current, top.current)
        insetish = Insetish(_named_links=[("Input", separate_geometry.o.selection), ("Input", 0.05)])
        merge_by_distance = (
            insetish
            >> g.MergeByDistance(selection=evaluate_on_domain.o.value & insetish.o.top, mode="Connected", distance=204.401)
        )
        _curve_to_mesh = g.CurveToMesh(g.MeshToCurve(separate_geometry.o.inverted))
        (
            g.JoinGeometry((geometry_2.current, merge_by_distance)).props(hide=True)
            >> geometry_2.next
        )
        insetish.o.top >> top.next
        fill_curve = (
            g.SeparateGeometry.edge(geometry_2.result, top.result)
            >> g.MeshToCurve()
            >> g.FillCurve()
        )
        (
            g.JoinGeometry((fill_curve, geometry_2.result)).props(hide=True)
            >> g.MergeByDistance(distance=0.00001)
            >> g.MergeByDistance(selection=~g.Compare.integer.equal(g.EdgeNeighbors(), 1).o.result.edge.evaluate(), distance=distance, mode="Connected")
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1734.48, -447.3), None, (("Boolean", "Evaluate on Domain.001", "Value"), ("Boolean#1", "Group.006", "Top"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (3550.54, -475.32), None, (("Boolean", "Evaluate on Domain.002", "Value"), )),
            "Compare": ("FunctionNodeCompare", (3176.55, -466.73), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (594.59, -207.16), None, (("Curve", "Mesh to Curve.001", "Curve"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (1990.73, -703.95), None, (("Curve", "Mesh to Curve.002", "Curve"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (2942.59, -503.0), None, ()),
            "Evaluate on Domain": ("GeometryNodeFieldOnDomain", (1381.09, -483.93), None, (("Value", "Named Attribute", "Attribute"), )),
            "Evaluate on Domain.001": ("GeometryNodeFieldOnDomain", (1542.45, -500.54), None, (("Value", "Evaluate on Domain", "Value"), )),
            "Evaluate on Domain.002": ("GeometryNodeFieldOnDomain", (3349.16, -475.45), None, (("Value", "Compare", "Result"), )),
            "Fill Curve": ("GeometryNodeFillCurve", (3027.65, -164.82), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group Input": ("NodeGroupInput", (186.3, -234.81), None, ()),
            "Group Output": ("NodeGroupOutput", (3919.42, -311.81), None, (("Geometry", "Merge by Distance.001", "Geometry"), )),
            "Group.006": ("GeometryNodeGroup", (1370.05, -305.81), None, (("Input", "Separate Geometry.004", "Selection"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (2283.58, -270.31), None, (("Geometry", "Merge by Distance", "Geometry"), ("Geometry", "Repeat Input", "Geometry"), )),
            "Join Geometry.001": ("GeometryNodeJoinGeometry", (3245.8, -309.63), None, (("Geometry", "Fill Curve", "Mesh"), ("Geometry", "Repeat Output", "Geometry"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (2061.8, -262.48), None, (("Geometry", "Group.006", "Mesh"), ("Selection", "Boolean Math", "Boolean"), )),
            "Merge by Distance.001": ("GeometryNodeMergeByDistance", (3739.99, -289.53), None, (("Distance", "Group Input", "Distance"), ("Geometry", "Merge by Distance.002", "Geometry"), ("Selection", "Boolean Math.001", "Boolean"), )),
            "Merge by Distance.002": ("GeometryNodeMergeByDistance", (3443.45, -282.57), None, (("Geometry", "Join Geometry.001", "Geometry"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (2858.77, -177.32), None, (("Mesh", "Separate Geometry", "Selection"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (389.57, -217.89), None, (("Mesh", "Group Input", "Geometry"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (1785.72, -714.67), None, (("Mesh", "Separate Geometry.004", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1215.95, -478.13), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (796.55, -223.65), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Iterations", "Group Input", "Iterations"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (2483.58, -298.24), None, (("Geometry", "Join Geometry", "Geometry"), ("Top", "Group.006", "Top"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (2680.08, -143.05), None, (("Geometry", "Repeat Output", "Geometry"), ("Selection", "Repeat Output", "Top"), )),
            "Separate Geometry.004": ("GeometryNodeSeparateGeometry", (1132.7, -303.46), None, (("Geometry", "Repeat Input", "Geometry"), ("Selection", "Repeat Input", "Top"), )),
        }