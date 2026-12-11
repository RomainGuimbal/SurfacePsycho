from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInitialGuessFromSegmentNearestSample import SPInitialGuessFromSegmentNearestSample
from nodebpy_lib.SPNearestPointsOnSegment import SPNearestPointsOnSegment
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPNearestPointsOnWire(CustomGeometryGroup):
    _name = "SP - Nearest Points on Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 200}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        points = tree.inputs.geometry("Points")
        iterations = tree.inputs.integer("Iterations", 12, min_value=0)
        tolerence_exponent = tree.inputs.integer("Tolerence Exponent", 0, min_value=-10, max_value=16)
        geometry_1 = tree.outputs.geometry("Geometry")

        reroute = g.Reroute(input=points).props(width=19.0)
        domain_size = g.DomainSize(reroute).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        with g.Frame("Closest points on each segment"):
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            closure_zone.inputs.integer("Segment Count")
            geometry_2 = closure_zone.outputs.geometry("Geometry")
            sp_initial_guess_from_segment_nearest_sample = SPInitialGuessFromSegmentNearestSample(Segment=segment.output, **{"Segment Info": segment_info.output}).props(width=340.69)
            reroute_1 = g.Reroute(input=segment_info.output).props(width=19.0)
            reroute_2 = g.Reroute(input=points).props(width=19.0)
            sp_nearest_points_on_segment = SPNearestPointsOnSegment(Points=reroute_2, Segment=segment.output, **{"Segment Info": reroute_1}, Iterations=iterations, **{"Tolerence Exponent": tolerence_exponent, "Initial Guess": sp_initial_guess_from_segment_nearest_sample}).props(width=200.0)
            sample_index = g.SampleIndex.point.float(reroute_2, sp_nearest_points_on_segment, g.Index())
            separate_bundle = g.SeparateBundle(reroute_1)
            type = separate_bundle.items.string("Type", structure_type="SINGLE")
            segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
            degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
            separate_bundle.items.integer("Resolution", structure_type="SINGLE")
            knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
            knot = separate_bundle.items.float("Knot", structure_type="FIELD")
            unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
            multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
            compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
            scaled_basis = separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter = separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
            max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
            rational = separate_bundle.items.boolean("Rational", structure_type="SINGLE")
            clamped = separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
            cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
            combine_bundle = g.CombineBundle()
            combine_bundle.items.string(type.output, "Type", structure_type="DYNAMIC")
            combine_bundle.items.integer(segment_type.output, "Segment Type", structure_type="SINGLE")
            combine_bundle.items.integer(point_count.output, "Point Count", structure_type="DYNAMIC")
            combine_bundle.items.integer(degree.output, "Degree", structure_type="SINGLE")
            combine_bundle.items.integer((domain_size.o.point_count - 1).props(hide=True), "Resolution", structure_type="SINGLE")
            combine_bundle.items.geometry(knot_support.output, "Knot Support", structure_type="")
            combine_bundle.items.float(knot.output, "Knot", structure_type="FIELD")
            combine_bundle.items.float(unique_knot.output, "Unique Knot", structure_type="DYNAMIC")
            combine_bundle.items.integer(multiplicity.output, "Multiplicity", structure_type="DYNAMIC")
            combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length", structure_type="DYNAMIC")
            combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis", structure_type="DYNAMIC")
            combine_bundle.items.float(min_parameter.output, "Min Parameter", structure_type="DYNAMIC")
            combine_bundle.items.float(max_parameter.output, "Max Parameter", structure_type="DYNAMIC")
            combine_bundle.items.boolean(rational.output, "Rational", structure_type="DYNAMIC")
            combine_bundle.items.boolean(clamped.output, "Clamped", structure_type="SINGLE")
            combine_bundle.items.boolean(cyclic.output, "Cyclic", structure_type="SINGLE")
            store_named_attribute = (
                SPEvaluateSegment(**{"Segment CP": segment.output, "Use Custom Evaluation Points": True, "Custom Evaluation Points": sample_index, "Segment Info": combine_bundle.o.bundle}).props(width=253.7)
                >> g.StoreNamedAttribute.point.float(name="Parameter", value=sp_nearest_points_on_segment)
            )
            store_named_attribute >> geometry_2.input
        reroute_3 = g.Reroute(input=reroute.o.output).props(width=19.0)
        reroute_4 = g.Reroute(input=reroute_3.o.output).props(width=19.0)
        reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
        sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": geometry}, Closure=closure_zone.closure).props(width=239.13)
        with g.Frame("Viewer"):
            with g.Frame():
                sample_index_1 = g.SampleIndex.point.vector(sp_segment_iterator, g.Position().props(hide=True), g.Index().props(hide=True)).props(hide=True)
            extrude_mesh = (
                reroute_5
                >> g.DuplicateElements.point(amount=3)
                >> g.ExtrudeMesh.vertices(offset=sample_index_1.o.value - g.Position())
            )
            _separate_geometry = (
                extrude_mesh
                >> g.SeparateGeometry.edge(selection=extrude_mesh.o.side)
            )
        with g.Frame("Select closest segment for each sample"):
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": domain_size.o.point_count}).props(width=160.0)
            reroute_6 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(label="Sample index", width=19.0)
            reroute_7 = g.Reroute(input=g.Reroute(input=sp_grid_coordinates.o.index_v).props(label="Segment index", width=19.0).o.output).props(width=19.0)
            reroute_8 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
            reroute_9 = g.Reroute(input=sp_segment_iterator.o.geometry).props(width=19.0)
            with g.Frame("Distance of each point with each segment"):
                position = g.Position().props(hide=True)
                vector_math = position.o.position.distance(g.SampleIndex.point.vector(reroute_3, position, reroute_6).props(hide=True)).props(width=110.07, hide=True)
                sample_index_2 = g.SampleIndex.point.float(reroute_9, vector_math, g.Index().props(width=100.0, hide=True)).props(hide=True)
            reroute_10 = g.Reroute(input=sample_index_2.o.value).props(width=19.0)
            compare = g.Compare.float.equal(reroute_10, reroute_10.o.output.point.min(reroute_8).props(hide=True), 0.0).props(hide=True)
            capture = g.CaptureAttribute.point(geometry=reroute_9)
            result = capture.items.boolean(compare, "Result")
            with g.Frame("Filter out duplicate matches"):
                reroute_11 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
                switch = result.output.switch.integer(g.Integer(2147483647).props(label="Max int", hide=True), reroute_7)
                compare_1 = g.Compare.integer.equal(switch, switch.point.min(reroute_11))
            switch_1 = compare_1.o.result.switch.integer(g.Integer(2147483647).props(label="Max int", hide=True), g.Reroute(input=reroute_11.o.output).props(width=19.0)).props(label="To sort by point index")
        capture_1 = g.CaptureAttribute.point(geometry=capture.o.geometry)
        output = capture_1.items.integer(switch_1, "Output")
        with g.Frame("Filter samples"):
            sample_index_3 = (capture_1.o.geometry >> g.SortElements.point(group_id=output.output) >> g.SampleIndex.point.vector(value=g.Position().props(width=115.96), index=g.Index().props(width=115.96))).props(width=115.96, hide=True)
            set_position = g.SetPosition(geometry=reroute_4, position=sample_index_3)
        viewer = g.Viewer()
        viewer.items.float(sample_index, "Value")

        set_position >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (1044.63, -35.99), "Frame", (("Geometry", "Reroute.008", "Output"), ("Result", "Compare.001", "Result"), )),
            "Capture Attribute.001": ("GeometryNodeCaptureAttribute", (2350.44, -217.07), None, (("Geometry", "Capture Attribute", "Geometry"), ("Output", "Switch.001", "Output"), )),
            "Closure Input": ("NodeClosureInput", (30.32, -129.95), "Frame.002", ()),
            "Closure Output": ("NodeClosureOutput", (1994.53, -246.53), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Combine Bundle": ("NodeCombineBundle", (1231.7, -281.74), "Frame.002", (("Clamped", "Separate Bundle.001", "Clamped"), ("Compact Knot Length", "Separate Bundle.001", "Compact Knot Length"), ("Cyclic", "Separate Bundle.001", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot", "Separate Bundle.001", "Knot"), ("Knot Support", "Separate Bundle.001", "Knot Support"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("Min Parameter", "Separate Bundle.001", "Min Parameter"), ("Multiplicity", "Separate Bundle.001", "Multiplicity"), ("Point Count", "Separate Bundle.001", "Point Count"), ("Rational", "Separate Bundle.001", "Rational"), ("Resolution", "Integer Math.001", "Value"), ("Scaled Basis", "Separate Bundle.001", "Scaled Basis"), ("Segment Type", "Separate Bundle.001", "Segment Type"), ("Type", "Separate Bundle.001", "Type"), ("Unique Knot", "Separate Bundle.001", "Unique Knot"), )),
            "Compare.001": ("FunctionNodeCompare", (819.85, -236.06), "Frame", (("A", "Reroute.004", "Output"), ("B", "Field Min & Max.003", "Min"), )),
            "Compare.002": ("FunctionNodeCompare", (571.05, -36.14), "Frame.004", (("A", "Switch", "Output"), ("B", "Field Min & Max.004", "Min"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (-1540.04, -714.72), None, (("Geometry", "Reroute.018", "Output"), )),
            "Duplicate Elements": ("GeometryNodeDuplicateElements", (43.88, -312.41), "Frame.006", (("Geometry", "Reroute.009", "Output"), )),
            "Extrude Mesh": ("GeometryNodeExtrudeMesh", (459.78, -283.37), "Frame.006", (("Mesh", "Duplicate Elements", "Geometry"), ("Offset", "Vector Math", "Vector"), )),
            "Field Min & Max.003": ("GeometryNodeFieldMinAndMax", (656.48, -256.45), "Frame", (("Group ID", "Reroute.017", "Output"), ("Value", "Reroute.004", "Output"), )),
            "Field Min & Max.004": ("GeometryNodeFieldMinAndMax", (394.69, -145.25), "Frame.004", (("Group ID", "Reroute.006", "Output"), ("Value", "Switch", "Output"), )),
            "Frame": ("NodeFrame", (356.29, -167.79), None, ()),
            "Frame.001": ("NodeFrame", (2506.24, -108.49), None, ()),
            "Frame.002": ("NodeFrame", (-2146.76, 663.92), None, ()),
            "Frame.003": ("NodeFrame", (90.0, -132.83), "Frame", ()),
            "Frame.004": ("NodeFrame", (996.35, -181.59), "Frame", ()),
            "Frame.005": ("NodeFrame", (30.18, -36.04), "Frame.006", ()),
            "Frame.006": ("NodeFrame", (510.35, 525.26), None, ()),
            "Group": ("GeometryNodeGroup", (229.15, -355.03), "Frame.002", (("Segment", "Closure Input", "Segment"), ("Segment Info", "Closure Input", "Segment Info"), )),
            "Group Input": ("NodeGroupInput", (-2376.32, -176.72), None, ()),
            "Group Output": ("NodeGroupOutput", (3252.07, -165.06), None, (("Geometry", "Set Position", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (789.92, -207.76), "Frame.002", (("Initial Guess", "Group", "Initial Guess"), ("Iterations", "Group Input", "Iterations"), ("Points", "Reroute.011", "Output"), ("Segment", "Closure Input", "Segment"), ("Segment Info", "Reroute.002", "Output"), ("Tolerence Exponent", "Group Input", "Tolerence Exponent"), )),
            "Group.012": ("GeometryNodeGroup", (1457.59, -78.83), "Frame.002", (("Custom Evaluation Points", "Sample Index.001", "Value"), ("Segment CP", "Closure Input", "Segment"), ("Segment Info", "Combine Bundle", "Bundle"), )),
            "Group.013": ("GeometryNodeGroup", (68.51, -229.57), None, (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Group Input", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (1034.25, -195.37), "Frame.002", ()),
            "Index.001": ("GeometryNodeInputIndex", (31.96, -121.43), "Frame.005", ()),
            "Index.002": ("GeometryNodeInputIndex", (191.64, -57.03), "Frame.003", ()),
            "Index.003": ("GeometryNodeInputIndex", (194.55, -227.85), "Frame.001", ()),
            "Integer": ("FunctionNodeInputInt", (30.18, -122.35), "Frame.004", ()),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1071.23, -760.11), "Frame.002", (("Value", "Domain Size.002", "Point Count"), )),
            "Integer.001": ("FunctionNodeInputInt", (1784.73, -249.71), "Frame", ()),
            "Position": ("GeometryNodeInputPosition", (191.77, -173.09), "Frame.001", ()),
            "Position.001": ("GeometryNodeInputPosition", (50.05, -233.08), "Frame.006", ()),
            "Position.002": ("GeometryNodeInputPosition", (30.31, -107.65), "Frame.003", ()),
            "Position.003": ("GeometryNodeInputPosition", (29.98, -87.33), "Frame.005", ()),
            "Reroute": ("NodeReroute", (1748.42, -512.69), "Frame", (("Input", "Reroute.006", "Output"), )),
            "Reroute.001": ("NodeReroute", (234.22, -509.14), "Frame", (("Input", "SP - Grid Coordinates", "Index U"), )),
            "Reroute.002": ("NodeReroute", (679.53, -329.35), "Frame.002", (("Input", "Closure Input", "Segment Info"), )),
            "Reroute.003": ("NodeReroute", (-295.06, -477.38), None, (("Input", "Reroute.018", "Output"), )),
            "Reroute.004": ("NodeReroute", (638.77, -234.58), "Frame", (("Input", "Sample Index.008", "Value"), )),
            "Reroute.005": ("NodeReroute", (233.77, -531.83), "Frame", (("Input", "SP - Grid Coordinates", "Index V"), )),
            "Reroute.006": ("NodeReroute", (350.99, -323.47), "Frame.004", (("Input", "Reroute.017", "Output"), )),
            "Reroute.007": ("NodeReroute", (-14.21, -186.62), None, (("Input", "Reroute.003", "Output"), )),
            "Reroute.008": ("NodeReroute", (405.79, -96.35), "Frame", (("Input", "Group.013", "Geometry"), )),
            "Reroute.009": ("NodeReroute", (262.34, 112.37), None, (("Input", "Reroute.007", "Output"), )),
            "Reroute.011": ("NodeReroute", (722.07, -163.72), "Frame.002", (("Input", "Group Input", "Points"), )),
            "Reroute.015": ("NodeReroute", (569.25, -533.15), "Frame", (("Input", "Reroute.005", "Output"), )),
            "Reroute.017": ("NodeReroute", (571.0, -510.1), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.018": ("NodeReroute", (-1850.36, -483.77), None, (("Input", "Group Input", "Points"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (30.06, -476.3), "Frame", (("U Count", "Domain Size.002", "Point Count"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (357.45, -164.38), "Frame.001", (("Geometry", "Sort Elements", "Geometry"), ("Index", "Index.003", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (1212.3, -35.89), "Frame.002", (("Geometry", "Reroute.011", "Output"), ("Index", "Index", "Index"), ("Value", "Group.001", "Parameter"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (31.3, -39.48), "Frame.005", (("Geometry", "Group.013", "Geometry"), ("Index", "Index.001", "Index"), ("Value", "Position.003", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (209.92, -155.11), "Frame.003", (("Geometry", "Reroute.003", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Position.002", "Position"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (342.81, -45.24), "Frame.003", (("Geometry", "Reroute.008", "Output"), ("Index", "Index.002", "Index"), ("Value", "Vector Math.002", "Value"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (1051.49, -286.24), "Frame.002", (("Bundle", "Reroute.002", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (711.33, -248.71), "Frame.006", (("Geometry", "Extrude Mesh", "Mesh"), ("Selection", "Extrude Mesh", "Side"), )),
            "Set Position": ("GeometryNodeSetPosition", (511.13, -35.96), "Frame.001", (("Geometry", "Reroute.007", "Output"), ("Position", "Sample Index", "Value"), )),
            "Sort Elements": ("GeometryNodeSortElements", (30.34, -101.12), "Frame.001", (("Geometry", "Capture Attribute.001", "Geometry"), ("Group ID", "Capture Attribute.001", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1772.5, -171.65), "Frame.002", (("Geometry", "Group.012", "Meshed"), ("Value", "Group.001", "Parameter"), )),
            "Switch": ("GeometryNodeSwitch", (222.08, -37.46), "Frame.004", (("False", "Integer", "Integer"), ("Switch", "Capture Attribute", "Result"), ("True", "Reroute.015", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (1786.66, -289.5), "Frame", (("False", "Integer.001", "Integer"), ("Switch", "Compare.002", "Result"), ("True", "Reroute", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (268.72, -106.15), "Frame.006", (("Vector", "Sample Index.003", "Value"), ("Vector#1", "Position.001", "Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (375.56, -112.9), "Frame.003", (("Vector", "Position.002", "Position"), ("Vector#1", "Sample Index.005", "Value"), )),
            "Viewer": ("GeometryNodeViewer", (-414.42, 709.94), None, (("Value", "Sample Index.001", "Value"), )),
        }