from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPInternalCubicBeziersToWire(CustomGeometryGroup):
    _name = "SP - Internal Cubic Beziers to Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_internal_cubic_beziers_to_psychocurve", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        curve = tree.inputs.geometry("Curve")
        wire = tree.outputs.geometry("Wire")

        with g.Frame():
            curve_handle_positions = g.CurveHandlePositions().props(width=150.0)
            domain_size = g.DomainSize(geometry=curve, component="CURVE").props(hide=True, hide_outputs=["Spline Count"])
            integer_math = g.Index().o.index // 3
            reroute = g.Reroute(input=curve).props(width=19.0)
            reroute_1 = g.Reroute(input=domain_size.o.point_count).props(width=19.0)
            integer_math_1 = (integer_math % reroute_1).props(hide=True)
            sample_index = g.SampleIndex.point.vector(reroute, curve_handle_positions.o.left, ((integer_math + 1).props(hide=True) % reroute_1).props(hide=True)).props(hide=True)
            sample_index_1 = g.SampleIndex.point.vector(reroute, curve_handle_positions.o.right, integer_math_1).props(hide=True)
            index_switch = g.IndexSwitch.vector(g.Index().o.index % 3, (g.SampleIndex.point.vector(reroute, g.Position(), integer_math_1).props(hide=True), sample_index_1, sample_index))
        with g.Frame():
            integer_math_2 = domain_size.o.point_count * 3
            switch = g.SampleIndex.spline.boolean(curve, g.IsSplineCyclic()).props(hide=True).o.value.switch.geometry(g.MeshLine(integer_math_2 - 2).props(hide=True), g.MeshCircle(integer_math_2).props(hide=True))
        (
            (switch >> g.SetPosition(position=index_switch) >> g.StoreNamedAttribute.point.boolean(name="Endpoints", value=g.Compare.integer.equal(g.Index().o.index % 3, 0))).props(width=140.0)
            >> wire
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.004": ("FunctionNodeCompare", (1617.19, -479.95), None, (("A", "Integer Math.008", "Value"), )),
            "Curve Handle Positions": ("GeometryNodeInputCurveHandlePositions", (581.36, -325.17), "Frame.001", ()),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.18, -54.41), "Frame.001", (("Geometry", "Group Input", "Curve"), )),
            "Frame": ("NodeFrame", (668.65, 596.05), None, ()),
            "Frame.001": ("NodeFrame", (306.0, 201.91), None, ()),
            "Group Input": ("NodeGroupInput", (-128.74, 251.56), None, ()),
            "Group Output": ("NodeGroupOutput", (2202.48, 93.58), None, (("Wire", "Store Named Attribute", "Geometry"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1049.24, -236.84), "Frame.001", (("0", "Sample Index.002", "Value"), ("1", "Sample Index.004", "Value"), ("2", "Sample Index.003", "Value"), ("Index", "Integer Math.009", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (36.81, -518.8), "Frame.001", ()),
            "Index.002": ("GeometryNodeInputIndex", (1310.55, -525.05), None, ()),
            "Index.003": ("GeometryNodeInputIndex", (667.03, -85.96), "Frame.001", ()),
            "Integer Math.003": ("FunctionNodeIntegerMath", (213.94, -468.57), "Frame.001", (("Value", "Index.001", "Index"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (395.08, -469.07), "Frame.001", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (556.32, -488.77), "Frame.001", (("Value", "Integer Math.005", "Value"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (555.72, -524.96), "Frame.001", (("Value", "Integer Math.003", "Value"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (1464.68, -493.09), None, (("Value", "Index.002", "Index"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (837.59, -63.84), "Frame.001", (("Value", "Index.003", "Index"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (33.54, -211.31), "Frame", (("Value", "Domain Size", "Point Count"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (233.58, -104.26), "Frame", (("Value", "Integer Math.010", "Value"), )),
            "Is Spline Cyclic": ("GeometryNodeInputSplineCyclic", (30.13, -133.79), "Frame", ()),
            "Mesh Circle": ("GeometryNodeMeshCircle", (423.85, -238.46), "Frame", (("Vertices", "Integer Math.010", "Value"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (423.09, -189.23), "Frame", (("Count", "Integer Math.013", "Value"), )),
            "Position": ("GeometryNodeInputPosition", (650.12, -175.85), "Frame.001", ()),
            "Reroute.001": ("NodeReroute", (748.95, -293.89), "Frame.001", (("Input", "Group Input", "Curve"), )),
            "Reroute.002": ("NodeReroute", (485.48, -505.69), "Frame.001", (("Input", "Domain Size", "Point Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (229.09, -59.4), "Frame", (("Geometry", "Group Input", "Curve"), ("Value", "Is Spline Cyclic", "Cyclic"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (846.17, -254.83), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (847.87, -345.38), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.006", "Value"), ("Value", "Curve Handle Positions", "Left"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (847.49, -299.76), "Frame.001", (("Geometry", "Reroute.001", "Output"), ("Index", "Integer Math.007", "Value"), ("Value", "Curve Handle Positions", "Right"), )),
            "Set Position": ("GeometryNodeSetPosition", (1694.52, 133.19), None, (("Geometry", "Switch", "Output"), ("Position", "Index Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1942.91, 145.33), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Compare.004", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (606.27, -108.17), "Frame", (("False", "Mesh Line", "Mesh"), ("Switch", "Sample Index", "Value"), ("True", "Mesh Circle", "Mesh"), )),
        }