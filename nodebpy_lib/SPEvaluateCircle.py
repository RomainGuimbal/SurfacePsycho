from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCircleInfo import SPCircleInfo


class SPEvaluateCircle(CustomGeometryGroup):
    _name = "SP - Evaluate Circle"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_evaluate_circle", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        resolution = tree.inputs.integer("Resolution", 32, min_value=3)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t_angle = tree.inputs.float("Custom t Angle", 0.0, min_value=-10_000.0, max_value=10_000.0)
        mesh = tree.outputs.geometry("Mesh")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        center = tree.outputs.vector("Center")
        raduis = tree.outputs.float("Raduis")

        sp_circle_info = SPCircleInfo(Input=segment_cp).props(width=218.21)
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t_angle).o.vector.euler_to_rotation())
        transform_geometry = g.TransformGeometry(geometry=g.MeshCircle(resolution), transform=sp_circle_info.o.scaled_basis, mode="Matrix").props(width=140.0)
        set_position = g.SetPosition(geometry=transform_geometry, position=rotate_vector.transform(sp_circle_info.o.scaled_basis))
        (
            sp_circle_info.o.are_cp_collinear.switch.geometry(use_custom_t.switch.geometry(transform_geometry, set_position)).props(hide=True)
            >> mesh
        )

        sp_circle_info >> scaled_basis
        sp_circle_info.o.center >> center
        sp_circle_info.o.raduis >> raduis