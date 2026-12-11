from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class SPMatrixFloatViewer(CustomGeometryGroup):
    _name = "SP - MatrixFloat viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 180}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        output = tree.inputs.bundle("Output")
        dual_mesh = tree.outputs.geometry("Dual Mesh")
        value = tree.outputs.float("Value", hide_value=True, attribute_domain="FACE")

        separate_bundle = g.SeparateBundle(output)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        rows = separate_bundle.items.integer("Rows", structure_type="SINGLE")
        collumns = separate_bundle.items.integer("Collumns", structure_type="SINGLE")
        values = separate_bundle.items.float("Values", structure_type="LIST")
        sp_matrix_viewer = SPMatrixViewer(**{"m (row count)": rows.output, "n (col count)": collumns.output}, Matrix=values.output[g.Index()])

        sp_matrix_viewer >> dual_mesh
        sp_matrix_viewer.o.value >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Get List Item.015": ("GeometryNodeListGetItem", (9.69, -35.93), None, (("Index", "Index.007", "Index"), ("List", "Separate Bundle.003", "Values"), )),
            "Group Input": ("NodeGroupInput", (-364.22, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (383.0, 0.0), None, (("Dual Mesh", "Group.031", "Dual Mesh"), ("Value", "Group.031", "Value"), )),
            "Group.031": ("GeometryNodeGroup", (183.0, 103.76), None, (("Matrix", "Get List Item.015", "Value"), ("m (row count)", "Separate Bundle.003", "Rows"), ("n (col count)", "Separate Bundle.003", "Collumns"), )),
            "Index.007": ("GeometryNodeInputIndex", (-164.22, -119.71), None, ()),
            "Separate Bundle.003": ("NodeSeparateBundle", (-156.35, 60.78), None, (("Bundle", "Group Input", "Output"), )),
        }