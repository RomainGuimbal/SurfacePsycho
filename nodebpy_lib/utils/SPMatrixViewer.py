import math
from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMatrixViewer(CustomGeometryGroup):
    _name = "SP - Matrix viewer"
    _color_tag = "OUTPUT"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_matrix_viewer", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        m_row_count = tree.inputs.integer("m (row count)", 3, min_value=2, max_value=1000)
        n_col_count = tree.inputs.integer("n (col count)", 3, min_value=2, max_value=1000)
        matrix = tree.inputs.float("Matrix", 0.0, hide_value=True)
        dual_mesh = tree.outputs.geometry("Dual Mesh")
        value = tree.outputs.float("Value", hide_value=True, attribute_domain="FACE")

        grid = g.Grid(size_x=m_row_count * 0.3, size_y=n_col_count * 0.3, vertices_x=m_row_count + 1, vertices_y=n_col_count + 1)
        transform_geometry = g.TransformGeometry(geometry=grid, rotation=(0.0, 0.0, math.pi / 2), scale=(-1.0, -1.0, 1.0)).props(width=140.0, hide=True)
        capture = g.CaptureAttribute.face(geometry=transform_geometry)
        value_1 = capture.items.float(matrix, "Value")

        capture.o.geometry >> dual_mesh
        value_1.output >> value