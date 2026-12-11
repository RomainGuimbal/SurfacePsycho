from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.FlattenCP import FlattenCP


class SPPrepareFlatPatchCP(CustomGeometryGroup):
    _name = "SP - Prepare FlatPatch CP"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_prepare_flatpatch_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to split into separate components")
        orient = tree.inputs.boolean("Orient", False)
        cp_flat_oriented = tree.outputs.geometry("CP Flat Oriented")
        cp_flat = tree.outputs.geometry("CP Flat")
        transform = tree.outputs.matrix("Transform")

        with g.Frame("Delete Interior Edges"):
            delete_geometry = (
                (geometry >> g.SeparateComponents()).props(width=140.0, hide_outputs=["Curve", "Grease Pencil", "Point Cloud", "Volume", "Instances"])
                >> g.DeleteGeometry.edge(selection=g.EdgeNeighbors() > 1)
            )
        _reroute = g.Reroute().props(label="Unordered", width=19.0)
        flatten_cp = FlattenCP(CP=delete_geometry, Orient=orient)
        combine_transform = g.CombineTransform(translation=flatten_cp.o.offset, rotation=g.AlignRotationToVector(vector=flatten_cp.o.normal).props(hide=True))

        flatten_cp >> cp_flat_oriented
        flatten_cp.o.cp_flat >> cp_flat
        combine_transform >> transform

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Align Rotation to Vector": ("FunctionNodeAlignRotationToVector", (523.72, -96.28), None, (("Vector", "Group.012", "Normal"), )),
            "Combine Transform": ("FunctionNodeCombineTransform", (696.19, -17.01), None, (("Rotation", "Align Rotation to Vector", "Rotation"), ("Translation", "Group.012", "Offset"), )),
            "Compare": ("FunctionNodeCompare", (195.72, -123.55), "Frame.004", (("A", "Edge Neighbors", "Face Count"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (404.26, -52.76), "Frame.004", (("Geometry", "Separate Components", "Mesh"), ("Selection", "Compare", "Result"), )),
            "Edge Neighbors": ("GeometryNodeInputMeshEdgeNeighbors", (30.08, -209.45), "Frame.004", ()),
            "Frame.004": ("NodeFrame", (-316.59, 94.8), None, ()),
            "Group Input": ("NodeGroupInput", (-516.61, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (870.74, 52.44), None, (("CP Flat", "Group.012", "CP Flat"), ("CP Flat Oriented", "Group.012", "CP Flat Oriented"), ("Transform", "Combine Transform", "Transform"), )),
            "Group.012": ("GeometryNodeGroup", (354.14, 33.77), None, (("CP", "Delete Geometry", "Geometry"), ("Orient", "Group Input", "Orient"), )),
            "Reroute": ("NodeReroute", (768.48, 45.37), None, ()),
            "Separate Components": ("GeometryNodeSeparateComponents", (194.43, -36.01), "Frame.004", (("Geometry", "Group Input", "Geometry"), )),
        }