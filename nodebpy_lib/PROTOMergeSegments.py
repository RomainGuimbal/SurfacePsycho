from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOMergeSegments(CustomGeometryGroup):
    _name = "PROTO - Merge segments"
    _tree_properties = {"default_group_node_width": 170, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        curve_to_mesh = (
            geometry
            >> g.RealizeInstances()
            >> g.MergeByDistance()
            >> g.MeshToCurve()
            >> g.CurveToMesh()
        )
        reroute = g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0)
        (
            g.MeshCircle(g.DomainSize(reroute).o.point_count - 1)
            >> g.TransferAttributes(source=reroute, attribute_names=g.GetAttributeNames(reroute).props(hide=True), pattern_mode="Exact")
            >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.Index(), 0), name="Endpoints", value=True)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (1226.5, -266.28), None, (("A", "Index", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (193.85, -36.26), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (560.53, 137.87), None, (("Geometry", "Reroute", "Output"), )),
            "Get Attribute Names": ("GeometryNodeGetAttributeNames", (751.41, -363.62), None, (("Geometry", "Reroute", "Output"), )),
            "Group Input": ("NodeGroupInput", (-465.91, -68.22), None, ()),
            "Group Output": ("NodeGroupOutput", (1738.44, -134.24), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (1038.87, -320.38), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (739.19, 44.75), None, (("Value", "Domain Size", "Point Count"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (-121.94, -72.84), None, (("Geometry", "Realize Instances", "Geometry"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (767.6, 175.0), None, (("Vertices", "Integer Math", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (37.53, -66.18), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-292.58, -70.57), None, (("Geometry", "Group Input", "Geometry"), )),
            "Reroute": ("NodeReroute", (419.45, -135.86), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1468.46, -56.79), None, (("Geometry", "Transfer Attributes", "Target"), ("Selection", "Compare", "Result"), )),
            "Transfer Attributes": ("GeometryNodeTransferAttributes", (1066.3, -7.44), None, (("Attribute Names", "Get Attribute Names", "Names"), ("Source", "Reroute", "Output"), ("Target", "Mesh Circle", "Mesh"), )),
        }