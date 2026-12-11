from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.PROTOOsloAlgorithmFAIL import PROTOOsloAlgorithmFAIL
from nodebpy_lib.PROTOPrepareKnot import PROTOPrepareKnot
from nodebpy_lib.SPEvaluateNURBS import SPEvaluateNURBS
from nodebpy_lib.SPFractalIndex import SPFractalIndex
from nodebpy_lib.utils.SPMatrixViewer import SPMatrixViewer


class NURBSToBeziersSegmentTestBanch(CustomGeometryGroup):
    _name = "NURBS to Beziers segment test banch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.nurbs_to_beziers_segment_test_banch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        _resolution = tree.inputs.integer("Resolution", 16, min_value=1)
        degree = tree.inputs.integer("Degree", 2, min_value=1, max_value=50)
        enpoint = tree.inputs.boolean("Enpoint", True)
        _input = tree.inputs.float("Input", 0.5, min_value=0.0, max_value=1.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_matrix_viewer = SPMatrixViewer()
        curve_to_mesh = g.CurveToMesh(g.MeshToCurve(geometry))
        reroute = g.Reroute(input=geometry).props(width=19.0)
        with g.Frame("Clamp degree"):
            domain_size = (reroute >> g.DomainSize()).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            integer_math = g.Reroute(input=degree).props(width=19.0).o.output.min((domain_size.o.point_count - 1).props(hide=True)).props(hide=True)
        with g.Frame():
            integer_math_1 = domain_size.o.point_count + degree + 1
        reroute_1 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
        reroute_2 = g.Reroute(input=integer_math).props(width=19.0)
        reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        proto_prepare_knot = PROTOPrepareKnot(**{"Control Geometry": curve_to_mesh}, Count=g.Reroute(input=reroute_1.o.output).props(width=19.0), Degree=reroute_3, Clamped=enpoint).props(width=275.85)
        reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
        integer_math_2 = reroute_4.o.output + 1
        integer_math_3 = integer_math_2 * (reroute_1.o.output - reroute_3 + 1)
        points = g.Points(integer_math_3)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
        math_1 = g.Reroute(input=integer_math_3 - 1.0).props(label="Q", width=19.0).o.output - g.Reroute(input=reroute_5.o.output + 1.0).props(label="K", width=19.0)
        math_2 = math_1 + 1.0
        sp_fractal_index = SPFractalIndex(**{"Level 1 Length": math_2, "Level 2 Length": reroute_1})
        _reroute_7 = g.Reroute().props(width=19.0)
        _reroute_8 = g.Reroute().props(width=19.0)
        sample_index = g.SampleIndex.point.float(points, proto_prepare_knot.o.unique_knot, g.Index().o.index // integer_math_2)
        proto_oslo_algorithm_fail = PROTOOsloAlgorithmFAIL(Degree=reroute_5, **{"Current Knot Support": g.Reroute(input=proto_prepare_knot.o.knot_support).props(width=19.0), "Current Knot Count": integer_math_1, "Current Knot": g.Reroute(input=proto_prepare_knot.o.knot).props(width=19.0), "New Knot Support": points, "New Knot Count": integer_math_3, "New Knot": sample_index}).props(width=245.78)
        sp_evaluate_nurbs = SPEvaluateNURBS(**{"Control Geom": g.Reroute(input=curve_to_mesh.o.mesh).props(width=19.0), "CP Count": reroute_1, "CP Index": sp_fractal_index.o.level_2_index, "t Index": sp_fractal_index.o.level_1_index, "Parametric Space Geom": g.MeshLine(math_2).props(hide=True), "Basis support": proto_oslo_algorithm_fail}, Basis=proto_oslo_algorithm_fail.o.basis).props(width=245.36)
        with g.Frame():
            store_named_attribute = (sp_evaluate_nurbs >> g.StoreNamedAttribute.point.float(name="Endpoints", value=g.Compare.integer.equal(g.Index().o.index % reroute_6, 0))).props(width=140.0)
        join_geometry = g.JoinGeometry((store_named_attribute, geometry)).props(hide=True)

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (358.7, -116.76), "Frame", (("A", "Integer Math.002", "Value"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (1192.49, -88.94), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.37, -184.21), "Frame.001", (("Geometry", "Reroute.006", "Output"), )),
            "Frame": ("NodeFrame", (4047.35, -180.65), None, ()),
            "Frame.001": ("NodeFrame", (481.24, -386.38), None, ()),
            "Frame.002": ("NodeFrame", (789.88, -743.82), None, ()),
            "Group": ("GeometryNodeGroup", (2650.15, -521.48), None, (("Current Knot", "Reroute.012", "Output"), ("Current Knot Count", "Integer Math.004", "Value"), ("Current Knot Support", "Reroute.011", "Output"), ("Degree", "Reroute.004", "Output"), ("New Knot", "Sample Index.001", "Value"), ("New Knot Count", "Integer Math.009", "Value"), ("New Knot Support", "Points", "Points"), )),
            "Group Input": ("NodeGroupInput", (193.69, -252.3), None, ()),
            "Group Output": ("NodeGroupOutput", (5264.71, -155.95), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (3695.05, -265.92), None, (("Basis", "Group", "Basis"), ("Basis support", "Group", "Basis Support"), ("CP Count", "Reroute.009", "Output"), ("CP Index", "Group.002", "Level 2 Index"), ("Control Geom", "Reroute.018", "Output"), ("Parametric Space Geom", "Mesh Line.002", "Mesh"), ("t Index", "Group.002", "Level 1 Index"), )),
            "Group.002": ("GeometryNodeGroup", (3212.04, 279.51), None, (("Level 1 Length", "Math.010", "Value"), ("Level 2 Length", "Reroute.009", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (1635.05, 31.15), None, (("Clamped", "Group Input", "Enpoint"), ("Control Geometry", "Curve to Mesh", "Mesh"), ("Count", "Reroute.014", "Output"), ("Degree", "Reroute.001", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (3149.68, -593.85), None, ()),
            "Index": ("GeometryNodeInputIndex", (1319.71, -722.91), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (30.2, -174.89), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (188.24, -110.28), "Frame.001", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (338.09, -53.75), "Frame.001", (("Value", "Reroute.020", "Output"), ("Value#1", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (192.93, -149.05), "Frame", (("Value", "Index.001", "Index"), ("Value#1", "Reroute", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (30.39, -30.4), "Frame.002", (("Value", "Domain Size", "Point Count"), ("Value#1", "Group Input", "Degree"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (189.46, -31.21), "Frame.002", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (1319.29, -553.41), None, (("Value", "Reroute.009", "Output"), ("Value#1", "Reroute.001", "Output"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (1312.33, -809.58), None, (("Value", "Reroute.003", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (1539.22, -723.9), None, (("Value", "Index", "Index"), ("Value#1", "Integer Math.006", "Value"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1517.22, -1020.34), None, (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (1725.29, -938.97), None, (("Value", "Integer Math.006", "Value"), ("Value#1", "Integer Math.008", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (4854.36, -154.09), None, (("Geometry", "Group Input", "Geometry"), ("Geometry", "Store Named Attribute", "Geometry"), )),
            "Math.002": ("ShaderNodeMath", (2487.23, 17.26), None, (("Value", "Integer Math.009", "Value"), )),
            "Math.003": ("ShaderNodeMath", (2725.76, -10.76), None, (("Value", "Reroute.015", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Math.010": ("ShaderNodeMath", (2903.63, -38.02), None, (("Value", "Math.003", "Value"), )),
            "Math.015": ("ShaderNodeMath", (2487.38, -141.05), None, (("Value", "Reroute.004", "Output"), )),
            "Mesh Line.002": ("GeometryNodeMeshLine", (3160.26, -99.94), None, (("Count", "Math.010", "Value"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (1030.56, -99.44), None, (("Mesh", "Group Input", "Geometry"), )),
            "Points": ("GeometryNodePoints", (1940.02, -867.04), None, (("Count", "Integer Math.009", "Value"), )),
            "Reroute": ("NodeReroute", (3233.84, -443.95), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (1153.04, -329.26), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.003": ("NodeReroute", (1192.2, -436.22), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.004": ("NodeReroute", (2439.13, -449.86), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.005": ("NodeReroute", (2655.21, -183.24), None, (("Input", "Math.015", "Value"), )),
            "Reroute.006": ("NodeReroute", (414.97, -656.21), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (1244.66, -402.18), None, (("Input", "Domain Size", "Point Count"), )),
            "Reroute.011": ("NodeReroute", (2454.86, -544.66), None, (("Input", "Group.003", "Knot Support"), )),
            "Reroute.012": ("NodeReroute", (2433.33, -563.25), None, (("Input", "Group.003", "Knot"), )),
            "Reroute.014": ("NodeReroute", (1471.72, -225.71), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.015": ("NodeReroute", (2659.36, -53.84), None, (("Input", "Math.002", "Value"), )),
            "Reroute.018": ("NodeReroute", (1598.38, -300.96), None, (("Input", "Curve to Mesh", "Mesh"), )),
            "Reroute.020": ("NodeReroute", (158.39, -41.06), "Frame.001", (("Input", "Group Input", "Degree"), )),
            "Reroute.022": ("NodeReroute", (1064.35, -415.11), None, (("Input", "Integer Math.001", "Value"), )),
            "Reroute.103": ("NodeReroute", (3013.45, -691.93), None, ()),
            "Reroute.104": ("NodeReroute", (3015.87, -714.53), None, ()),
            "Sample Index.001": ("GeometryNodeSampleIndex", (2142.24, -654.97), None, (("Geometry", "Points", "Points"), ("Index", "Integer Math.007", "Value"), ("Value", "Group.003", "Unique Knot"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (571.83, -50.24), "Frame", (("Geometry", "Group.001", "Evaluated Geom"), ("Value", "Compare.002", "Result"), )),
        }