from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOJustExtrudeForATest(CustomGeometryGroup):
    _name = "PROTO just extrude for a test"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.geometry_nodes_017", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        compare = g.Compare.integer.equal(g.Index(), 0)
        (
            (geometry >> g.StoreNamedAttribute.point.float(selection=compare, name="Endpoints", value=1.0)).props(width=140.0)
            >> g.ExtrudeMesh.vertices(selection=compare, offset=g.Vector((0.0, -1.56, 0.0)))
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (-244.55, -116.35), None, (("A", "Index", "Index"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (376.81, 35.5), None, (("Mesh", "Store Named Attribute", "Geometry"), ("Offset", "Vector", "Vector"), ("Selection", "Compare", "Result"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (620.83, 15.97), None, (("Geometry", "Extrude Mesh", "Mesh"), )),
            "Index": ("GeometryNodeInputIndex", (-416.78, -163.56), None, ()),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (75.87, 76.7), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Vector": ("FunctionNodeInputVector", (145.56, -170.39), None, ()),
        }