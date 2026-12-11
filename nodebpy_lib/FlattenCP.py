from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPFlatten import SPFlatten
from nodebpy_lib.utils.SPOrientBack import SPOrientBack
from nodebpy_lib.utils.math_utils.SPMeanPlaneOfCurve import SPMeanPlaneOfCurve


class FlattenCP(CustomGeometryGroup):
    _name = "Flatten CP"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 110, "node_tool_idname": "geometry.flatten_cp", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp = tree.inputs.geometry("CP")
        orient = tree.inputs.boolean("Orient", False, structure_type="SINGLE", force_non_field=True)
        cp_flat_oriented = tree.outputs.geometry("CP Flat Oriented")
        cp_flat = tree.outputs.geometry("CP Flat")
        offset = tree.outputs.vector("Offset")
        normal = tree.outputs.vector("Normal")

        mesh_to_curve = g.MeshToCurve(cp)
        with g.Frame():
            separate_geometry = g.SeparateGeometry.spline(mesh_to_curve, g.Compare.integer.equal(g.Index(), 0).props(hide=True))
            compare = (g.DomainSize(geometry=separate_geometry.o.selection, component="CURVE").props(hide=True).o.point_count < 3).props(hide=True)
            _warning = g.Warning(show=compare, message="First wire must have 3 points minimum").props(width=231.16)
        with g.Frame():
            for_each = g.ForEachGeometryElementZone.curve(geometry=mesh_to_curve)
            offset_1 = for_each.main_items.vector(name="Offset")
            normal_1 = for_each.main_items.vector(name="Normal")
            for_each.generated_items.geometry(name="Geometry")
            sp_mean_plane_of_curve = SPMeanPlaneOfCurve(Geometry=for_each.input.o.element).props(width=203.37)
            sp_mean_plane_of_curve >> offset_1.input
            sp_mean_plane_of_curve.o.normal >> normal_1.input
            attribute_statistic = g.AttributeStatistic.spline.vector(for_each.output, attribute=offset_1.output).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
            with g.Frame("Flip"):
                compare_1 = (normal_1.output.point.at().props(hide=True).dot(normal_1.output).props(hide=True) < 0.0).props(hide=True)
                switch = compare_1.switch.vector(normal_1.output, (normal_1.output * -1.0).props(hide=True)).props(hide=True)
            attribute_statistic_1 = g.AttributeStatistic.spline.vector(for_each.output, attribute=switch).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Range", "Standard Deviation", "Variance"])
            compare_2 = g.Compare(a=attribute_statistic_1.o.sum, b=(0.0, 0.0, 0.0), operation="EQUAL", data_type="VECTOR", mode="ELEMENT").props(hide=True)
            switch_1 = compare_2.o.result.switch.vector(attribute_statistic_1.o.sum, attribute_statistic_1.o.max).props(hide=True)
            vector_math = switch_1.normalize().props(hide=True)
        reroute = g.Reroute(input=attribute_statistic.o.mean).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=g.Reroute(input=orient).props(width=19.0).o.output).props(width=19.0).o.output).props(width=19.0)
        reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
        (
            reroute_2.o.output.switch.vector((0.0, 0.0, 0.0), g.Reroute(input=reroute.o.output).props(width=19.0))
            >> offset
        )
        reroute_3 = g.Reroute(input=vector_math).props(width=19.0)
        sp_flatten = SPFlatten(Geometry=g.Reroute(input=g.Reroute(input=cp).props(width=19.0).o.output).props(width=19.0), Orient=reroute_1, Offset=reroute, Normal=reroute_3).props(width=171.69)
        (
            SPOrientBack(Input=sp_flatten, Orient=reroute_1, Offset=reroute, Normal=reroute_3)
            >> cp_flat_oriented
        )
        (
            reroute_2.o.output.switch.vector((0.0, 0.0, 1.0), g.Reroute(input=reroute_3.o.output).props(width=19.0))
            >> normal
        )

        sp_flatten >> cp_flat

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (1237.0, -30.29), "Frame", (("Attribute", "For Each Geometry Element Output", "Offset"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (1233.61, -190.85), "Frame", (("Attribute", "Switch.003", "Output"), ("Geometry", "For Each Geometry Element Output", "Geometry"), )),
            "Compare": ("FunctionNodeCompare", (1422.05, -258.23), "Frame", (("A", "Attribute Statistic.001", "Sum"), )),
            "Compare.001": ("FunctionNodeCompare", (200.08, -39.85), "Frame.001", (("A", "Vector Math.001", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (739.0, -95.16), "Frame.002", (("A", "Domain Size", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (187.23, -124.56), "Frame.002", (("A", "Index", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (571.71, -87.03), "Frame.002", (("Geometry", "Separate Geometry", "Selection"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (30.12, -43.63), "Frame.001", (("Value", "For Each Geometry Element Output", "Normal"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.42, -126.54), "Frame", (("Geometry", "Mesh to Curve.004", "Curve"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (408.76, -118.65), "Frame", (("Normal", "Group.002", "Normal"), ("Offset", "Group.002", "Offset"), )),
            "Frame": ("NodeFrame", (-778.24, 292.24), None, ()),
            "Frame.001": ("NodeFrame", (621.53, -288.18), "Frame", ()),
            "Frame.002": ("NodeFrame", (-1227.71, -333.0), None, ()),
            "Group Input": ("NodeGroupInput", (-1581.6, 56.13), None, ()),
            "Group Output": ("NodeGroupOutput", (1711.88, 48.44), None, (("CP Flat", "Group.003", "Geometry"), ("CP Flat Oriented", "Group.006", "Output"), ("Normal", "Switch.001", "Output"), ("Offset", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (185.59, -131.45), "Frame", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Group.003": ("GeometryNodeGroup", (1252.27, 94.1), None, (("Geometry", "Reroute.006", "Output"), ("Normal", "Reroute.004", "Output"), ("Offset", "Reroute.005", "Output"), ("Orient", "Reroute.002", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (1485.86, 302.06), None, (("Input", "Group.003", "Geometry"), ("Normal", "Reroute.004", "Output"), ("Offset", "Reroute.005", "Output"), ("Orient", "Reroute.002", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (30.07, -97.84), "Frame.002", ()),
            "Mesh to Curve.004": ("GeometryNodeMeshToCurve", (-1184.19, -103.14), None, (("Mesh", "Group Input", "CP"), )),
            "Reroute": ("NodeReroute", (1238.78, -236.03), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.001": ("NodeReroute", (1247.35, -214.15), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (972.93, -14.46), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.003": ("NodeReroute", (1248.0, -184.02), None, (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (941.65, -63.87), None, (("Input", "Vector Math", "Vector"), )),
            "Reroute.005": ("NodeReroute", (954.37, -45.81), None, (("Input", "Attribute Statistic", "Mean"), )),
            "Reroute.006": ("NodeReroute", (798.79, -233.37), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.007": ("NodeReroute", (890.35, 328.35), None, (("Input", "Reroute.008", "Output"), )),
            "Reroute.008": ("NodeReroute", (-816.85, 324.1), None, (("Input", "Group Input", "Orient"), )),
            "Reroute.009": ("NodeReroute", (-1192.75, -248.67), None, (("Input", "Group Input", "CP"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (400.54, -30.36), "Frame.002", (("Geometry", "Mesh to Curve.004", "Curve"), ("Selection", "Compare.004", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (1458.65, 19.98), None, (("Switch", "Reroute.003", "Output"), ("True", "Reroute.001", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1460.94, -207.8), None, (("Switch", "Reroute.003", "Output"), ("True", "Reroute", "Output"), )),
            "Switch.002": ("GeometryNodeSwitch", (1419.09, -300.27), "Frame", (("False", "Attribute Statistic.001", "Sum"), ("Switch", "Compare", "Result"), ("True", "Attribute Statistic.001", "Max"), )),
            "Switch.003": ("GeometryNodeSwitch", (388.76, -66.49), "Frame.001", (("False", "For Each Geometry Element Output", "Normal"), ("Switch", "Compare.001", "Result"), ("True", "Vector Math.002", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1415.43, -339.49), "Frame", (("Vector", "Switch.002", "Output"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (34.67, -80.36), "Frame.001", (("Vector", "Evaluate at Index", "Value"), ("Vector#1", "For Each Geometry Element Output", "Normal"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (207.05, -88.18), "Frame.001", (("Vector", "For Each Geometry Element Output", "Normal"), )),
            "Warning": ("GeometryNodeWarning", (909.78, -48.31), "Frame.002", (("Show", "Compare.003", "Result"), )),
        }