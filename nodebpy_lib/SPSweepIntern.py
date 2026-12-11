from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateSegment import SPInterpolateSegment
from nodebpy_lib.SPRotationMinimizingFrame import SPRotationMinimizingFrame
from nodebpy_lib.SPSegmentDerivatives import SPSegmentDerivatives
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.SPSetNURBSAttributes import SPSetNURBSAttributes
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPSweepIntern(CustomGeometryGroup):
    _name = "SP - Sweep [Intern]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        direction = tree.inputs.menu("Direction", "Normal", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        accurate = tree.inputs.boolean("Accurate", False, structure_type="SINGLE", force_non_field=True)
        samples = tree.inputs.integer("Samples", 0, min_value=2)
        twist = tree.inputs.float("Twist", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        degree_v = tree.inputs.integer("Degree V", 3)
        with tree.inputs.panel("Profile"):
            segment = tree.inputs.geometry("Segment")
            segment_info = tree.inputs.bundle("Segment Info")
            transform = tree.inputs.matrix("Transform", description="Transformation matrix containing the location, rotation and scale of the object")
            location = tree.inputs.vector("Location", (0.0, 0.0, 0.0))
        with tree.inputs.panel("Path"):
            segment_1 = tree.inputs.geometry("Segment")
            segment_info_1 = tree.inputs.bundle("Segment Info")
        cp_grid = tree.outputs.geometry("CP Grid")

        menu_switch = g.MenuSwitch.integer(direction, {"Normal": 1, "Fixed": 0})
        with g.Frame("Profile"):
            reroute = g.Reroute(input=transform).props(width=19.0)
            reroute_1 = g.Reroute(input=segment_info).props(width=19.0)
            reroute_2 = g.Reroute(input=segment).props(width=19.0)
            separate_bundle = g.SeparateBundle(g.Reroute(input=reroute_1.o.output).props(width=19.0))
            separate_bundle.items.string("Type", structure_type="SINGLE")
            separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
            point_count = separate_bundle.items.integer("Point Count", structure_type="SINGLE")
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
            separate_matrix = g.SeparateMatrix(reroute)
            combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_3_row_1, y=separate_matrix.o.column_3_row_2, z=separate_matrix.o.column_3_row_3)
            transform_geometry = g.TransformGeometry(geometry=reroute_2, transform=reroute.o.output.invert(), mode="Matrix").props(width=140.0, hide=True)
            transform_geometry_1 = g.TransformGeometry(geometry=reroute_2, translation=((0.0, 0.0, 0.0) - g.Reroute(input=location).props(width=19.0)).props(hide=True)).props(width=140.0, hide=True)
        reroute_3 = g.Reroute(input=segment_info_1).props(width=19.0)
        with g.Frame("Path"):
            with g.Frame("Eval"):
                reroute_4 = g.Reroute(input=accurate).props(width=19.0)
                reroute_5 = g.Reroute(input=samples).props(width=19.0)
                reroute_6 = g.Reroute(input=reroute_5.o.output).props(width=19.0)
                math_1 = (g.Index().props(hide=True).o.index / (reroute_6.o.output - 1).props(hide=True)).props(hide=True)
                mesh_line = g.MeshLine(reroute_6).props(hide=True)
                separate_bundle_1 = g.SeparateBundle(reroute_3)
                type = separate_bundle_1.items.string("Type", structure_type="SINGLE")
                segment_type = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
                point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
                degree = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
                separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
                knot_support = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
                knot = separate_bundle_1.items.float("Knot", structure_type="FIELD")
                unique_knot = separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
                multiplicity = separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
                compact_knot_length = separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
                scaled_basis = separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
                min_parameter = separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
                max_parameter = separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
                rational = separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
                clamped = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
                cyclic = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
                boolean_math = reroute_4.o.output & cyclic.output
                combine_bundle = g.CombineBundle()
                combine_bundle.items.string(type.output, "Type")
                combine_bundle.items.integer(segment_type.output, "Segment Type")
                combine_bundle.items.integer(point_count_1.output, "Point Count")
                combine_bundle.items.integer(degree.output, "Degree")
                combine_bundle.items.integer(reroute_5.o.output - 1, "Resolution")
                combine_bundle.items.geometry(knot_support.output, "Knot Support")
                combine_bundle.items.float(knot.output, "Knot")
                combine_bundle.items.float(unique_knot.output, "Unique Knot")
                combine_bundle.items.integer(multiplicity.output, "Multiplicity")
                combine_bundle.items.integer(compact_knot_length.output, "Compact Knot Length")
                combine_bundle.items.matrix(scaled_basis.output, "Scaled Basis")
                combine_bundle.items.float(min_parameter.output, "Min Parameter")
                combine_bundle.items.float(max_parameter.output, "Max Parameter")
                combine_bundle.items.boolean(rational.output, "Rational")
                combine_bundle.items.boolean(clamped.output, "Clamped")
                combine_bundle.items.boolean(cyclic.output, "Cyclic")
                sp_segment_derivatives = SPSegmentDerivatives(**{"Control Geom": segment_1, "Parameter Support": mesh_line}, Parameter=math_1, **{"[0,1] Range": reroute_4, "Segment Info": combine_bundle.o.bundle}).props(width=249.61)
            with g.Frame("Interpolation (optional)"):
                reroute_7 = g.Reroute(input=accurate).props(width=19.0)
                reroute_8 = g.Reroute(input=mesh_line.o.mesh).props(width=19.0)
                reroute_9 = g.Reroute(input=sp_segment_derivatives.o.velocity).props(width=19.0)
                reroute_10 = g.Reroute(input=sp_segment_derivatives.o.position).props(width=19.0)
                reroute_11 = g.Reroute(input=sp_segment_derivatives.o.acceleration).props(width=19.0)
                store_named_attribute = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=reroute_8, position=reroute_10).props(hide=True), name="Degree", value=3).props(width=140.0, hide=True)
                sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute, "Fallback Resolution": 23, "Auto Knot Method": 1}).props(width=210.0, hide=True)
                sample_index = (SPInterpolateSegment(CP=store_named_attribute, **{"Segment Info": sp_segment_info, "Parametrization Method": 1}).props(width=180.0) >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())).props(hide=True)
                store_named_attribute_1 = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=reroute_8, position=reroute_9).props(hide=True), name="Degree", value=3).props(width=140.0, hide=True)
                sp_segment_info_1 = SPSegmentInfo(**{"Segment CP": store_named_attribute_1, "Fallback Resolution": 23, "Auto Knot Method": 1}).props(width=210.0, hide=True)
                sample_index_1 = (SPInterpolateSegment(CP=store_named_attribute_1, **{"Segment Info": sp_segment_info_1, "Parametrization Method": 1}).props(width=180.0) >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())).props(hide=True)
                store_named_attribute_2 = g.StoreNamedAttribute.point.integer(g.SetPosition(geometry=reroute_8, position=reroute_11).props(hide=True), name="Degree", value=3).props(width=140.0, hide=True)
                sp_segment_info_2 = SPSegmentInfo(**{"Segment CP": store_named_attribute_2, "Fallback Resolution": 23, "Auto Knot Method": 1}).props(width=210.0, hide=True)
                sample_index_2 = (SPInterpolateSegment(CP=store_named_attribute_2, **{"Segment Info": sp_segment_info_2, "Parametrization Method": 1}).props(width=180.0) >> g.SampleIndex.point.vector(value=g.Position(), index=g.Index())).props(hide=True)
                switch = reroute_7.o.output.switch.vector(reroute_10, sample_index)
                switch_1 = reroute_7.o.output.switch.vector(reroute_9, sample_index_1)
                switch_2 = reroute_7.o.output.switch.vector(reroute_11, sample_index_2)
            reroute_12 = g.Reroute(input=(math_1 * twist).props(hide=True)).props(width=19.0)
            set_position = g.SetPosition(geometry=mesh_line, position=switch).props(hide_inputs=["Selection", "Offset"])
            sp_rotation_minimizing_frame = SPRotationMinimizingFrame(Support=mesh_line, Position=switch, Velocity=switch_1, Acceleration=switch_2, Twist=reroute_12).props(width=250.64)
            _warning = g.Warning.warning(boolean_math, "Accurate not supported on cyclic paths").props(width=198.37)
        with g.Frame("Combine Profile and Path"):
            with g.Frame():
                reroute_13 = g.Reroute(input=reroute_6.o.output).props(width=19.0)
                reroute_14 = g.Reroute(input=point_count.output).props(width=19.0)
                sp_grid_coordinates = SPGridCoordinates(**{"U Count": reroute_14}, Index=g.Index())
            position = g.Position().props(hide=True)
            reroute_15 = g.Reroute(input=sp_grid_coordinates.o.index_u).props(width=19.0)
            reroute_16 = g.Reroute(input=sp_grid_coordinates.o.index_v).props(width=19.0)
            reroute_17 = g.Reroute(input=set_position.o.geometry).props(width=19.0)
            sample_index_3 = g.SampleIndex.point.float(reroute_17, reroute_12, reroute_16).props(hide=True)
            sample_index_4 = (sp_rotation_minimizing_frame >> g.SampleIndex.point.matrix(value=sp_rotation_minimizing_frame.o.matrix, index=sp_grid_coordinates.o.index_v)).props(hide=True)
            reroute_18 = g.Reroute(input=transform_geometry.o.geometry).props(width=19.0)
            project_point = g.SampleIndex.point.vector(reroute_18, position, reroute_15).props(hide=True).o.value.project_point(sample_index_4)
            sample_index_5 = g.SampleIndex.point.float(reroute_18, g.NamedAttribute.float("Weight").o.attribute, reroute_15).props(hide=True)
            sample_index_6 = g.SampleIndex.point.vector(transform_geometry_1, position, reroute_15).props(hide=True)
            with g.Frame("Twist"):
                vector_rotate = g.VectorRotate(vector=sample_index_6, axis=combine_xyz, angle=sample_index_3).props(hide=True)
            vector_math = (vector_rotate.o.vector + g.SampleIndex.point.vector(reroute_17, g.Position(), reroute_16).props(hide=True)).props(hide=True)
            index_switch = g.IndexSwitch.vector(g.Reroute(input=menu_switch.o.output).props(width=19.0), (vector_math, project_point))
        separate_bundle_2 = g.SeparateBundle(g.Reroute(input=reroute_1.o.output).props(width=19.0))
        separate_bundle_2.items.string("Type", structure_type="SINGLE")
        separate_bundle_2.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle_2.items.integer("Point Count", structure_type="SINGLE")
        degree_1 = separate_bundle_2.items.integer("Degree", structure_type="SINGLE")
        separate_bundle_2.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle_2.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle_2.items.float("Knot", structure_type="FIELD")
        unique_knot_1 = separate_bundle_2.items.float("Unique Knot", structure_type="FIELD")
        multiplicity_1 = separate_bundle_2.items.integer("Multiplicity", structure_type="FIELD")
        separate_bundle_2.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle_2.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle_2.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle_2.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle_2.items.boolean("Rational", structure_type="SINGLE")
        clamped_1 = separate_bundle_2.items.boolean("Clamped", structure_type="SINGLE")
        cyclic_1 = separate_bundle_2.items.boolean("Cyclic", structure_type="SINGLE")
        with g.Frame():
            set_shade_smooth = (
                SPGridMesh(**{"U Count": reroute_14, "V Count": reroute_13})
                >> g.SetShadeSmooth.face()
            )
        store_named_attribute_3 = ((set_shade_smooth >> g.SetPosition(position=index_switch)).props(hide=True) >> g.StoreNamedAttribute.point.float(name="Weight", value=sample_index_5)).props(width=140.0)
        (
            ((SPSetNURBSAttributes(**{"CP Grid": store_named_attribute_3, "Degree U": degree_1.output, "Degree V": degree_v, "Clamped U": clamped_1.output, "Clamped V": True, "Cyclic U": cyclic_1.output}).props(width=287.72) >> g.StoreNamedAttribute.point.float(name="Knot U", value=unique_knot_1.output)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity U", value=multiplicity_1.output)).props(width=140.0)
            >> cp_grid
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (517.05, -713.53), "Frame.001", (("Boolean", "Reroute.007", "Output"), ("Boolean#1", "Separate Bundle", "Cyclic"), )),
            "Combine Bundle": ("NodeCombineBundle", (305.64, -500.25), "Frame.001", (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (410.22, -239.89), "Frame.012", (("X", "Separate Matrix", "Column 3 Row 1"), ("Y", "Separate Matrix", "Column 3 Row 2"), ("Z", "Separate Matrix", "Column 3 Row 3"), )),
            "Frame": ("NodeFrame", (30.18, -156.18), "Frame.011", ()),
            "Frame.001": ("NodeFrame", (30.18, -130.33), "Frame.002", ()),
            "Frame.002": ("NodeFrame", (-2450.12, -637.49), None, ()),
            "Frame.003": ("NodeFrame", (950.81, -149.29), "Frame.002", ()),
            "Frame.005": ("NodeFrame", (1100.12, 1031.06), None, ()),
            "Frame.010": ("NodeFrame", (992.12, -110.71), "Frame.011", ()),
            "Frame.011": ("NodeFrame", (120.71, 427.65), None, ()),
            "Frame.012": ("NodeFrame", (-922.91, 1122.97), None, ()),
            "Group": ("GeometryNodeGroup", (2580.36, -56.16), "Frame.002", (("Acceleration", "Switch.004", "Output"), ("Position", "Switch.002", "Output"), ("Support", "Mesh Line", "Mesh"), ("Twist", "Reroute.031", "Output"), ("Velocity", "Switch.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3159.71, 426.84), None, ()),
            "Group Output": ("NodeGroupOutput", (3420.7, 308.04), None, (("CP Grid", "Store Named Attribute.006", "Geometry"), )),
            "Group.008": ("GeometryNodeGroup", (2345.51, 474.21), None, (("CP Grid", "Store Named Attribute.001", "Geometry"), ("Clamped U", "Separate Bundle.002", "Clamped"), ("Cyclic U", "Separate Bundle.002", "Cyclic"), ("Degree U", "Separate Bundle.002", "Degree"), ("Degree V", "Group Input", "Degree V"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1411.26, -342.36), "Frame.011", (("0", "Vector Math", "Vector"), ("1", "Project Point", "Vector"), ("Index", "Reroute", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (30.2, -182.5), "Frame", ()),
            "Index.002": ("GeometryNodeInputIndex", (153.97, -40.29), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (952.64, -194.84), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (952.64, -354.87), "Frame.003", ()),
            "Index.005": ("GeometryNodeInputIndex", (952.64, -514.9), "Frame.003", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (72.06, -314.04), "Frame.001", (("Value", "Reroute.015", "Output"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (152.28, -77.98), "Frame.001", (("Value", "Reroute.001", "Output"), )),
            "Invert Matrix.003": ("FunctionNodeInvertMatrix", (240.49, -133.07), "Frame.012", (("Matrix", "Reroute.013", "Output"), )),
            "Math": ("ShaderNodeMath", (311.41, -62.5), "Frame.001", (("Value", "Index.002", "Index"), ("Value#1", "Integer Math.002", "Value"), )),
            "Math.001": ("ShaderNodeMath", (992.09, -41.67), "Frame.002", (("Value", "Math", "Value"), ("Value#1", "Group Input", "Twist"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-1548.41, 501.37), None, (("Menu", "Group Input", "Direction"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (214.41, -140.79), "Frame.001", (("Count", "Reroute.001", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (535.35, -351.99), "Frame.011", ()),
            "Position": ("GeometryNodeInputPosition", (499.39, -80.04), "Frame.011", ()),
            "Position.001": ("GeometryNodeInputPosition", (521.84, -487.7), "Frame.011", ()),
            "Position.003": ("GeometryNodeInputPosition", (952.64, -136.24), "Frame.003", ()),
            "Position.004": ("GeometryNodeInputPosition", (952.64, -296.27), "Frame.003", ()),
            "Position.005": ("GeometryNodeInputPosition", (952.64, -456.3), "Frame.003", ()),
            "Project Point": ("FunctionNodeProjectPoint", (957.1, -519.79), "Frame.011", (("Transform", "Sample Index.002", "Value"), ("Vector", "Sample Index.001", "Value"), )),
            "Reroute": ("NodeReroute", (1339.86, -41.06), "Frame.011", (("Input", "Menu Switch", "Output"), )),
            "Reroute.001": ("NodeReroute", (118.87, -108.09), "Frame.001", (("Input", "Reroute.015", "Output"), )),
            "Reroute.002": ("NodeReroute", (50.51, -59.77), "Frame", (("Input", "Separate Bundle.003", "Point Count"), )),
            "Reroute.003": ("NodeReroute", (52.48, -91.29), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.004": ("NodeReroute", (620.72, -240.88), "Frame.011", (("Input", "Set Position.004", "Geometry"), )),
            "Reroute.005": ("NodeReroute", (1845.48, 473.41), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.006": ("NodeReroute", (620.72, -138.88), "Frame.011", (("Input", "Transform Geometry.001", "Geometry"), )),
            "Reroute.007": ("NodeReroute", (350.52, -324.79), "Frame.001", (("Input", "Group Input", "Accurate"), )),
            "Reroute.009": ("NodeReroute", (35.21, -303.23), "Frame.012", (("Input", "Group Input", "Location"), )),
            "Reroute.010": ("NodeReroute", (210.96, -446.58), "Frame.012", (("Input", "Reroute.014", "Output"), )),
            "Reroute.011": ("NodeReroute", (-2795.19, -550.5), None, (("Input", "Group Input", "Segment Info#1"), )),
            "Reroute.012": ("NodeReroute", (57.21, -153.45), "Frame.003", (("Input", "SP - Derivatives at Segment Parameters", "Velocity"), )),
            "Reroute.013": ("NodeReroute", (35.21, -269.23), "Frame.012", (("Input", "Group Input", "Transform"), )),
            "Reroute.014": ("NodeReroute", (35.21, -235.23), "Frame.012", (("Input", "Group Input", "Segment Info"), )),
            "Reroute.015": ("NodeReroute", (48.64, -133.86), "Frame.001", (("Input", "Group Input", "Samples"), )),
            "Reroute.017": ("NodeReroute", (38.7, -185.85), "Frame.012", (("Input", "Group Input", "Segment"), )),
            "Reroute.018": ("NodeReroute", (620.72, -172.88), "Frame.011", (("Input", "SP - Grid Coordinates", "Index U"), )),
            "Reroute.023": ("NodeReroute", (620.72, -206.88), "Frame.011", (("Input", "SP - Grid Coordinates", "Index V"), )),
            "Reroute.024": ("NodeReroute", (79.8, -127.41), "Frame.003", (("Input", "SP - Derivatives at Segment Parameters", "Position"), )),
            "Reroute.025": ("NodeReroute", (35.21, -175.04), "Frame.003", (("Input", "SP - Derivatives at Segment Parameters", "Acceleration"), )),
            "Reroute.026": ("NodeReroute", (1126.95, -47.14), "Frame.003", (("Input", "Group Input", "Accurate"), )),
            "Reroute.028": ("NodeReroute", (44.4, -289.13), "Frame.003", (("Input", "Mesh Line", "Mesh"), )),
            "Reroute.031": ("NodeReroute", (2491.23, -50.66), "Frame.002", (("Input", "Math.001", "Value"), )),
            "SP - Derivatives at Segment Parameters": ("GeometryNodeGroup", (492.21, -152.93), "Frame.001", (("Control Geom", "Group Input", "Segment#1"), ("Parameter", "Math", "Value"), ("Parameter Support", "Mesh Line", "Mesh"), ("Segment Info", "Combine Bundle", "Bundle"), ("[0,1] Range", "Reroute.007", "Output"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (217.52, -50.4), "Frame", (("Index", "Index.001", "Index"), ("U Count", "Reroute.002", "Output"), )),
            "SP - Grid Coordinates.002": ("GeometryNodeGroup", (29.93, -69.95), "Frame.005", (("U Count", "Reroute.002", "Output"), ("V Count", "Reroute.003", "Output"), )),
            "SP - Interpolate Segment": ("GeometryNodeGroup", (738.37, -55.77), "Frame.003", (("CP", "Store Named Attribute", "Geometry"), ("Segment Info", "SP - Segment Info.002", "Segment Info"), )),
            "SP - Interpolate Segment.001": ("GeometryNodeGroup", (738.96, -235.07), "Frame.003", (("CP", "Store Named Attribute.002", "Geometry"), ("Segment Info", "SP - Segment Info.003", "Segment Info"), )),
            "SP - Interpolate Segment.002": ("GeometryNodeGroup", (736.99, -406.28), "Frame.003", (("CP", "Store Named Attribute.003", "Geometry"), ("Segment Info", "SP - Segment Info.004", "Segment Info"), )),
            "SP - Segment Info.002": ("GeometryNodeGroup", (484.96, -216.11), "Frame.003", (("Segment CP", "Store Named Attribute", "Geometry"), )),
            "SP - Segment Info.003": ("GeometryNodeGroup", (484.96, -372.5), "Frame.003", (("Segment CP", "Store Named Attribute.002", "Geometry"), )),
            "SP - Segment Info.004": ("GeometryNodeGroup", (484.96, -528.89), "Frame.003", (("Segment CP", "Store Named Attribute.003", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (750.7, -313.9), "Frame.011", (("Geometry", "Reroute.004", "Output"), ("Index", "Reroute.023", "Output"), ("Value", "Position.001", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (775.43, -510.88), "Frame.011", (("Geometry", "Reroute.006", "Output"), ("Index", "Reroute.018", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (770.78, -579.16), "Frame.011", (("Geometry", "Group", "Support"), ("Index", "SP - Grid Coordinates", "Index V"), ("Value", "Group", "Matrix"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (750.7, -256.4), "Frame.011", (("Geometry", "Reroute.006", "Output"), ("Index", "Reroute.018", "Output"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (952.64, -103.13), "Frame.003", (("Geometry", "SP - Interpolate Segment", "Output"), ("Index", "Index.003", "Index"), ("Value", "Position.003", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (747.37, -143.73), "Frame.011", (("Geometry", "Transform Geometry.002", "Geometry"), ("Index", "Reroute.018", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.010": ("GeometryNodeSampleIndex", (952.64, -263.16), "Frame.003", (("Geometry", "SP - Interpolate Segment.001", "Output"), ("Index", "Index.004", "Index"), ("Value", "Position.004", "Position"), )),
            "Sample Index.011": ("GeometryNodeSampleIndex", (952.64, -423.19), "Frame.003", (("Geometry", "SP - Interpolate Segment.002", "Output"), ("Index", "Index.005", "Index"), ("Value", "Position.005", "Position"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (750.7, -198.91), "Frame.011", (("Geometry", "Reroute.004", "Output"), ("Index", "Reroute.023", "Output"), ("Value", "Reroute.031", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (30.19, -492.83), "Frame.001", (("Bundle", "Reroute.011", "Output"), )),
            "Separate Bundle.002": ("NodeSeparateBundle", (2044.02, 255.38), None, (("Bundle", "Reroute.005", "Output"), )),
            "Separate Bundle.003": ("NodeSeparateBundle", (410.22, -382.35), "Frame.012", (("Bundle", "Reroute.010", "Output"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (240.49, -233.02), "Frame.012", (("Matrix", "Reroute.013", "Output"), )),
            "Set Position": ("GeometryNodeSetPosition", (1922.41, 517.04), None, (("Geometry", "Set Shade Smooth", "Mesh"), ("Position", "Index Switch", "Output"), )),
            "Set Position.002": ("GeometryNodeSetPosition", (123.1, -225.76), "Frame.003", (("Geometry", "Reroute.028", "Output"), ("Position", "Reroute.024", "Output"), )),
            "Set Position.003": ("GeometryNodeSetPosition", (123.1, -324.46), "Frame.003", (("Geometry", "Reroute.028", "Output"), ("Position", "Reroute.012", "Output"), )),
            "Set Position.004": ("GeometryNodeSetPosition", (2275.23, -37.89), "Frame.002", (("Geometry", "Mesh Line", "Mesh"), ("Position", "Switch.002", "Output"), )),
            "Set Position.005": ("GeometryNodeSetPosition", (123.1, -423.16), "Frame.003", (("Geometry", "Reroute.028", "Output"), ("Position", "Reroute.025", "Output"), )),
            "Set Shade Smooth": ("GeometryNodeSetShadeSmooth", (199.86, -57.92), "Frame.005", (("Mesh", "SP - Grid Coordinates.002", "Mesh"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (302.96, -173.61), "Frame.003", (("Geometry", "Set Position.002", "Geometry"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2107.81, 565.8), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (302.96, -323.38), "Frame.003", (("Geometry", "Set Position.003", "Geometry"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (302.96, -473.16), "Frame.003", (("Geometry", "Set Position.005", "Geometry"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (2702.99, 395.16), None, (("Geometry", "Group.008", "CP Grid"), ("Value", "Separate Bundle.002", "Unique Knot"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (2869.16, 369.65), None, (("Geometry", "Store Named Attribute.005", "Geometry"), ("Value", "Separate Bundle.002", "Multiplicity"), )),
            "Switch.002": ("GeometryNodeSwitch", (1164.22, -112.98), "Frame.003", (("False", "Reroute.024", "Output"), ("Switch", "Reroute.026", "Output"), ("True", "Sample Index.004", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (1164.83, -265.62), "Frame.003", (("False", "Reroute.012", "Output"), ("Switch", "Reroute.026", "Output"), ("True", "Sample Index.010", "Value"), )),
            "Switch.004": ("GeometryNodeSwitch", (1163.61, -421.92), "Frame.003", (("False", "Reroute.025", "Output"), ("Switch", "Reroute.026", "Output"), ("True", "Sample Index.011", "Value"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (410.22, -126.24), "Frame.012", (("Geometry", "Reroute.017", "Output"), ("Transform", "Invert Matrix.003", "Matrix"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (410.22, -55.13), "Frame.012", (("Geometry", "Reroute.017", "Output"), ("Translation", "Vector Math.001", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (1201.85, -264.05), "Frame.011", (("Vector", "Vector Rotate.001", "Vector"), ("Vector#1", "Sample Index", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (240.49, -69.41), "Frame.012", (("Vector#1", "Reroute.009", "Output"), )),
            "Vector Rotate.001": ("ShaderNodeVectorRotate", (29.99, -49.94), "Frame.010", (("Angle", "Sample Index.012", "Value"), ("Axis", "Combine XYZ", "Vector"), ("Vector", "Sample Index.005", "Value"), )),
            "Warning": ("GeometryNodeWarning", (847.5, -850.08), "Frame.002", (("Show", "Boolean Math", "Boolean"), )),
        }