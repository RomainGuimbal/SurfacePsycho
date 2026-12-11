from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFilletContourIntern import SPFilletContourIntern
from nodebpy_lib.SPMeanLengthOfRowColumn import SPMeanLengthOfRowColumn
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPFilletTrimContour(CustomGeometryGroup):
    _name = "SP - Fillet Trim Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_fillet_trim_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        method = tree.inputs.menu("Method", "Distance (Fast)", optional_label=True)
        fillet = tree.inputs.float("Fillet", 0.1, min_value=0.0, max_value=10.0, subtype="FACTOR")
        continuity_level = tree.inputs.menu("Continuity Level", "G3", expanded=True, optional_label=True)
        tension = tree.inputs.float("Tension", 0.0, min_value=-10_000.0, max_value=10_000.0)
        influence = tree.inputs.float("Influence", 0.0, hide_value=True)
        with tree.inputs.panel("Advanced"):
            correct_ratio = tree.inputs.boolean("Correct Ratio", True, structure_type="SINGLE", force_non_field=True)
            scaling_method = tree.inputs.menu("Scaling Method", "Fit Contour", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Influence skip"):
            compare = g.Compare.float.equal(g.AttributeStatistic.point.float(geometry, attribute=influence).o.sum, 0.0, 0.0000001)
        with g.Frame("Create contour"):
            grid = g.Grid(vertices_x=2, vertices_y=2)
            store_named_attribute = ((grid >> g.SetPosition(position=grid.o.uv_map) >> g.DeleteGeometry.only_faces(domain="FACE") >> g.StoreNamedAttribute.point.float(name="Trim Contour", value=1.0)).props(width=140.0) >> g.StoreNamedAttribute.point.float(name="Endpoints", value=1.0)).props(width=140.0)
        with g.Frame("Influence from the 4 corners"):
            reroute = g.Reroute(input=influence).props(width=19.0)
            reroute_1 = g.Reroute(input=geometry).props(width=19.0)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": reroute_1})
            math_1 = sp_retrieve_grid_size.o.u_count - 1.0
            math_2 = g.Math.multiply(sp_retrieve_grid_size.o.u_count, sp_retrieve_grid_size.o.v_count).o.value - 1.0
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            index_switch = g.IndexSwitch.float(g.Index(), (g.SampleIndex.point.float(reroute_2, reroute), g.SampleIndex.point.float(reroute_2, reroute, math_1), g.SampleIndex.point.float(reroute_2, reroute, math_2 - math_1), g.SampleIndex.point.float(reroute_2, reroute, math_2)))
            capture = g.CaptureAttribute.point(geometry=store_named_attribute)
            value = capture.items.float(index_switch, "Value")
        menu_switch = g.MenuSwitch.integer(continuity_level, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4}).props(hide=True)
        reroute_3 = g.Reroute(input=g.MenuSwitch.boolean(scaling_method, {"Fit Contour": False, "UV": True}).o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=correct_ratio).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        reroute_6 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_7 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.float("Trim Contour").o.attribute > 0.5).props(hide=True)
        reroute_8 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        reroute_9 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        with g.Frame("Is there contour"):
            reroute_10 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            compare_1 = g.Compare.integer.equal(g.DomainSize(reroute_10).o.point_count, 0)
        reroute_11 = g.Reroute(input=compare_1.o.result.switch.geometry(reroute_10, capture.o.geometry).props(hide=True)).props(width=19.0)
        with g.Frame("Fit/UV"):
            position = g.Position()
            attribute_statistic = g.AttributeStatistic.point.vector(reroute_11, attribute=position).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Max", "Standard Deviation", "Variance"])
            switch = reroute_6.o.output.switch.vector((position.o.position - attribute_statistic.o.min) / attribute_statistic.o.range, position).props(label="fit/uv")
        with g.Frame():
            sp_mean_length_of_row_column = SPMeanLengthOfRowColumn(Input=reroute_8).props(width=308.73)
            combine_xyz = g.CombineXYZ(x=sp_mean_length_of_row_column.o.column_mean_length, y=sp_mean_length_of_row_column.o.row_mean_length)
            switch_1 = g.Reroute(input=reroute_5.o.output).props(width=19.0).o.output.switch.vector(switch, switch * combine_xyz)
        switch_2 = compare.o.result.switch.float(compare_1.o.result.switch.float(influence, value.output).props(hide=True), 1.0)
        switch_3 = reroute_7.o.output.switch.vector(attribute_statistic.o.range, (1.0, 1.0, 1.0)).props(label="fit/UV")
        reroute_12 = g.Reroute(input=switch_3).props(width=19.0)
        switch_4 = reroute_7.o.output.switch.vector(attribute_statistic.o.min, (0.0, 0.0, 0.0)).props(label="fit/UV")
        math_3 = (switch_2 * g.Compare.integer.not_equal(g.VertexNeighbors().o.vertex_count, 1)).props(hide=True)
        transform_geometry = ((SPFilletContourIntern(Fillet=fillet, **{"Continuity level": menu_switch.o.output, "Tension Offset": tension}, Influence=math_3, _named_links=[("Input", g.SetPosition(geometry=reroute_11, position=switch_1)), ("Input", method)]).props(width=215.87) >> g.StoreNamedAttribute.edge.float(name="Trim Contour", value=1.0)).props(width=140.0) >> g.TransformGeometry(translation=switch_4, scale=reroute_4.o.output.switch.vector(reroute_12, reroute_12.o.output / combine_xyz))).props(label="Transform back", width=140.0)
        join_geometry = g.JoinGeometry((reroute_8, transform_geometry))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (229.1, -56.25), "Frame.001", (("Attribute", "Position", "Position"), ("Geometry", "Reroute.012", "Output"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (30.12, -55.9), "Frame.010", (("Attribute", "Group Input", "Influence"), ("Geometry", "Group Input", "Geometry"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1205.41, -160.73), "Frame.003", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Index Switch", "Output"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (381.13, -54.65), "Frame.002", (("X", "Group.003", "Column mean length"), ("Y", "Group.003", "Row mean length"), )),
            "Compare": ("FunctionNodeCompare", (-136.14, 198.04), None, (("A", "Named Attribute", "Attribute"), )),
            "Compare.001": ("FunctionNodeCompare", (208.7, -67.29), "Frame.004", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (2578.41, -519.36), None, (("A", "Vertex Neighbors", "Vertex Count"), )),
            "Compare.007": ("FunctionNodeCompare", (206.86, -97.46), "Frame.010", (("A", "Attribute Statistic.001", "Sum"), )),
            "Delete Geometry": ("GeometryNodeDeleteGeometry", (358.11, -62.5), "Frame", (("Geometry", "Set Position.001", "Geometry"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (55.2, -58.82), "Frame.004", (("Geometry", "Reroute.007", "Output"), )),
            "Frame": ("NodeFrame", (-3.18, -1456.91), None, ()),
            "Frame.001": ("NodeFrame", (962.47, 393.8), None, ()),
            "Frame.002": ("NodeFrame", (1224.53, 627.88), None, ()),
            "Frame.003": ("NodeFrame", (-360.01, -480.14), None, ()),
            "Frame.004": ("NodeFrame", (540.43, -199.95), None, ()),
            "Frame.010": ("NodeFrame", (1919.12, -435.26), None, ()),
            "Grid": ("GeometryNodeMeshGrid", (30.19, -54.6), "Frame", ()),
            "Group": ("GeometryNodeGroup", (44.95, -487.08), "Frame.003", (("Mesh Grid", "Reroute.008", "Output"), )),
            "Group Input": ("NodeGroupInput", (-614.46, 24.44), None, ()),
            "Group Output": ("NodeGroupOutput", (4040.67, 168.13), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Group.003": ("GeometryNodeGroup", (30.03, -58.89), "Frame.002", (("Input", "Reroute.009", "Output"), )),
            "Group.005": ("GeometryNodeGroup", (2936.29, -97.6), None, (("Continuity level", "Menu Switch.001", "Output"), ("Fillet", "Group Input", "Fillet"), ("Influence", "Math.004", "Value"), ("Input", "Set Position", "Geometry"), ("Input#1", "Group Input", "Method"), ("Tension Offset", "Group Input", "Tension"), )),
            "Index": ("GeometryNodeInputIndex", (1002.84, -261.71), "Frame.003", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (1005.23, -326.87), "Frame.003", (("0", "Sample Index", "Value"), ("1", "Sample Index.002", "Value"), ("2", "Sample Index.003", "Value"), ("3", "Sample Index.004", "Value"), ("Index", "Index", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (3869.87, 147.0), None, (("Geometry", "Reroute.009", "Output"), ("Geometry", "Transform Geometry", "Geometry"), )),
            "Math": ("ShaderNodeMath", (332.24, -389.76), "Frame.003", (("Value", "Group", "U Count"), )),
            "Math.001": ("ShaderNodeMath", (233.28, -720.67), "Frame.003", (("Value", "Group", "U Count"), ("Value#1", "Group", "V Count"), )),
            "Math.002": ("ShaderNodeMath", (391.83, -719.58), "Frame.003", (("Value", "Math.001", "Value"), )),
            "Math.003": ("ShaderNodeMath", (577.88, -579.23), "Frame.003", (("Value", "Math.002", "Value"), ("Value#1", "Math", "Value"), )),
            "Math.004": ("ShaderNodeMath", (2765.21, -377.31), None, (("Value", "Switch.003", "Output"), ("Value#1", "Compare.002", "Result"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-245.18, -103.07), None, (("Menu", "Group Input", "Scaling Method"), )),
            "Menu Switch.001": ("GeometryNodeMenuSwitch", (-336.05, -336.48), None, (("Menu", "Group Input", "Continuity Level"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-304.28, 160.87), None, ()),
            "Position": ("GeometryNodeInputPosition", (30.05, -204.3), "Frame.001", ()),
            "Reroute": ("NodeReroute", (723.31, -35.46), "Frame.002", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (1010.65, 590.12), None, (("Input", "Reroute.005", "Output"), )),
            "Reroute.002": ("NodeReroute", (657.99, -195.21), "Frame.003", (("Input", "Group Input", "Influence"), )),
            "Reroute.003": ("NodeReroute", (668.84, -166.35), "Frame.003", (("Input", "Reroute.008", "Output"), )),
            "Reroute.004": ("NodeReroute", (165.72, 64.03), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.005": ("NodeReroute", (675.33, 391.22), None, (("Input", "Group Input", "Correct Ratio"), )),
            "Reroute.006": ("NodeReroute", (1700.68, 67.02), None, (("Input", "Reroute.004", "Output"), )),
            "Reroute.007": ("NodeReroute", (35.21, -41.06), "Frame.004", (("Input", "Reroute.010", "Output"), )),
            "Reroute.008": ("NodeReroute", (35.21, -166.76), "Frame.003", (("Input", "Group Input", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (351.34, -11.77), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.010": ("NodeReroute", (294.95, 5.37), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.011": ("NodeReroute", (1991.78, 68.34), None, (("Input", "Reroute.006", "Output"), )),
            "Reroute.012": ("NodeReroute", (1180.13, -31.35), None, (("Input", "Switch.001", "Output"), )),
            "Reroute.013": ("NodeReroute", (2338.12, 363.11), None, (("Input", "Switch.008", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (769.3, -36.16), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (758.87, -245.81), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Index", "Math", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (754.17, -445.95), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Index", "Math.003", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (745.12, -654.94), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Index", "Math.002", "Value"), ("Value", "Reroute.002", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (115.04, 7.27), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Set Position": ("GeometryNodeSetPosition", (2577.64, 66.3), None, (("Geometry", "Reroute.012", "Output"), ("Position", "Switch", "Output"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (194.15, -35.8), "Frame", (("Geometry", "Grid", "Mesh"), ("Position", "Grid", "UV Map"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3290.93, -35.55), None, (("Geometry", "Group.005", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (522.07, -41.25), "Frame", (("Geometry", "Delete Geometry", "Geometry"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (686.03, -41.25), "Frame", (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Switch": ("GeometryNodeSwitch", (768.32, -30.09), "Frame.002", (("False", "Switch.007", "Output"), ("Switch", "Reroute", "Output"), ("True", "Vector Math.003", "Vector"), )),
            "Switch.001": ("GeometryNodeSwitch", (993.81, -233.91), None, (("False", "Reroute.007", "Output"), ("Switch", "Compare.001", "Result"), ("True", "Capture Attribute", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (1633.34, -399.19), None, (("False", "Group Input", "Influence"), ("Switch", "Compare.001", "Result"), ("True", "Capture Attribute", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (2579.55, -358.95), None, (("False", "Switch.002", "Output"), ("Switch", "Compare.007", "Result"), )),
            "Switch.007": ("GeometryNodeSwitch", (787.63, -97.72), "Frame.001", (("False", "Vector Math.002", "Vector"), ("Switch", "Reroute.006", "Output"), ("True", "Position", "Position"), )),
            "Switch.008": ("GeometryNodeSwitch", (2055.42, 219.76), None, (("False", "Attribute Statistic", "Range"), ("Switch", "Reroute.011", "Output"), )),
            "Switch.009": ("GeometryNodeSwitch", (2555.6, 466.94), None, (("False", "Reroute.013", "Output"), ("Switch", "Reroute.005", "Output"), ("True", "Vector Math", "Vector"), )),
            "Switch.010": ("GeometryNodeSwitch", (2282.12, 175.5), None, (("False", "Attribute Statistic", "Min"), ("Switch", "Reroute.011", "Output"), )),
            "Transform Geometry": ("GeometryNodeTransform", (3672.67, 70.38), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Scale", "Switch.009", "Output"), ("Translation", "Switch.010", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (2376.99, 354.02), None, (("Vector", "Reroute.013", "Output"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (445.56, -61.78), "Frame.001", (("Vector", "Position", "Position"), ("Vector#1", "Attribute Statistic", "Min"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (619.44, -64.87), "Frame.001", (("Vector", "Vector Math.001", "Vector"), ("Vector#1", "Attribute Statistic", "Range"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (578.31, -53.85), "Frame.002", (("Vector", "Switch.007", "Output"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Vertex Neighbors": ("GeometryNodeInputMeshVertexNeighbors", (2409.94, -544.29), None, ()),
        }