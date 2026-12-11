from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTOInset2(CustomGeometryGroup):
    _name = "PROTO inset 2"
    _tree_properties = {"default_group_node_width": 130, "node_tool_idname": "geometry.geometry_nodes_016", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.float("radius")
        (
            geometry
            >> g.SplitEdges()
            >> g.MeshToCurve()
            >> g.CurveToMesh(profile_curve=g.CurveCircle(radius=0.0013), scale=named_attribute.o.exists.switch.float(1.0, named_attribute.o.attribute), fill_caps=True)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Curve Circle.001": ("GeometryNodeCurvePrimitiveCircle", (152.06, -17.36), None, ()),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (334.64, 165.55), None, (("Curve", "Mesh to Curve.001", "Curve"), ("Profile Curve", "Curve Circle.001", "Curve"), ("Scale", "Switch", "Output"), )),
            "Group Input": ("NodeGroupInput", (-640.4, -2.95), None, ()),
            "Group Output": ("NodeGroupOutput", (513.9, 145.59), None, (("Geometry", "Curve to Mesh.001", "Mesh"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (-66.7, 137.61), None, (("Mesh", "Split Edges", "Mesh"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-37.72, -275.82), None, ()),
            "Split Edges": ("GeometryNodeSplitEdges", (-358.66, 63.57), None, (("Mesh", "Group Input", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (154.69, -140.33), None, (("Switch", "Named Attribute", "Exists"), ("True", "Named Attribute", "Attribute"), )),
        }