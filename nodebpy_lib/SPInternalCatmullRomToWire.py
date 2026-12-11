from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCatmullRomToBezier import SPCatmullRomToBezier


class SPInternalCatmullRomToWire(CustomGeometryGroup):
    _name = "SP - Internal Catmull-Rom to Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_internal_cubic_beziers_to_psychocurve", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve = tree.inputs.geometry("Curve")
        wire = tree.outputs.geometry("Wire")

        domain_size = g.DomainSize(geometry=curve, component="CURVE").props(hide=True, hide_outputs=["Spline Count"])
        integer_math = g.Index().o.index // 3
        integer_math_1 = integer_math + 2
        integer_math_2 = integer_math - 1
        integer_math_3 = integer_math + 1
        sample_index = g.SampleIndex.spline.boolean(curve, g.IsSplineCyclic()).props(hide=True)
        with g.Frame():
            integer_math_4 = domain_size.o.point_count * 3
            switch = sample_index.o.value.switch.geometry(g.MeshLine(integer_math_4 - 2).props(hide=True), g.MeshCircle(integer_math_4).props(hide=True))
        with g.Frame():
            reroute = g.Reroute(input=integer_math_2).props(width=19.0)
            reroute_1 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            integer_math_5 = reroute.o.output.min((reroute_1.o.output - 1).props(hide=True)).props(hide=True).max(0).props(hide=True)
            switch_1 = sample_index.o.value.switch.integer(integer_math_5, (reroute.o.output % reroute_1).props(hide=True))
        with g.Frame():
            reroute_2 = g.Reroute(input=integer_math_1).props(width=19.0)
            reroute_3 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            integer_math_6 = reroute_2.o.output.min((reroute_3.o.output - 1).props(hide=True)).props(hide=True).max(0).props(hide=True)
            switch_2 = sample_index.o.value.switch.integer(integer_math_6, (reroute_2.o.output % reroute_3).props(hide=True))
        with g.Frame():
            reroute_4 = g.Reroute(input=integer_math_3).props(width=19.0)
            reroute_5 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            integer_math_7 = reroute_4.o.output.min((reroute_5.o.output - 1).props(hide=True)).props(hide=True).max(0).props(hide=True)
            switch_3 = sample_index.o.value.switch.integer(integer_math_7, (reroute_4.o.output % reroute_5).props(hide=True))
        with g.Frame():
            position = g.Position()
            reroute_6 = g.Reroute(input=curve).props(width=19.0)
            sp_catmull_rom_to_bezier = SPCatmullRomToBezier(**{"P0'": g.SampleIndex.point.vector(reroute_6, position, switch_1).props(hide=True), "P1'": g.SampleIndex.point.vector(reroute_6, position, integer_math).props(hide=True), "P2'": g.SampleIndex.point.vector(reroute_6, position, switch_3).props(hide=True), "P3'": g.SampleIndex.point.vector(reroute_6, position, switch_2).props(hide=True)}).props(width=280.0)
            index_switch = g.IndexSwitch.vector(g.Index().o.index % 3, (sp_catmull_rom_to_bezier.o.p0, sp_catmull_rom_to_bezier.o.p1, sp_catmull_rom_to_bezier.o.p2))
        (
            (switch >> g.SetPosition(position=index_switch) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.Index().o.index % 3, 0))).props(width=140.0)
            >> wire
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.004": ("FunctionNodeCompare", (2643.61, -19.41), None, (("A", "Integer Math.008", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (461.27, 252.57), None, (("Geometry", "Group Input", "Curve"), )),
            "Frame": ("NodeFrame", (1289.12, 503.47), None, ()),
            "Frame.001": ("NodeFrame", (566.47, 55.06), None, ()),
            "Frame.002": ("NodeFrame", (1311.35, 167.82), None, ()),
            "Frame.005": ("NodeFrame", (567.07, -391.47), None, ()),
            "Frame.006": ("NodeFrame", (570.65, -187.94), None, ()),
            "Group Input": ("NodeGroupInput", (-128.74, 251.56), None, ()),
            "Group Output": ("NodeGroupOutput", (3075.25, 144.71), None, (("Wire", "Store Named Attribute", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (424.96, -169.96), "Frame.002", (("P0'", "Sample Index.006", "Value"), ("P1'", "Sample Index.007", "Value"), ("P2'", "Sample Index.005", "Value"), ("P3'", "Sample Index.008", "Value"), )),
            "Index Switch.001": ("GeometryNodeIndexSwitch", (752.04, -95.12), "Frame.002", (("0", "Group.003", "P0"), ("1", "Group.003", "P1"), ("2", "Group.003", "P2"), ("Index", "Integer Math.003", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (389.88, -79.77), "Frame.002", ()),
            "Index.002": ("GeometryNodeInputIndex", (2336.96, -64.51), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (-47.33, -173.72), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (191.62, -150.29), "Frame.001", (("Value", "Reroute", "Output"), ("Value#1", "Reroute.004", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (351.91, -317.82), None, (("Value", "Integer Math.028", "Value"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (554.44, -30.24), "Frame.002", (("Value", "Index.001", "Index"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (351.91, -26.4), None, (("Value", "Integer Math.028", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (231.62, -70.29), "Frame.001", (("Value", "Reroute", "Output"), ("Value#1", "Integer Math.007", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (232.58, -106.48), "Frame.001", (("Value", "Integer Math.005", "Value"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (71.62, -90.29), "Frame.001", (("Value", "Reroute.004", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (2491.09, -32.54), None, (("Value", "Index.002", "Index"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (29.99, -120.37), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (232.95, -30.11), "Frame", (("Value", "Integer Math.010", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (191.03, -174.32), "Frame.005", (("Value", "Reroute.002", "Output"), ("Value#1", "Reroute.005", "Output"), )),
            "Integer Math.016": ("FunctionNodeIntegerMath", (232.82, -61.13), "Frame.005", (("Value", "Reroute.002", "Output"), ("Value#1", "Integer Math.018", "Value"), )),
            "Integer Math.017": ("FunctionNodeIntegerMath", (230.43, -96.94), "Frame.005", (("Value", "Integer Math.016", "Value"), )),
            "Integer Math.018": ("FunctionNodeIntegerMath", (78.22, -83.53), "Frame.005", (("Value", "Reroute.005", "Output"), )),
            "Integer Math.019": ("FunctionNodeIntegerMath", (351.91, -184.97), None, (("Value", "Integer Math.028", "Value"), )),
            "Integer Math.020": ("FunctionNodeIntegerMath", (187.45, -150.08), "Frame.006", (("Value", "Reroute.007", "Output"), ("Value#1", "Reroute.008", "Output"), )),
            "Integer Math.021": ("FunctionNodeIntegerMath", (227.45, -51.97), "Frame.006", (("Value", "Reroute.007", "Output"), ("Value#1", "Integer Math.023", "Value"), )),
            "Integer Math.022": ("FunctionNodeIntegerMath", (227.45, -90.08), "Frame.006", (("Value", "Integer Math.021", "Value"), )),
            "Integer Math.023": ("FunctionNodeIntegerMath", (67.45, -90.08), "Frame.006", (("Value", "Reroute.008", "Output"), )),
            "Integer Math.028": ("FunctionNodeIntegerMath", (117.39, -133.05), None, (("Value", "Index.003", "Index"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (595.13, 424.77), None, ()),
            "Mesh Circle": ("GeometryNodeMeshCircle", (423.22, -164.31), "Frame", (("Vertices", "Integer Math.010", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (422.46, -115.08), "Frame", (("Count", "Integer Math.013", "Value"), )),
            "Position.001": ("GeometryNodeInputPosition", (30.1, -159.57), "Frame.002", ()),
            "Reroute": ("NodeReroute", (35.21, -61.33), "Frame.001", (("Input", "Integer Math.004", "Value"), )),
            "Reroute.002": ("NodeReroute", (35.21, -35.21), "Frame.005", (("Input", "Integer Math.002", "Value"), )),
            "Reroute.003": ("NodeReroute", (189.55, -139.76), "Frame.002", (("Input", "Group Input", "Curve"), )),
            "Reroute.004": ("NodeReroute", (52.26, -85.63), "Frame.001", (("Input", "Domain Size", "Point Count"), )),
            "Reroute.005": ("NodeReroute", (51.07, -75.81), "Frame.005", (("Input", "Domain Size", "Point Count"), )),
            "Reroute.007": ("NodeReroute", (35.21, -36.64), "Frame.006", (("Input", "Integer Math.019", "Value"), )),
            "Reroute.008": ("NodeReroute", (52.86, -61.14), "Frame.006", (("Input", "Domain Size", "Point Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (814.58, 402.44), None, (("Geometry", "Group Input", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (238.53, -360.24), "Frame.002", (("Geometry", "Reroute.003", "Output"), ("Index", "Switch.004", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (238.53, -262.34), "Frame.002", (("Geometry", "Reroute.003", "Output"), ("Index", "Switch.001", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (238.53, -311.29), "Frame.002", (("Geometry", "Reroute.003", "Output"), ("Index", "Integer Math.028", "Value"), ("Value", "Position.001", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (238.53, -409.19), "Frame.002", (("Geometry", "Reroute.003", "Output"), ("Index", "Switch.003", "Output"), ("Value", "Position.001", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (2477.49, 298.88), None, (("Geometry", "Switch", "Output"), ("Position", "Index Switch.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (2873.29, 194.18), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Compare.004", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (605.64, -34.02), "Frame", (("False", "Mesh Line", "Mesh"), ("Switch", "Sample Index", "Value"), ("True", "Mesh Circle", "Mesh"), )),
            "Switch.001": ("GeometryNodeSwitch", (441.62, -30.29), "Frame.001", (("False", "Integer Math.006", "Value"), ("Switch", "Sample Index", "Value"), ("True", "Integer Math", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (441.03, -54.32), "Frame.005", (("False", "Integer Math.017", "Value"), ("Switch", "Sample Index", "Value"), ("True", "Integer Math.015", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (437.45, -30.08), "Frame.006", (("False", "Integer Math.022", "Value"), ("Switch", "Sample Index", "Value"), ("True", "Integer Math.020", "Value"), )),
        }