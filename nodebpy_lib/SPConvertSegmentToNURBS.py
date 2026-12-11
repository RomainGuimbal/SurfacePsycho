from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPArcToNURBS import SPArcToNURBS
from nodebpy_lib.SPEllipseArcToNURBS import SPEllipseArcToNURBS
from nodebpy_lib.SPNURBSCircle import SPNURBSCircle


class SPConvertSegmentToNURBS(CustomGeometryGroup):
    _name = "SP - Convert Segment to NURBS"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cvs = tree.inputs.geometry("CVs")
        segment_info = tree.inputs.bundle("Segment Info")
        as_beziers = tree.inputs.boolean("As Beziers", False, structure_type="SINGLE", force_non_field=True)
        cvs_1 = tree.outputs.geometry("CVs")

        reroute = g.Reroute(input=cvs).props(width=19.0)
        with g.Frame():
            _reroute_1 = g.Reroute().props(label="0 Bezier", width=19.0)
            _reroute_2 = g.Reroute().props(label="1 Nurbs", width=19.0)
            _reroute_3 = g.Reroute().props(label="2 Circle Arc", width=19.0)
            _reroute_4 = g.Reroute().props(label="3 Circle", width=19.0)
            _reroute_5 = g.Reroute().props(label="4 Ellipse Arc", width=19.0)
            _reroute_6 = g.Reroute().props(label="5 Ellipse", width=19.0)
        reroute_7 = g.Reroute(input=cvs).props(width=19.0)
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_nurbs_circle = SPNURBSCircle(Transform=scaled_basis.output, **{"As Beziers": as_beziers}).props(width=180.0)
        sp_arc_to_nurbs = SPArcToNURBS(CVs=reroute_7, Input=scaled_basis.output, **{"As Beziers": as_beziers}).props(width=180.0)
        sp_ellipse_arc_to_nurbs = SPEllipseArcToNURBS(CP=reroute_7, Input=scaled_basis.output, **{"As Beziers": as_beziers}).props(width=180.0)
        (
            g.IndexSwitch.geometry(segment_type.output, (reroute, reroute, sp_arc_to_nurbs, sp_nurbs_circle, g.Reroute(input=sp_ellipse_arc_to_nurbs.o.geometry).props(label="TODO", width=19.0), sp_nurbs_circle))
            >> cvs_1
        )
        _warning = g.Warning(show=g.Compare.integer.equal(segment_type.output, 4), message="Ellipse arcs not supported yet").props(width=218.47)

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (205.45, -184.64), None, (("A", "Separate Bundle.001", "Segment Type"), )),
            "Frame.004": ("NodeFrame", (349.87, 185.13), None, ()),
            "Group": ("GeometryNodeGroup", (-186.23, 91.86), None, (("As Beziers", "Group Input", "As Beziers"), ("Transform", "Separate Bundle.001", "Scaled Basis"), )),
            "Group Input": ("NodeGroupInput", (-988.96, 161.37), None, ()),
            "Group Output": ("NodeGroupOutput", (470.28, 0.0), None, (("CVs", "Index Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (-188.17, -47.38), None, (("As Beziers", "Group Input", "As Beziers"), ("CVs", "Reroute.007", "Output"), ("Input", "Separate Bundle.001", "Scaled Basis"), )),
            "Group.003": ("GeometryNodeGroup", (-185.81, -204.5), None, (("As Beziers", "Group Input", "As Beziers"), ("CP", "Reroute.007", "Output"), ("Input", "Separate Bundle.001", "Scaled Basis"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (197.41, 243.97), None, (("0", "Reroute", "Output"), ("1", "Reroute", "Output"), ("2", "Group.002", "CVs"), ("3", "Group", "CVs"), ("4", "Reroute.001", "Output"), ("5", "Group", "CVs"), ("Index", "Separate Bundle.001", "Segment Type"), )),
            "Reroute": ("NodeReroute", (148.23, 119.85), None, (("Input", "Group Input", "CVs"), )),
            "Reroute.001": ("NodeReroute", (44.3, -173.26), None, (("Input", "Group.003", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (35.21, -35.21), "Frame.004", ()),
            "Reroute.003": ("NodeReroute", (35.21, -69.21), "Frame.004", ()),
            "Reroute.005": ("NodeReroute", (35.21, -103.21), "Frame.004", ()),
            "Reroute.006": ("NodeReroute", (35.21, -137.21), "Frame.004", ()),
            "Reroute.007": ("NodeReroute", (-278.25, -215.72), None, (("Input", "Group Input", "CVs"), )),
            "Reroute.020": ("NodeReroute", (35.21, -171.21), "Frame.004", ()),
            "Reroute.021": ("NodeReroute", (35.21, -205.21), "Frame.004", ()),
            "Separate Bundle.001": ("NodeSeparateBundle", (-535.0, 98.94), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Warning": ("GeometryNodeWarning", (383.19, -187.16), None, (("Show", "Compare", "Result"), )),
        }