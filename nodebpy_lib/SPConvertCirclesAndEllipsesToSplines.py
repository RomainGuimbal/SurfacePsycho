from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPBezierCircleFromMatrixInversion import SPBezierCircleFromMatrixInversion
from nodebpy_lib.SPCircleInfo import SPCircleInfo
from nodebpy_lib.SPNURBSCircle import SPNURBSCircle
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator


class SPConvertCirclesAndEllipsesToSplines(CustomGeometryGroup):
    _name = "SP - Convert Circles and Ellipses to Splines"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 280, "node_tool_idname": "geometry.sp_convert_circles_and_ellipses_to_splines", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        curve_type = tree.inputs.menu("Curve Type", "Bezier", expanded=True, optional_label=True)
        degree = tree.inputs.integer("Degree", 6, min_value=1, max_value=16)
        segment_count = tree.inputs.integer("Segment Count", 6, min_value=1, max_value=11)
        geometry_1 = tree.outputs.geometry("Geometry")

        closure_zone = g.ClosureZone()
        closure_zone.inputs.integer("Index")
        segment = closure_zone.inputs.geometry("Segment")
        segment_info = closure_zone.inputs.bundle("Segment Info")
        closure_zone.inputs.integer("Segment Count")
        geometry_2 = closure_zone.outputs.geometry("Geometry")
        with g.Frame():
            menu_switch = g.MenuSwitch.integer(curve_type, {"Bezier": 0, "NURBS": 1})
            _reroute = g.Reroute().props(label="Weighted NURBS", width=19.0)
            _reroute_1 = g.Reroute().props(label="B-Spline", width=19.0)
        with g.Frame():
            boolean_math = (g.Compare.integer.equal(menu_switch.o.output, 0).props(hide=True).o.result & (degree > 11)).props(hide=True)
            _warning = g.Warning.warning(boolean_math, "Expect Inaccuracy with degree above 10").props(width=252.72)
        mesh_island = g.MeshIsland()
        reroute_2 = g.Reroute(input=segment.output).props(width=19.0)
        sp_circle_info = SPCircleInfo(Input=reroute_2).props(width=254.23)
        sp_bezier_circle_from_matrix_inversion = SPBezierCircleFromMatrixInversion(**{"Segment Degree": degree, "Segment Count": segment_count}, Transform=sp_circle_info.o.scaled_basis).props(width=319.07)
        index_switch = g.IndexSwitch.geometry(menu_switch.o.output, (sp_bezier_circle_from_matrix_inversion, SPNURBSCircle(Transform=sp_circle_info.o.scaled_basis).props(width=226.26), None))
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        points = g.Points(g.SampleIndex.point.integer(geometry, mesh_island.o.island_count).props(hide=True)).props(hide=True)
        for_each = g.ForEachGeometryElementZone(geometry=points)
        mesh = for_each.generated_items.geometry(name="Mesh")
        with g.Frame("Isolate wire"):
            separate_geometry = g.SeparateGeometry.point(geometry, g.Compare.integer.equal(for_each.index, mesh_island.o.island_index).props(hide=True))
        separate_bundle = g.SeparateBundle(segment_info.output)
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
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        index_switch_1 = g.IndexSwitch.geometry(segment_type.output, (reroute_3, reroute_3, reroute_3, index_switch, reroute_3, reroute_3, reroute_3))
        index_switch_1 >> geometry_2.input
        sp_prepare_wire = SPPrepareWire(Wire=separate_geometry.o.selection).props(width=259.48)
        merge_by_distance = (
            SPSegmentIterator(**{"Wire Control Geom": sp_prepare_wire}, Closure=closure_zone.closure, Clamped=sp_prepare_wire.o.clamped).props(width=160.0)
            >> g.MergeByDistance(selection=g.NamedAttribute.boolean("Endpoints").o.attribute, distance=0.00001)
        )
        merge_by_distance >> mesh.input

        mesh.output >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (204.37, -79.62), "Frame", (("Boolean", "Compare.002", "Result"), ("Boolean#1", "Compare.001", "Result"), )),
            "Closure Input": ("NodeClosureInput", (-571.89, 223.92), None, ()),
            "Closure Output": ("NodeClosureOutput", (897.51, 258.14), None, (("Geometry", "Index Switch", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (30.43, -30.24), "Frame", (("A", "Group Input", "Degree"), )),
            "Compare.002": ("FunctionNodeCompare", (203.91, -42.97), "Frame", (("A", "Menu Switch.001", "Output"), )),
            "Compare.006": ("FunctionNodeCompare", (30.3, -40.06), "Frame.006", (("A", "For Each Geometry Element Input", "Index"), ("B", "Mesh Island.003", "Island Index"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (613.37, -833.02), None, (("Geometry", "Points.003", "Points"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1986.43, -826.8), None, (("Mesh", "Merge by Distance", "Geometry"), )),
            "Frame": ("NodeFrame", (-678.71, -428.29), None, ()),
            "Frame.003": ("NodeFrame", (-810.33, -187.94), None, ()),
            "Frame.006": ("NodeFrame", (799.94, -758.82), None, ()),
            "Group": ("GeometryNodeGroup", (29.11, -159.96), None, (("Transform", "Group.009", "Scaled Basis"), )),
            "Group Input": ("NodeGroupInput", (-1181.0, -566.29), None, ()),
            "Group Output": ("NodeGroupOutput", (2251.09, -840.47), None, (("Geometry", "For Each Geometry Element Output", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (1092.91, -853.98), None, (("Wire", "Separate Geometry.003", "Selection"), )),
            "Group.008": ("GeometryNodeGroup", (17.66, 40.65), None, (("Segment Count", "Group Input", "Segment Count"), ("Segment Degree", "Group Input", "Degree"), ("Transform", "Group.009", "Scaled Basis"), )),
            "Group.009": ("GeometryNodeGroup", (-284.86, -75.14), None, (("Input", "Reroute.003", "Output"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (727.35, 160.97), None, (("0", "Reroute", "Output"), ("1", "Reroute", "Output"), ("2", "Reroute", "Output"), ("3", "Index Switch.001", "Output"), ("4", "Reroute", "Output"), ("5", "Reroute", "Output"), ("6", "Reroute", "Output"), ("Index", "Separate Bundle", "Segment Type"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (488.84, 24.64), None, (("0", "Group.008", "Output"), ("1", "Group", "CVs"), ("Index", "Menu Switch.001", "Output"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (103.54, -30.36), "Frame.003", (("Menu", "Group Input", "Curve Type"), )),
            "Merge by Distance": ("GeometryNodeMergeByDistance", (1769.16, -874.19), None, (("Geometry", "SP - Segment Iterator", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Mesh Island.003": ("GeometryNodeInputMeshIsland", (215.98, -744.73), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (1477.28, -1050.03), None, ()),
            "Points.003": ("GeometryNodePoints", (440.73, -929.89), None, (("Count", "Sample Index.003", "Value"), )),
            "Reroute": ("NodeReroute", (659.94, 154.99), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.003": ("NodeReroute", (-311.59, 159.56), None, (("Input", "Closure Input", "Segment"), )),
            "Reroute.005": ("NodeReroute", (36.65, -186.26), "Frame.003", ()),
            "Reroute.006": ("NodeReroute", (35.21, -156.8), "Frame.003", ()),
            "SP - Segment Iterator": ("GeometryNodeGroup", (1456.9, -805.8), None, (("Clamped", "Group.005", "Clamped"), ("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group.005", "Wire"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (441.52, -879.26), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Mesh Island.003", "Island Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-287.58, 120.03), None, (("Bundle", "Closure Input", "Segment Info"), )),
            "Separate Geometry.003": ("GeometryNodeSeparateGeometry", (42.24, -99.17), "Frame.006", (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare.006", "Result"), )),
            "Warning": ("GeometryNodeWarning", (373.7, -40.64), "Frame", (("Show", "Boolean Math.001", "Boolean"), )),
        }