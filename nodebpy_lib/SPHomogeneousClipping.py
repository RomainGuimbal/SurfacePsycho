from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder, muted
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.HomogeneousPosition import HomogeneousPosition


class SPHomogeneousClipping(CustomGeometryGroup):
    _name = "SP - Homogeneous Clipping"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_homogeneous_clipping", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        to_clip_cp = tree.inputs.geometry("To Clip CP")
        lmin_max = tree.inputs.vector("Lmin/max", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        vector = tree.outputs.vector("Vector")
        min = tree.outputs.float("Min")
        max = tree.outputs.float("Max")
        no_clip = tree.outputs.boolean("No Clip")
        viewer = tree.outputs.geometry("Viewer")

        reroute = g.Reroute(input=to_clip_cp).props(width=19.0)
        with g.Frame("last index"):
            domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = (domain_size.o.point_count - 1).props(hide=True)
        with g.Frame("uniform param"):
            math_1 = (g.Index().o.index / integer_math).props(hide=True)
        reroute_1 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        vector_math = lmin_max.dot(HomogeneousPosition().props(width=223.57).o.vector)
        with g.Frame("Are ends above"):
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            compare = vector_math > 0.0
            sample_index = g.SampleIndex.point.boolean(reroute_4, compare)
            sample_index_1 = g.SampleIndex.point.boolean(reroute_4, compare, reroute_1)
        combine_xyz = g.CombineXYZ(x=math_1, y=vector_math, z=1.0).props(label="Ei")
        reroute_5 = g.Reroute(input=sample_index.o.value).props(width=19.0)
        with g.Frame("Clip left"):
            vector_math_1 = combine_xyz.o.vector.point.at().cross(combine_xyz).props(label="L_0,i").cross((0.0, 1.0, 0.0)).props(label="Vi")
            math_2 = (vector_math_1.x / vector_math_1.z).props(label="To cartesian")
            with g.Frame("Valid sol"):
                with g.Frame("in range"):
                    boolean_math = ((math_2 < 1.0).props(hide=True) & (math_2 > 0.0).props(hide=True)).props(hide=True)
                boolean_math_1 = (boolean_math & g.Compare.integer.not_equal(g.Index(), 0).props(hide=True)).props(hide=True)
            attribute_statistic = g.AttributeStatistic.point.float(reroute_3, boolean_math_1, math_2).props(hide_outputs=["Mean", "Median", "Sum", "Max", "Range", "Standard Deviation", "Variance"])
            switch = reroute_5.o.output.switch.float(attribute_statistic.o.min)
        reroute_6 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
        with g.Frame("Clip right"):
            reroute_7 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            vector_math_2 = combine_xyz.o.vector.point.at(reroute_7).cross(combine_xyz).props(label="L_n,i").cross((0.0, 1.0, 0.0)).props(label="Vi")
            math_3 = (vector_math_2.x / vector_math_2.z).props(label="To cartesian")
            with g.Frame("Valid sol"):
                with g.Frame("in range"):
                    boolean_math_2 = ((math_3 < 1.0).props(hide=True) & (math_3 > 0.0).props(hide=True)).props(hide=True)
                boolean_math_3 = (boolean_math_2 & g.Compare.integer.not_equal(g.Index(), reroute_7).props(hide=True)).props(hide=True)
            attribute_statistic_1 = g.AttributeStatistic.point.float(reroute_3, boolean_math_3, math_3).props(hide_outputs=["Mean", "Median", "Sum", "Min", "Range", "Standard Deviation", "Variance"])
            compare_1 = g.Compare.float.equal(0.0, attribute_statistic_1.o.max, 0.0).props(label="Accounts for no valid sol", width=166.51)
            switch_1 = (reroute_6.o.output | compare_1).props(hide=True).switch.float(attribute_statistic_1.o.max, 1.0)
        with g.Frame("viewer"):
            with g.Frame():
                join_geometry = g.JoinGeometry((g.MeshLine.end_points(2, (0.0, 0.0, 1.0), (1.0, 0.0, 1.0)), g.MeshLine.end_points(2, (0.0, -0.2, 1.0), (0.0, 0.2, 1.0))))
            reroute_8 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame():
                domain_size_1 = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
                points = g.Points(count=domain_size_1.o.point_count, position=g.SampleIndex.point.vector(reroute_9, g.CombineXYZ(math_2), g.Index()), radius=0.001)
                points_1 = g.Points(count=domain_size_1.o.point_count, position=g.SampleIndex.point.vector(reroute_9, g.CombineXYZ(math_3), g.Index()), radius=0.001)
            string_to_curves = g.StringToCurves(string="M", size=0.1, align_x="Center", align_y="Bottom", pivot_point="Bottom Left").props(width=190.0, hide=True)
            string_to_curves_1 = g.StringToCurves(string="m", size=0.1, align_x="Center", align_y="Bottom", pivot_point="Bottom Left").props(width=190.0, hide=True)
            with g.Frame():
                delete_geometry = (
                    g.SetPosition(geometry=reroute_8, position=combine_xyz)
                    >> g.ConvexHull()
                    >> g.DeleteGeometry.only_faces(domain="FACE")
                )
                join_geometry_1 = g.JoinGeometry((g.MeshToPoints(mesh=delete_geometry, radius=0.0), delete_geometry))
            with g.Frame("Sol"):
                combine_xyz_1 = g.CombineXYZ(x=switch, z=1.0)
                points_2 = g.Points(position=combine_xyz_1, radius=0.01)
                combine_xyz_2 = g.CombineXYZ(x=switch_1, z=1.0)
                points_3 = g.Points(position=combine_xyz_2, radius=0.01)
            transform_geometry = g.TransformGeometry(geometry=string_to_curves_1, translation=combine_xyz_1).props(width=140.0)
            transform_geometry_1 = g.TransformGeometry(geometry=string_to_curves, translation=combine_xyz_2).props(width=140.0)
            join_geometry_2 = g.JoinGeometry((join_geometry, transform_geometry, points_3, muted(points), points_2, muted(points_1), join_geometry_1, transform_geometry_1))
        (reroute_5.o.output & reroute_6).props(hide=True) >> no_clip

        combine_xyz >> vector
        switch >> min
        switch_1 >> max
        join_geometry_2 >> viewer