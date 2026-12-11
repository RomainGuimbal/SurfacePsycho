from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPEvaluateNURBSAW(CustomGeometryGroup):
    _name = "SP - Evaluate NURBS [A, w]"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_evaluate_nurbs_a_w_", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        cp_count = tree.inputs.integer("CP Count", 0, structure_type="SINGLE", force_non_field=True)
        cp_index = tree.inputs.integer("CP Index", 0)
        t_index = tree.inputs.integer("t Index", 0)
        parametric_space_geom = tree.inputs.geometry("Parametric Space Geom")
        basis_support = tree.inputs.geometry("Basis support", description="Size : Parametric P Count x CP Count")
        basis = tree.inputs.float("Basis", 0.0)
        evaluated_geom = tree.outputs.geometry("Evaluated Geom")
        a = tree.outputs.vector("A")
        w = tree.outputs.float("w")

        capture = g.CaptureAttribute.point(geometry=basis_support)
        basis_1 = capture.items.float(basis, "Basis")
        index = g.Index()
        integer_math = g.Index().o.index * cp_count
        reroute = g.Reroute(input=parametric_space_geom).props(width=19.0)
        reroute_1 = g.Reroute(input=capture.o.geometry).props(width=19.0)
        reroute_2 = g.Reroute(input=t_index).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute_1, basis_1.output.point.total(reroute_2), integer_math)
        sample_index_1 = g.SampleIndex.point.float(reroute, sample_index, index)
        vector_math = g.SampleIndex.point.vector(control_geom, g.Position(), cp_index).o.value * basis_1.output
        sample_index_2 = g.SampleIndex.point.vector(reroute, g.SampleIndex.point.vector(reroute_1, vector_math.point.total(reroute_2), integer_math), index)
        viewer = g.Viewer()
        viewer.items.geometry(reroute_1, "Geometry")
        viewer.items.float(basis, "Value")

        reroute >> evaluated_geom
        sample_index_2 >> a
        sample_index_1 >> w