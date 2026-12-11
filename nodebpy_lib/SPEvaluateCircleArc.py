from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcInfo import SPArcInfo
from nodebpy_lib.utils.math_utils.SPAreColinear import SPAreColinear


class SPEvaluateCircleArc(CustomGeometryGroup):
    _name = "SP - Evaluate Circle Arc"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_evaluate_circle_arc", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment_cp = tree.inputs.geometry("Segment CP")
        resolution = tree.inputs.integer("Resolution", 0)
        use_custom_t = tree.inputs.boolean("Use Custom t", False)
        custom_t_angle = tree.inputs.float("Custom t Angle", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="ANGLE")
        meshed_arc = tree.outputs.geometry("Meshed Arc")
        scaled_basis = tree.outputs.matrix("Scaled Basis")
        center = tree.outputs.vector("Center")
        radius = tree.outputs.float("Radius")

        sp_arc_info = SPArcInfo(Geometry=segment_cp).props(width=173.0)
        position = g.Position()
        rotate_vector = g.CombineXYZ(1.0).o.vector.rotate(g.CombineXYZ(z=custom_t_angle).o.vector.euler_to_rotation())
        sample_index = g.SampleIndex.point.vector(segment_cp, position)
        sample_index_1 = g.SampleIndex.point.vector(segment_cp, position, 1)
        sample_index_2 = g.SampleIndex.point.vector(segment_cp, position, 2)
        arc = g.Arc.points((resolution + 1).props(hide=True), sample_index, sample_index_1, sample_index_2)
        curve_to_mesh = arc >> g.CurveToMesh()
        set_position = g.SetPosition(geometry=curve_to_mesh, position=rotate_vector.transform(sp_arc_info.o.scaled_basis))
        with g.Frame():
            sp_are_colinear = SPAreColinear(_named_links=[("Vector", sample_index.o.value - sample_index_1), ("Vector", sample_index_2.o.value - sample_index_1)]).props(width=131.81)
            warning = g.Warning(show=sp_are_colinear, message="Arc control edges cannot be collinear").props(width=231.27)
        (
            warning.o.show.switch.geometry(use_custom_t.switch.geometry(curve_to_mesh, set_position))
            >> meshed_arc
        )

        sp_arc_info.o.scaled_basis >> scaled_basis
        arc.o.center >> center
        arc.o.radius >> radius