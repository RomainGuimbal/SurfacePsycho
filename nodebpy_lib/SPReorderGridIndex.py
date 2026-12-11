from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRotateGridIndex import SPRotateGridIndex
from nodebpy_lib.utils.SPRetrieveUnorderedGridSize import SPRetrieveUnorderedGridSize
from nodebpy_lib.utils.SPSmoothShadingPassThrough import SPSmoothShadingPassThrough
from nodebpy_lib.utils.index_utils.SPFlipGridIndex import SPFlipGridIndex


class SPReorderGridIndex(CustomGeometryGroup):
    _name = "SP - Reorder Grid Index"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_reorder_grid_index", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        with tree.inputs.panel("Advanced", default_closed=True):
            rotate_uv = tree.inputs.menu("Rotate UV", "0°", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
            flip_uv = tree.inputs.boolean("Flip UV", False, structure_type="SINGLE", force_non_field=True)
            orientation_from_mesh = tree.inputs.boolean("Orientation from Mesh", True, description="Preserve the normal orientation of the grid mesh rather than following the indices", structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")

        position = g.Position()
        reroute = g.Reroute(input=flip_uv).props(width=19.0)
        reroute_1 = g.Reroute(input=rotate_uv).props(width=19.0)
        reroute_2 = g.Reroute(input=geometry).props(width=19.0)
        reroute_3 = g.Reroute(input=orientation_from_mesh).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        with g.Frame("Add face on grid if no face and 2*2"):
            reroute_4 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            domain_size = g.DomainSize(reroute_4)
            boolean_math = (g.Compare.integer.equal(domain_size.o.point_count, 4).o.result & g.Compare.integer.equal(domain_size.o.face_count, 0)).props(hide=True)
            sample_index = g.SampleIndex.point.vector(g.MeshToCurve(separate_geometry.o.inverted).props(hide=True), g.Position(), g.IndexSwitch.integer(g.Index(), (0, 1, 3, 2)))
            switch = boolean_math.switch.geometry(reroute_4, g.SetPosition(geometry=g.Grid(vertices_x=2, vertices_y=2), position=sample_index))
        reroute_5 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        reroute_6 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
        reroute_7 = g.Reroute(input=switch).props(width=19.0)
        reroute_8 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
        sp_retrieve_unordered_grid_size = SPRetrieveUnorderedGridSize(Input=reroute_8).props(width=268.18)
        reroute_9 = g.Reroute(input=sp_retrieve_unordered_grid_size.o.short_side_count).props(width=19.0)
        reroute_10 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame("Vertex type"):
            vertex_neighbors = g.VertexNeighbors()
            compare = g.Compare.integer.equal(vertex_neighbors.o.face_count, 1).props(label="corner")
            compare_1 = (vertex_neighbors.o.face_count < 4).props(label="contour")
        with g.Frame("4 corners"):
            accumulate_field = g.AccumulateField.point.integer(compare)
            compare_2 = g.Compare.integer.equal(accumulate_field.o.trailing, 0)
            compare_3 = g.Compare.integer.equal(accumulate_field.o.trailing, 1)
            compare_4 = g.Compare.integer.equal(accumulate_field.o.trailing, 2)
            compare_5 = g.Compare.integer.equal(accumulate_field.o.trailing, 3)
        with g.Frame("Distances from 1st corner"):
            index = g.Index()
            reroute_11 = g.Reroute(input=compare.o.result).props(width=19.0)
            integer_math = g.IntegerMath.multiply(index, (reroute_11.o.output & compare_3).props(hide=True)).props(hide=True)
            accumulate_field_1 = integer_math.o.value.point.total()
            integer_math_1 = g.IntegerMath.multiply(index, (reroute_11.o.output & compare_4).props(hide=True)).props(hide=True)
            accumulate_field_2 = integer_math_1.o.value.point.total()
            integer_math_2 = g.IntegerMath.multiply(index, (reroute_11.o.output & compare_5).props(hide=True)).props(hide=True)
            accumulate_field_3 = integer_math_2.o.value.point.total()
            shortest_edge_paths = g.ShortestEdgePaths(end_vertex=(reroute_11.o.output & compare_2).props(hide=True), edge_cost=compare_1).props(width=140.0)
        with g.Frame("Distance of each corners from 3 corners"):
            reroute_12 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            sample_index_1 = g.SampleIndex.point.integer(reroute_12, accumulate_field_2).props(hide=True)
            sample_index_2 = g.SampleIndex.point.integer(reroute_12, accumulate_field_1).props(hide=True)
            sample_index_3 = g.SampleIndex.point.integer(reroute_12, accumulate_field_3).props(hide=True)
            reroute_13 = g.Reroute(input=shortest_edge_paths.o.total_cost).props(width=19.0)
            sample_index_4 = g.SampleIndex.point.integer(reroute_12, reroute_13, sample_index_1).props(hide=True)
            sample_index_5 = g.SampleIndex.point.integer(reroute_12, reroute_13, sample_index_2).props(hide=True)
            sample_index_6 = g.SampleIndex.point.integer(reroute_12, reroute_13, sample_index_3).props(hide=True)
        compare_6 = (sample_index_5 > sample_index_4).props(hide=True)
        compare_7 = (sample_index_4 > sample_index_6).props(hide=True)
        compare_8 = (sample_index_5 > sample_index_6).props(hide=True)
        with g.Frame("Closest corner from corner 0"):
            integer_math_3 = g.IntegerMath(value=(compare_6 & (~compare_7).props(hide=True)).props(hide=True), value_001=g.IntegerMath.multiply((compare_8 & compare_7).props(hide=True), 2))
        with g.Frame("2nd Closest corner from corner 0"):
            compare_9 = g.Compare.integer.equal(compare_6, compare_8)
            compare_10 = g.Compare.integer.equal(compare_8, compare_7)
            integer_math_4 = g.IntegerMath.multiply((compare_9.o.result & (~compare_10.o.result).props(hide=True)).props(hide=True), 2)
            integer_math_5 = g.IntegerMath(value=integer_math_4, value_001=(compare_9.o.result & compare_10).props(hide=True))
        with g.Frame("Edge from corner 0 to adjacent corners"):
            index_1 = g.Index()
            reroute_14 = g.Reroute(input=sample_index_1.o.value).props(width=19.0)
            reroute_15 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            reroute_16 = g.Reroute(input=sample_index_3.o.value).props(width=19.0)
            reroute_17 = g.Reroute(input=shortest_edge_paths.o.next_vertex_index).props(width=19.0)
            index_switch = g.IndexSwitch.integer(integer_math_5, (reroute_15, reroute_14, reroute_16)).props(label="Sort side")
            edge_paths_to_selection = g.EdgePathsToSelection(start_vertices=g.Compare.integer.equal(index_1, index_switch).props(hide=True), next_vertex_index=reroute_17).props(width=150.0)
            index_switch_1 = g.IndexSwitch.integer(integer_math_3, (reroute_15, reroute_14, reroute_16)).props(label="Sort side")
            compare_11 = index_switch <= index_switch_1
            edge_paths_to_selection_1 = g.EdgePathsToSelection(start_vertices=g.Compare.integer.equal(index_1, index_switch_1).props(hide=True), next_vertex_index=reroute_17).props(width=150.0)
        with g.Frame("New indexing"):
            reroute_18 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
            with g.Frame("propagation direction 1 (short side)"):
                capture = g.CaptureAttribute.point(geometry=reroute_18, selection=edge_paths_to_selection)
                repeat_zone = g.RepeatZone(sp_retrieve_unordered_grid_size.o.short_side_count - 1)
                geometry_2 = repeat_zone.items.geometry(capture.o.geometry, "Geometry")
                result = repeat_zone.items.boolean(capture.o.selection, "Result")
                boolean = repeat_zone.items.boolean(name="Boolean")
                false = repeat_zone.items.integer(name="False")
                boolean_math_1 = result.current | boolean.current
                geometry_2.current >> geometry_2.next
                (
                    g.EvaluateOnDomain.face.boolean(g.EvaluateOnDomain.point.float(result.current))
                    >> result.next
                )
                boolean_math_1 >> boolean.next
                g.IntegerMath(value=false.current, value_001=~boolean_math_1) >> false.next
            with g.Frame("propagation direction 2 (long side)"):
                capture_1 = g.CaptureAttribute.point(geometry=reroute_18, selection=edge_paths_to_selection_1)
                repeat_zone_1 = g.RepeatZone(sp_retrieve_unordered_grid_size.o.long_side_count - 1)
                geometry_3 = repeat_zone_1.items.geometry(capture_1.o.geometry, "Geometry")
                result_1 = repeat_zone_1.items.boolean(capture_1.o.selection, "Result")
                boolean_1 = repeat_zone_1.items.boolean(name="Boolean")
                false_1 = repeat_zone_1.items.integer(name="False")
                boolean_math_2 = result_1.current | boolean_1.current
                geometry_3.current >> geometry_3.next
                (
                    g.EvaluateOnDomain.face.boolean(g.EvaluateOnDomain.point.float(result_1.current))
                    >> result_1.next
                )
                boolean_math_2 >> boolean_1.next
                g.IntegerMath(value=false_1.current, value_001=~boolean_math_2) >> false_1.next
            capture_2 = g.CaptureAttribute.point(geometry=geometry_2.result)
            value = capture_2.items.integer(false.result, "Value")
            sample_index_7 = (
                geometry_3.result
                >> g.SampleIndex.point.integer(value=(false_1.result * reroute_9).props(hide=True), index=g.Index())
            )
            capture_3 = g.CaptureAttribute.point(geometry=capture_2.o.geometry)
            value_1 = capture_3.items.integer((value.output + sample_index_7).props(hide=True), "Value")
        with g.Frame("Adjust orientation"):
            menu_switch = g.MenuSwitch.integer(reroute_1, {"0°": 0, "90°": 1, "180°": 2, "270°": 3})
            reroute_19 = g.Reroute(input=reroute_9.o.output).props(width=19.0)
            with g.Frame("Keep first edge the same"):
                reroute_20 = g.Reroute(input=compare_11).props(width=19.0)
                boolean_math_3 = reroute.o.output ^ reroute_20
                integer_math_6 = g.IntegerMath(value=menu_switch.o.output, value_001=reroute_20).o.value % 4
            sp_flip_grid_index = SPFlipGridIndex(Enable=boolean_math_3, **{"U Count": reroute_19}, Index=value_1.output).props(width=186.73)
            sp_rotate_grid_index = SPRotateGridIndex(Index=sp_flip_grid_index, **{"Side offset": integer_math_6, "U Count": reroute_19, "V Count": sp_retrieve_unordered_grid_size.o.long_side_count}).props(width=222.26)
        integer_math_7 = g.IntegerMath.divide(sp_rotate_grid_index.o.index, 4)
        with g.Frame("Map old positions to new grid"):
            reroute_21 = g.Reroute(input=capture_3.o.geometry).props(width=19.0)
            flip_faces = (
                g.Grid(vertices_x=sp_rotate_grid_index.o.v_count, vertices_y=sp_rotate_grid_index.o.u_count).props(hide=True)
                >> g.TransferAttributes(source=reroute_21, source_point_id=sp_rotate_grid_index.o.index, source_edge_id=integer_math_7, attribute_names=g.GetAttributeNames(reroute_21), pattern_mode="Exact")
                >> g.FlipFaces()
            )
        reroute_22 = g.Reroute(input=sp_rotate_grid_index.o.u_count).props(width=19.0)
        with g.Frame("Preserve Normal Orientation (Can be optimized)"):
            normal = g.Normal()
            reroute_23 = g.Reroute(input=g.Reroute(input=reroute_6.o.output).props(width=19.0).o.output).props(width=19.0)
            evaluate_at_index = g.Position().o.position.point.at(SPFlipGridIndex(**{"U Count": reroute_22}, Index=g.Index()).props(width=186.73))
            reroute_24 = g.Reroute(input=flip_faces.o.mesh).props(width=19.0)
            sample_nearest = g.SampleNearest.face(reroute_23, g.SampleIndex.face.vector(reroute_24, g.Position()).props(hide=True))
            vector_math = g.SampleIndex.face.vector(reroute_24, normal.o.normal).o.value.dot(g.SampleIndex.face.vector(reroute_23, normal.o.normal, sample_nearest))
            switch_1 = (reroute_3.o.output & (vector_math < 0.0)).switch.geometry(reroute_24, g.SetPosition(geometry=reroute_24, position=evaluate_at_index))
        reroute_25 = g.Reroute(input=reroute_24.o.output).props(width=19.0)
        sample_index_8 = g.SampleIndex.point.vector(reroute_25, position, g.Reroute(input=reroute_22.o.output).props(width=19.0))
        sample_index_9 = g.SampleIndex.point.vector(reroute_25, position)
        with g.Frame():
            join_geometry = g.JoinGeometry((SPSmoothShadingPassThrough(New=switch_1, Reference=reroute_10).props(width=236.83), reroute_5))
            (
                SPPassTrough(Geom=join_geometry, All=reroute_2, **{"Meshed SP shapes": False}).props(width=236.83)
                >> geometry_1
            )
        vector_math_1 = (g.SampleIndex.point.vector(reroute_25, position, 1).o.value - sample_index_9).props(hide=True)
        vector_math_2 = vector_math_1.normalize().props(hide=True).cross((sample_index_8.o.value - sample_index_9).props(hide=True).normalize().props(hide=True)).props(hide=True)
        _vector_math_3 = vector_math_2.dot((0.0, 0.0, 0.0))

        sp_rotate_grid_index.o.u_count >> u_count
        sp_rotate_grid_index.o.v_count >> v_count

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field.001": ("GeometryNodeAccumulateField", (30.32, -201.41), "Frame.009", (("Value", "Compare.015", "Result"), )),
            "Accumulate Field.002": ("GeometryNodeAccumulateField", (377.87, -381.45), "Frame.001", (("Value", "Integer Math.011", "Value"), )),
            "Accumulate Field.003": ("GeometryNodeAccumulateField", (380.82, -179.77), "Frame.001", (("Value", "Integer Math.010", "Value"), )),
            "Accumulate Field.004": ("GeometryNodeAccumulateField", (377.87, -586.99), "Frame.001", (("Value", "Integer Math.012", "Value"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (685.82, -308.75), "Frame.004", (("Boolean", "Boolean Math.015", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (668.78, -322.19), "Frame.005", (("Boolean", "Boolean Math.016", "Boolean"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (238.56, -117.73), "Frame", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Boolean Math.004", "Boolean"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (232.96, -275.54), "Frame", (("Boolean", "Compare.006", "Result"), ("Boolean#1", "Compare.009", "Result"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (236.36, -163.85), "Frame", (("Boolean", "Compare.009", "Result"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (212.66, -40.24), "Frame.002", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Boolean Math.007", "Boolean"), )),
            "Boolean Math.006": ("FunctionNodeBooleanMath", (30.42, -150.97), "Frame.002", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.007": ("FunctionNodeBooleanMath", (36.4, -46.64), "Frame.002", (("Boolean", "Compare.004", "Result"), )),
            "Boolean Math.008": ("FunctionNodeBooleanMath", (804.34, -496.88), "Frame.006", (("Boolean", "Compare.001", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.009": ("FunctionNodeBooleanMath", (101.93, -69.03), "Frame.001", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Compare.017", "Result"), )),
            "Boolean Math.010": ("FunctionNodeBooleanMath", (53.06, -236.24), "Frame.001", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Compare.018", "Result"), )),
            "Boolean Math.011": ("FunctionNodeBooleanMath", (51.83, -411.94), "Frame.001", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Compare.019", "Result"), )),
            "Boolean Math.012": ("FunctionNodeBooleanMath", (51.83, -617.48), "Frame.001", (("Boolean", "Reroute.004", "Output"), ("Boolean#1", "Compare.020", "Result"), )),
            "Boolean Math.013": ("FunctionNodeBooleanMath", (179.33, -36.09), "Frame.010", (("Boolean", "Reroute.006", "Output"), ("Boolean#1", "Reroute.015", "Output"), )),
            "Boolean Math.014": ("FunctionNodeBooleanMath", (1240.74, -36.1), "Frame.015", (("Boolean", "Reroute.027", "Output"), ("Boolean#1", "Compare.008", "Result"), )),
            "Boolean Math.015": ("FunctionNodeBooleanMath", (469.93, -296.55), "Frame.004", (("Boolean", "Repeat Input", "Result"), ("Boolean#1", "Repeat Input", "Boolean"), )),
            "Boolean Math.016": ("FunctionNodeBooleanMath", (452.89, -309.99), "Frame.005", (("Boolean", "Repeat Input.001", "Result"), ("Boolean#1", "Repeat Input.001", "Boolean"), )),
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (2138.1, -482.49), "Frame.013", (("Geometry", "Capture Attribute.001", "Geometry"), ("Value", "Integer Math.001", "Value"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (1533.02, -249.24), "Frame.013", (("Geometry", "Repeat Output", "Geometry"), ("Value", "Repeat Output", "False"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (30.44, -36.17), "Frame.005", (("Geometry", "Reroute.009", "Output"), ("Selection", "Edge Paths to Selection.002", "Selection"), )),
            "Capture Attribute.003": ("GeometryNodeCaptureAttribute", (45.19, -51.75), "Frame.004", (("Geometry", "Reroute.009", "Output"), ("Selection", "Edge Paths to Selection.001", "Selection"), )),
            "Compare.001": ("FunctionNodeCompare", (623.47, -359.64), "Frame.006", (("A", "Domain Size", "Point Count"), )),
            "Compare.002": ("FunctionNodeCompare", (618.02, -521.78), "Frame.006", (("A", "Domain Size", "Face Count"), )),
            "Compare.003": ("FunctionNodeCompare", (-1692.57, -832.57), None, (("A", "Sample Index.008", "Value"), ("B", "Sample Index.007", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (-1698.1, -1228.28), None, (("A", "Sample Index.007", "Value"), ("B", "Sample Index.009", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (-1695.99, -1028.43), None, (("A", "Sample Index.008", "Value"), ("B", "Sample Index.009", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (30.11, -36.11), "Frame", (("A", "Compare.003", "Result"), ("B", "Compare.005", "Result"), )),
            "Compare.007": ("FunctionNodeCompare", (424.31, -326.84), "Frame.003", (("A", "Index Switch.003", "Output"), ("B", "Index Switch.004", "Output"), )),
            "Compare.008": ("FunctionNodeCompare", (1012.01, -158.55), "Frame.015", (("A", "Vector Math", "Value"), )),
            "Compare.009": ("FunctionNodeCompare", (41.7, -280.98), "Frame", (("A", "Compare.005", "Result"), ("B", "Compare.004", "Result"), )),
            "Compare.015": ("FunctionNodeCompare", (284.57, -196.08), "Frame.007", (("A", "Vertex Neighbors.003", "Face Count"), )),
            "Compare.016": ("FunctionNodeCompare", (291.8, -35.83), "Frame.007", (("A", "Vertex Neighbors.003", "Face Count"), )),
            "Compare.017": ("FunctionNodeCompare", (230.27, -35.96), "Frame.009", (("A", "Accumulate Field.001", "Trailing"), )),
            "Compare.018": ("FunctionNodeCompare", (225.65, -207.62), "Frame.009", (("A", "Accumulate Field.001", "Trailing"), )),
            "Compare.019": ("FunctionNodeCompare", (227.01, -376.39), "Frame.009", (("A", "Accumulate Field.001", "Trailing"), )),
            "Compare.020": ("FunctionNodeCompare", (223.24, -543.44), "Frame.009", (("A", "Accumulate Field.001", "Trailing"), )),
            "Compare.023": ("FunctionNodeCompare", (410.13, -71.08), "Frame.003", (("A", "Index.008", "Index"), ("B", "Index Switch.003", "Output"), )),
            "Compare.024": ("FunctionNodeCompare", (409.69, -264.86), "Frame.003", (("A", "Index.008", "Index"), ("B", "Index Switch.004", "Output"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (417.67, -441.26), "Frame.006", (("Geometry", "Reroute.013", "Output"), )),
            "Edge Paths to Selection.001": ("GeometryNodeEdgePathsToSelection", (592.07, -38.62), "Frame.003", (("Next Vertex Index", "Reroute.014", "Output"), ("Start Vertices", "Compare.023", "Result"), )),
            "Edge Paths to Selection.002": ("GeometryNodeEdgePathsToSelection", (594.69, -153.85), "Frame.003", (("Next Vertex Index", "Reroute.014", "Output"), ("Start Vertices", "Compare.024", "Result"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (1010.78, -459.45), "Frame.015", (("Index", "Group.003", "Flipped index"), ("Value", "Position.003", "Position"), )),
            "Evaluate on Domain.023": ("GeometryNodeFieldOnDomain", (641.14, -123.9), "Frame.004", (("Value", "Evaluate on Domain.024", "Value"), )),
            "Evaluate on Domain.024": ("GeometryNodeFieldOnDomain", (483.09, -123.9), "Frame.004", (("Value", "Repeat Input", "Result"), )),
            "Evaluate on Domain.025": ("GeometryNodeFieldOnDomain", (630.98, -130.45), "Frame.005", (("Value", "Evaluate on Domain.026", "Value"), )),
            "Evaluate on Domain.026": ("GeometryNodeFieldOnDomain", (472.93, -130.45), "Frame.005", (("Value", "Repeat Input.001", "Result"), )),
            "Flip Faces": ("GeometryNodeFlipFaces", (487.91, -149.13), "Frame.012", (("Mesh", "Transfer Attributes.001", "Target"), )),
            "Frame": ("NodeFrame", (-1449.53, -633.14), None, ()),
            "Frame.001": ("NodeFrame", (-2929.05, -175.2), None, ()),
            "Frame.002": ("NodeFrame", (-1331.47, -1135.24), None, ()),
            "Frame.003": ("NodeFrame", (-587.24, -327.67), None, ()),
            "Frame.004": ("NodeFrame", (217.33, -36.04), "Frame.013", ()),
            "Frame.005": ("NodeFrame", (157.51, -516.21), "Frame.013", ()),
            "Frame.006": ("NodeFrame", (-3713.82, 1226.15), None, ()),
            "Frame.007": ("NodeFrame", (-3952.06, -241.38), None, ()),
            "Frame.008": ("NodeFrame", (-2278.87, -439.84), None, ()),
            "Frame.009": ("NodeFrame", (-3390.35, -329.26), None, ()),
            "Frame.010": ("NodeFrame", (79.95, -392.29), "Frame.014", ()),
            "Frame.011": ("NodeFrame", (5459.82, 450.0), None, ()),
            "Frame.012": ("NodeFrame", (2916.0, 33.18), None, ()),
            "Frame.013": ("NodeFrame", (198.26, 1448.01), None, ()),
            "Frame.014": ("NodeFrame", (1699.41, 150.39), None, ()),
            "Frame.015": ("NodeFrame", (3656.65, 67.8), None, ()),
            "Get Attribute Names.001": ("GeometryNodeGetAttributeNames", (75.39, -299.81), "Frame.012", (("Geometry", "Reroute.026", "Output"), )),
            "Grid.001": ("GeometryNodeMeshGrid", (422.72, -36.25), "Frame.006", ()),
            "Grid.002": ("GeometryNodeMeshGrid", (30.34, -49.85), "Frame.012", (("Vertices X", "Group.002", "V Count"), ("Vertices Y", "Group.002", "U Count"), )),
            "Group": ("GeometryNodeGroup", (483.48, -114.48), "Frame.014", (("Enable", "Boolean Math.013", "Boolean"), ("Index", "Capture Attribute", "Value"), ("U Count", "Reroute.011", "Output"), )),
            "Group Input": ("NodeGroupInput", (-4228.1, 455.64), None, ()),
            "Group Output": ("NodeGroupOutput", (6384.56, 100.47), None, (("Geometry", "Group.015", "Geom"), ("U Count", "Group.002", "U Count"), ("V Count", "Group.002", "V Count"), )),
            "Group.001": ("GeometryNodeGroup", (-178.56, -22.89), None, (("Input", "Reroute.010", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (716.15, -116.22), "Frame.014", (("Index", "Group", "Flipped index"), ("Side offset", "Integer Math.014", "Value"), ("U Count", "Reroute.011", "Output"), ("V Count", "Group.001", "Long side count"), )),
            "Group.003": ("GeometryNodeGroup", (776.66, -573.36), "Frame.015", (("Index", "Index", "Index"), ("U Count", "Reroute.018", "Output"), )),
            "Group.014": ("GeometryNodeGroup", (30.17, -171.38), "Frame.011", (("New", "Switch.001", "Output"), ("Reference", "Reroute.016", "Output"), )),
            "Group.015": ("GeometryNodeGroup", (536.4, -39.84), "Frame.011", (("All", "Reroute.022", "Output"), ("Geom", "Join Geometry", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (576.27, -684.19), "Frame.015", ()),
            "Index Switch": ("GeometryNodeIndexSwitch", (204.5, -227.4), "Frame.006", (("Index", "Index.002", "Index"), )),
            "Index Switch.003": ("GeometryNodeIndexSwitch", (210.72, -96.5), "Frame.003", (("0", "Reroute", "Output"), ("1", "Reroute.002", "Output"), ("2", "Reroute.001", "Output"), ("Index", "Integer Math.007", "Value"), )),
            "Index Switch.004": ("GeometryNodeIndexSwitch", (211.38, -295.44), "Frame.003", (("0", "Reroute", "Output"), ("1", "Reroute.002", "Output"), ("2", "Reroute.001", "Output"), ("Index", "Integer Math.009", "Value"), )),
            "Index.001": ("GeometryNodeInputIndex", (1553.77, -786.63), "Frame.013", ()),
            "Index.002": ("GeometryNodeInputIndex", (30.12, -279.89), "Frame.006", ()),
            "Index.007": ("GeometryNodeInputIndex", (68.47, -159.94), "Frame.001", ()),
            "Index.008": ("GeometryNodeInputIndex", (212.41, -36.14), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1548.0, -730.95), "Frame.013", (("Value", "Repeat Output.001", "False"), ("Value#1", "Reroute.012", "Output"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1960.3, -604.2), "Frame.013", (("Value", "Capture Attribute.001", "Value"), ("Value#1", "Sample Index", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (414.47, -95.69), "Frame", (("Value", "Boolean Math.002", "Boolean"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (29.94, -174.74), "Frame.004", (("Value", "Group.001", "Short side count"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (30.16, -171.05), "Frame.005", (("Value", "Group.001", "Long side count"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (911.72, -244.11), "Frame.004", (("Value", "Repeat Input", "False"), ("Value#1", "Boolean Math", "Boolean"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (889.48, -253.82), "Frame.005", (("Value", "Repeat Input.001", "False"), ("Value#1", "Boolean Math.001", "Boolean"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (585.41, -182.97), "Frame", (("Value", "Integer Math.002", "Value"), ("Value#1", "Boolean Math.003", "Boolean"), )),
            "Integer Math.008": ("FunctionNodeIntegerMath", (211.7, -88.14), "Frame.002", (("Value", "Boolean Math.006", "Boolean"), )),
            "Integer Math.009": ("FunctionNodeIntegerMath", (377.72, -44.95), "Frame.002", (("Value", "Boolean Math.005", "Boolean"), ("Value#1", "Integer Math.008", "Value"), )),
            "Integer Math.010": ("FunctionNodeIntegerMath", (216.84, -250.59), "Frame.001", (("Value", "Index.007", "Index"), ("Value#1", "Boolean Math.010", "Boolean"), )),
            "Integer Math.011": ("FunctionNodeIntegerMath", (216.84, -432.82), "Frame.001", (("Value", "Index.007", "Index"), ("Value#1", "Boolean Math.011", "Boolean"), )),
            "Integer Math.012": ("FunctionNodeIntegerMath", (216.84, -615.04), "Frame.001", (("Value", "Index.007", "Index"), ("Value#1", "Boolean Math.012", "Boolean"), )),
            "Integer Math.013": ("FunctionNodeIntegerMath", (159.06, -181.33), "Frame.010", (("Value", "Menu Switch", "Output"), ("Value#1", "Reroute.015", "Output"), )),
            "Integer Math.014": ("FunctionNodeIntegerMath", (317.83, -176.74), "Frame.010", (("Value", "Integer Math.013", "Value"), )),
            "Integer Math.015": ("FunctionNodeIntegerMath", (2713.47, -181.07), None, (("Value", "Group.002", "Index"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (348.51, -30.1), "Frame.011", (("Geometry", "Group.014", "New"), ("Geometry", "Reroute.020", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (30.31, -36.08), "Frame.014", (("Menu", "Reroute.008", "Output"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (199.07, -475.69), "Frame.006", (("Mesh", "Separate Geometry", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-4222.13, 239.44), None, ()),
            "Normal": ("GeometryNodeInputNormal", (367.81, -299.89), "Frame.015", ()),
            "Position.001": ("GeometryNodeInputPosition", (197.17, -146.94), "Frame.006", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.17, -483.58), "Frame.015", ()),
            "Position.003": ("GeometryNodeInputPosition", (814.84, -491.96), "Frame.015", ()),
            "Position.004": ("GeometryNodeInputPosition", (3687.16, -1071.83), None, ()),
            "Repeat Input": ("GeometryNodeRepeatInput", (230.27, -56.22), "Frame.004", (("Geometry", "Capture Attribute.003", "Geometry"), ("Iterations", "Integer Math.003", "Value"), ("Result", "Capture Attribute.003", "Selection"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (222.23, -62.5), "Frame.005", (("Geometry", "Capture Attribute.002", "Geometry"), ("Iterations", "Integer Math.004", "Value"), ("Result", "Capture Attribute.002", "Selection"), )),
            "Repeat Output": ("GeometryNodeRepeatOutput", (1104.38, -90.51), "Frame.004", (("Boolean", "Boolean Math.015", "Boolean"), ("False", "Integer Math.005", "Value"), ("Geometry", "Repeat Input", "Geometry"), ("Result", "Evaluate on Domain.023", "Value"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (1200.83, -85.36), "Frame.005", (("Boolean", "Boolean Math.016", "Boolean"), ("False", "Integer Math.006", "Value"), ("Geometry", "Repeat Input.001", "Geometry"), ("Result", "Evaluate on Domain.025", "Value"), )),
            "Reroute": ("NodeReroute", (35.21, -210.36), "Frame.003", (("Input", "Sample Index.005", "Value"), )),
            "Reroute.001": ("NodeReroute", (38.67, -272.95), "Frame.003", (("Input", "Sample Index.006", "Value"), )),
            "Reroute.002": ("NodeReroute", (37.81, -241.77), "Frame.003", (("Input", "Sample Index.004", "Value"), )),
            "Reroute.003": ("NodeReroute", (-2482.11, 353.57), None, (("Input", "Switch", "Output"), )),
            "Reroute.004": ("NodeReroute", (35.21, -73.14), "Frame.001", (("Input", "Compare.015", "Result"), )),
            "Reroute.005": ("NodeReroute", (232.22, -41.06), "Frame.008", (("Input", "Shortest Edge Paths.002", "Total Cost"), )),
            "Reroute.006": ("NodeReroute", (1853.1, 343.5), None, (("Input", "Group Input", "Flip UV"), )),
            "Reroute.007": ("NodeReroute", (35.21, -99.09), "Frame.008", (("Input", "Reroute.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (1666.72, 360.23), None, (("Input", "Group Input", "Rotate UV"), )),
            "Reroute.009": ("NodeReroute", (35.21, -419.16), "Frame.013", (("Input", "Reroute.010", "Output"), )),
            "Reroute.010": ("NodeReroute", (-420.77, 343.73), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.011": ("NodeReroute", (469.19, -278.99), "Frame.014", (("Input", "Reroute.012", "Output"), )),
            "Reroute.012": ("NodeReroute", (1519.59, -109.25), None, (("Input", "Group.001", "Short side count"), )),
            "Reroute.013": ("NodeReroute", (329.89, -642.63), "Frame.006", (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.014": ("NodeReroute", (530.54, -180.12), "Frame.003", (("Input", "Shortest Edge Paths.002", "Next Vertex Index"), )),
            "Reroute.015": ("NodeReroute", (35.21, -165.93), "Frame.010", (("Input", "Compare.007", "Result"), )),
            "Reroute.016": ("NodeReroute", (5045.26, 302.08), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.017": ("NodeReroute", (59.89, -250.85), "Frame.015", (("Input", "Flip Faces", "Mesh"), )),
            "Reroute.018": ("NodeReroute", (3421.68, -611.46), None, (("Input", "Group.002", "U Count"), )),
            "Reroute.019": ("NodeReroute", (317.17, -323.97), "Frame.015", (("Input", "Reroute.021", "Output"), )),
            "Reroute.020": ("NodeReroute", (5048.1, 398.89), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.021": ("NodeReroute", (76.68, -182.84), "Frame.015", (("Input", "Reroute.025", "Output"), )),
            "Reroute.022": ("NodeReroute", (5043.72, 372.27), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.023": ("NodeReroute", (3815.84, -902.55), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.024": ("NodeReroute", (3829.46, -894.48), None, (("Input", "Reroute.017", "Output"), )),
            "Reroute.025": ("NodeReroute", (3172.83, 362.12), None, (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.026": ("NodeReroute", (40.57, -145.39), "Frame.012", (("Input", "Capture Attribute", "Geometry"), )),
            "Reroute.027": ("NodeReroute", (4168.4, 263.9), None, (("Input", "Group Input", "Orientation from Mesh"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1720.02, -566.89), "Frame.013", (("Geometry", "Repeat Output.001", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Integer Math", "Value"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (415.64, -214.15), "Frame.006", (("Geometry", "Mesh to Curve", "Curve"), ("Index", "Index Switch", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (550.45, -316.55), "Frame.015", (("Geometry", "Reroute.019", "Output"), ("Index", "Sample Nearest", "Index"), ("Value", "Normal", "Normal"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (551.74, -104.92), "Frame.015", (("Geometry", "Reroute.017", "Output"), ("Value", "Normal", "Normal"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (71.65, -97.09), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Value", "Accumulate Field.002", "Total"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (72.94, -51.56), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Value", "Accumulate Field.003", "Total"), )),
            "Sample Index.006": ("GeometryNodeSampleIndex", (68.04, -146.0), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Value", "Accumulate Field.004", "Total"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (247.11, -104.3), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Index", "Sample Index.004", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (249.41, -54.52), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Index", "Sample Index.005", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.009": ("GeometryNodeSampleIndex", (243.5, -153.21), "Frame.008", (("Geometry", "Reroute.007", "Output"), ("Index", "Sample Index.006", "Value"), ("Value", "Reroute.005", "Output"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (206.27, -503.21), "Frame.015", (("Geometry", "Reroute.017", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (3933.07, -1137.11), None, (("Geometry", "Reroute.024", "Output"), ("Index", "Reroute.023", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (3932.3, -726.98), None, (("Geometry", "Reroute.024", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Index.013": ("GeometryNodeSampleIndex", (3934.29, -931.32), None, (("Geometry", "Reroute.024", "Output"), ("Value", "Position.004", "Position"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (384.66, -442.35), "Frame.015", (("Geometry", "Reroute.019", "Output"), ("Sample Position", "Sample Index.010", "Value"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-4013.6, 466.26), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Set Position.001": ("GeometryNodeSetPosition", (623.1, -146.14), "Frame.006", (("Geometry", "Grid.001", "Mesh"), ("Position", "Sample Index.001", "Value"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (1210.33, -382.83), "Frame.015", (("Geometry", "Reroute.017", "Output"), ("Position", "Evaluate at Index", "Value"), )),
            "Shortest Edge Paths.002": ("GeometryNodeInputShortestEdgePaths", (376.83, -36.16), "Frame.001", (("Edge Cost", "Compare.016", "Result"), ("End Vertex", "Boolean Math.009", "Boolean"), )),
            "Switch": ("GeometryNodeSwitch", (985.37, -492.8), "Frame.006", (("False", "Reroute.013", "Output"), ("Switch", "Boolean Math.008", "Boolean"), ("True", "Set Position.001", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (1457.53, -148.01), "Frame.015", (("False", "Reroute.017", "Output"), ("Switch", "Boolean Math.014", "Boolean"), ("True", "Set Position.002", "Geometry"), )),
            "Transfer Attributes.001": ("GeometryNodeTransferAttributes", (278.65, -145.19), "Frame.012", (("Attribute Names", "Get Attribute Names.001", "Names"), ("Source", "Reroute.026", "Output"), ("Source Edge ID", "Integer Math.015", "Value"), ("Source Point ID", "Group.002", "Index"), ("Target", "Grid.002", "Mesh"), )),
            "Vector Math": ("ShaderNodeVectorMath", (772.21, -234.16), "Frame.015", (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (4139.69, -963.13), None, (("Vector", "Sample Index.013", "Value"), ("Vector#1", "Sample Index.012", "Value"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (4140.26, -998.2), None, (("Vector", "Sample Index.011", "Value"), ("Vector#1", "Sample Index.012", "Value"), )),
            "Vector Math.003": ("ShaderNodeVectorMath", (4454.04, -983.46), None, (("Vector", "Vector Math.006", "Vector"), ("Vector#1", "Vector Math.013", "Vector"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (4616.15, -909.26), None, (("Vector", "Vector Math.003", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (4296.27, -964.74), None, (("Vector", "Vector Math.001", "Vector"), )),
            "Vector Math.013": ("ShaderNodeVectorMath", (4297.39, -1000.49), None, (("Vector", "Vector Math.002", "Vector"), )),
            "Vertex Neighbors.003": ("GeometryNodeInputMeshVertexNeighbors", (30.08, -133.52), "Frame.007", ()),
        }