from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.CornerAngle import CornerAngle
from nodebpy_lib.PROTOOO import PROTOOO


class PROTOFrontMeshing(CustomGeometryGroup):
    _name = "PROTO front meshing"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.geometry_nodes_023", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        _corner_angle = CornerAngle(**{"Corner index": g.Index()}).props(width=293.64)
        capture = g.CaptureAttribute.point()
        capture.items.boolean(g.NamedAttribute.boolean("boundary points").o.attribute, "Attribute")
        store_named_attribute = (geometry >> g.MeshToCurve() >> g.FillCurve() >> g.StoreNamedAttribute.edge.boolean(name="boundary points", value=g.Compare.integer.equal(g.EdgeNeighbors(), 1))).props(width=140.0)
        repeat_zone = g.RepeatZone(10)
        geometry_2 = repeat_zone.items.geometry(store_named_attribute, "Geometry")
        done = repeat_zone.items.boolean(name="Done")
        protooo = PROTOOO(Geometry=geometry_2.current)
        (
            done.current.switch.geometry(protooo.o.geometry, geometry_2.current)
            >> geometry_2.next
        )
        (protooo.o.done | done.current).props(hide=True) >> done.next
        dual_mesh = g.DualMesh(mesh=geometry_2.result, keep_boundaries=True)
        _join_geometry = g.JoinGeometry((dual_mesh, g.DualMesh(mesh=dual_mesh, keep_boundaries=True))).props(hide=True)

        geometry_2.result >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (357.1, -98.23), None, (("Boolean", "Group.002", "Done"), ("Boolean#1", "Repeat Input", "Done"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-998.09, -427.35), None, (("Attribute", "Named Attribute", "Attribute"), )),
            "Compare": ("FunctionNodeCompare", (-829.28, -115.87), None, (("A", "Edge Neighbors", "Face Count"), )),
            "Dual Mesh": ("GeometryNodeDualMesh", (849.45, 20.71), None, (("Mesh", "Repeat Output", "Geometry"), )),
            "Dual Mesh.001": ("GeometryNodeDualMesh", (1025.22, 90.84), None, (("Mesh", "Dual Mesh", "Dual Mesh"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (-998.08, -193.32), None, ()),
            "Fill Curve": ("GeometryNodeFillCurve", (-679.24, 55.65), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (-444.9, -320.05), None, (("Corner index", "Index", "Index"), )),
            "Group Input": ("NodeGroupInput", (-1159.51, 6.03), None, ()),
            "Group Output": ("NodeGroupOutput", (1479.44, -89.11), None, (("Geometry", "Repeat Output", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (94.62, 30.71), None, (("Geometry", "Repeat Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (-623.55, -355.25), None, ()),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1207.45, -26.27), None, (("Geometry", "Dual Mesh", "Dual Mesh"), ("Geometry", "Dual Mesh.001", "Dual Mesh"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-888.96, 36.46), None, (("Mesh", "Group Input", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1191.6, -370.51), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (-156.25, -42.75), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (619.44, -80.5), None, (("Done", "Boolean Math", "Boolean"), ("Geometry", "Switch", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (-499.26, 73.11), None, (("Geometry", "Fill Curve", "Mesh"), ("Value", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (386.48, -146.17), None, (("False", "Group.002", "Geometry"), ("Switch", "Repeat Input", "Done"), ("True", "Repeat Input", "Geometry"), )),
        }