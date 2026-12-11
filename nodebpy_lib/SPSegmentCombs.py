from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcOrCircleCombs import SPArcOrCircleCombs
from nodebpy_lib.SPBezierSegmentComb import SPBezierSegmentComb
from nodebpy_lib.SPEllipseComb import SPEllipseComb
from nodebpy_lib.SPNURBSSegmentComb import SPNURBSSegmentComb


class SPSegmentCombs(CustomGeometryGroup):
    _name = "SP - Segment Combs"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_segment_combs", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_geom = tree.inputs.geometry("Meshed Geom")
        cp = tree.inputs.geometry("CP")
        segment_info = tree.inputs.bundle("Segment Info")
        arcs_info = tree.inputs.bundle("Arcs Info")
        combs_parameters = tree.inputs.bundle("Combs Parameters")
        combs = tree.outputs.geometry("Combs")

        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        resolution = separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        knot = separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        separate_bundle_1 = g.SeparateBundle(arcs_info)
        center = separate_bundle_1.items.vector("Center")
        radius = separate_bundle_1.items.float("Radius")
        basis = separate_bundle_1.items.matrix("Basis")
        scaled_basis = separate_bundle_1.items.matrix("Scaled Basis")
        a_radius = separate_bundle_1.items.float("a radius")
        b_radius = separate_bundle_1.items.float("b radius")
        separate_bundle_2 = g.SeparateBundle(combs_parameters)
        combs_1 = separate_bundle_2.items.boolean("Combs")
        scale = separate_bundle_2.items.float("Scale")
        outer_curve = separate_bundle_2.items.boolean("Outer Curve")
        compress = separate_bundle_2.items.boolean("Compress")
        sp_arc_or_circle_combs = SPArcOrCircleCombs(**{"Meshed Arc or Circle": meshed_geom}, Center=center.output, Radius=radius.output, Scale=scale.output, **{"Outer Curve": outer_curve.output}, Compress=compress.output).props(width=227.82)
        sp_ellipse_comb = SPEllipseComb(Meshed=meshed_geom, Basis=basis.output, **{"Scaled Basis": scaled_basis.output}, a=a_radius.output, b=b_radius.output, Scale=scale.output, **{"Outer Curve": outer_curve.output}, Compress=compress.output).props(width=220.81)
        sp_bezier_segment_comb = SPBezierSegmentComb(**{"Meshed Bezier Segment": meshed_geom, "Segment CP": cp, "Segment Info": segment_info}, Scale=scale.output, **{"Outer Curve": outer_curve.output}, Compress=compress.output).props(width=234.05, warning_propagation="ERRORS")
        sp_nurbs_segment_comb = SPNURBSSegmentComb(**{"Meshed Segment": meshed_geom}, CP=cp, Degree=degree.output, **{"Knot Support": knot_support.output}, Knot=knot.output, Resolution=resolution.output, Clamped=clamped.output, Cyclic=cyclic.output, **{"Min Parameter": min_parameter.output, "Max Parameter": max_parameter.output}, Scale=scale.output, **{"Outer Curve": outer_curve.output}, Compress=compress.output).props(width=232.98)
        index_switch = g.IndexSwitch.geometry(segment_type.output, (sp_bezier_segment_comb, sp_nurbs_segment_comb, sp_arc_or_circle_combs, sp_arc_or_circle_combs, sp_ellipse_comb, sp_ellipse_comb))
        combs_1.output.switch.geometry(true=index_switch) >> combs

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-995.24, 1.08), None, ()),
            "Group Output": ("NodeGroupOutput", (699.53, 0.0), None, (("Combs", "Switch.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-67.14, -571.52), None, (("Center", "Separate Bundle.001", "Center"), ("Compress", "Separate Bundle.002", "Compress"), ("Meshed Arc or Circle", "Group Input", "Meshed Geom"), ("Outer Curve", "Separate Bundle.002", "Outer Curve"), ("Radius", "Separate Bundle.001", "Radius"), ("Scale", "Separate Bundle.002", "Scale"), )),
            "Group.003": ("GeometryNodeGroup", (-65.69, -792.91), None, (("Basis", "Separate Bundle.001", "Basis"), ("Compress", "Separate Bundle.002", "Compress"), ("Meshed", "Group Input", "Meshed Geom"), ("Outer Curve", "Separate Bundle.002", "Outer Curve"), ("Scale", "Separate Bundle.002", "Scale"), ("Scaled Basis", "Separate Bundle.001", "Scaled Basis"), ("a", "Separate Bundle.001", "a radius"), ("b", "Separate Bundle.001", "b radius"), )),
            "Group.006": ("GeometryNodeGroup", (-63.0, 39.18), None, (("Compress", "Separate Bundle.002", "Compress"), ("Meshed Bezier Segment", "Group Input", "Meshed Geom"), ("Outer Curve", "Separate Bundle.002", "Outer Curve"), ("Scale", "Separate Bundle.002", "Scale"), ("Segment CP", "Group Input", "CP"), ("Segment Info", "Group Input", "Segment Info"), )),
            "Group.012": ("GeometryNodeGroup", (-63.31, -195.62), None, (("CP", "Group Input", "CP"), ("Clamped", "Separate Bundle", "Clamped"), ("Compress", "Separate Bundle.002", "Compress"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Meshed Segment", "Group Input", "Meshed Geom"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Outer Curve", "Separate Bundle.002", "Outer Curve"), ("Resolution", "Separate Bundle", "Resolution"), ("Scale", "Separate Bundle.002", "Scale"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (281.84, -126.62), None, (("0", "Group.006", "Combs Curves"), ("1", "Group.012", "Output"), ("2", "Group.001", "Curve"), ("3", "Group.001", "Curve"), ("4", "Group.003", "Geometry"), ("5", "Group.003", "Geometry"), ("Index", "Separate Bundle", "Segment Type"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-659.85, 391.8), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-486.82, -672.64), None, (("Bundle", "Group Input", "Arcs Info"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (-497.96, -293.31), None, (("Bundle", "Group Input", "Combs Parameters"), )),
            "Switch.001": ("GeometryNodeSwitch", (499.82, 31.99), None, (("Switch", "Separate Bundle.002", "Combs"), ("True", "Index Switch.003", "Output"), )),
        }