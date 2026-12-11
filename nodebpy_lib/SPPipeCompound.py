from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCurveTorsionFromDerivatives import SPCurveTorsionFromDerivatives
from nodebpy_lib.SPEvaluateSegment import SPEvaluateSegment
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPPrepareWire import SPPrepareWire
from nodebpy_lib.SPRebuildContourControlGeom import SPRebuildContourControlGeom
from nodebpy_lib.SPSegmentIterator import SPSegmentIterator
from nodebpy_lib.SPSetPatchInstanceType import SPSetPatchInstanceType
from nodebpy_lib.utils.SPIsWireClosed import SPIsWireClosed
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.SPWireInfo import SPWireInfo
from nodebpy_lib.utils.math_utils.SPCurveNormalFromDerivatives import SPCurveNormalFromDerivatives


class SPPipeCompound(CustomGeometryGroup):
    _name = "SP - Pipe Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        profile = tree.inputs.object("Profile")
        input = tree.inputs.float("Input", 0.0, subtype="ANGLE")
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_curve_torsion_from_derivatives = SPCurveTorsionFromDerivatives().props(width=295.62)
        _sp_curve_normal_from_derivatives = SPCurveNormalFromDerivatives().props(width=295.62)
        object_info = g.ObjectInfo(profile)
        sp_prepare_wire = SPPrepareWire(Wire=g.RealizeInstances(geometry)).props(width=200.0)
        with g.Frame("Sample"):
            closure_zone = g.ClosureZone()
            closure_zone.inputs.integer("Index")
            segment = closure_zone.inputs.geometry("Segment")
            segment_info = closure_zone.inputs.bundle("Segment Info")
            closure_zone.inputs.integer("Segment Count")
            geometry_2 = closure_zone.outputs.geometry("Geometry")
            separate_bundle = g.SeparateBundle(segment_info.output)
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
            combine_bundle.items.string(type.output, "Type")
            combine_bundle.items.integer(segment_type.output, "Segment Type")
            combine_bundle.items.integer(point_count.output, "Point Count")
            combine_bundle.items.integer(degree.output, "Degree")
            combine_bundle.items.integer((point_count.output - 1).props(hide=True), "Resolution")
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
            mesh_to_curve = (
                SPEvaluateSegment(**{"Segment CP": segment.output, "Segment Info": combine_bundle.o.bundle}).props(width=259.48)
                >> g.MeshToCurve()
            )
            mesh_to_curve >> geometry_2.input
            sp_segment_iterator = SPSegmentIterator(**{"Wire Control Geom": g.RealizeInstances(sp_prepare_wire)}, Closure=closure_zone.closure).props(width=259.48)
        realize_instances = (
            (g.SplitToInstances.edge(sp_prepare_wire, group_id=sp_prepare_wire.o.segment_index) >> g.MeshToCurve()).props(hide=True)
            >> g.SetCurveTilt(tilt=input)
            >> g.RealizeInstances()
        )
        realize_instances_1 = (
            (SPRebuildContourControlGeom(**{"Target meshed Curve": object_info.o.geometry, "Keep Position Global": True}).props(width=256.76) >> g.SeparateGeometry.instance(selection=g.Compare.integer.equal(g.Index(), 0)) >> g.TransformGeometry(transform=object_info.o.transform.invert(), mode="Matrix")).props(width=140.0)
            >> g.RealizeInstances()
        )
        with g.Frame("Sample"):
            closure_zone_1 = g.ClosureZone()
            closure_zone_1.inputs.integer("Index")
            segment_1 = closure_zone_1.inputs.geometry("Segment")
            segment_info_1 = closure_zone_1.inputs.bundle("Segment Info")
            closure_zone_1.inputs.integer("Segment Count")
            geometry_3 = closure_zone_1.outputs.geometry("Geometry")
            separate_bundle_1 = g.SeparateBundle(segment_info_1.output)
            type_1 = separate_bundle_1.items.string("Type", structure_type="SINGLE")
            segment_type_1 = separate_bundle_1.items.integer("Segment Type", structure_type="SINGLE")
            point_count_1 = separate_bundle_1.items.integer("Point Count", structure_type="SINGLE")
            degree_1 = separate_bundle_1.items.integer("Degree", structure_type="SINGLE")
            separate_bundle_1.items.integer("Resolution", structure_type="SINGLE")
            knot_support_1 = separate_bundle_1.items.geometry("Knot Support", structure_type="SINGLE")
            knot_1 = separate_bundle_1.items.float("Knot", structure_type="FIELD")
            unique_knot_1 = separate_bundle_1.items.float("Unique Knot", structure_type="FIELD")
            multiplicity_1 = separate_bundle_1.items.integer("Multiplicity", structure_type="FIELD")
            compact_knot_length_1 = separate_bundle_1.items.integer("Compact Knot Length", structure_type="SINGLE")
            scaled_basis_1 = separate_bundle_1.items.matrix("Scaled Basis", structure_type="SINGLE")
            min_parameter_1 = separate_bundle_1.items.float("Min Parameter", structure_type="SINGLE")
            max_parameter_1 = separate_bundle_1.items.float("Max Parameter", structure_type="SINGLE")
            rational_1 = separate_bundle_1.items.boolean("Rational", structure_type="SINGLE")
            clamped_1 = separate_bundle_1.items.boolean("Clamped", structure_type="SINGLE")
            cyclic_1 = separate_bundle_1.items.boolean("Cyclic", structure_type="SINGLE")
            combine_bundle_1 = g.CombineBundle()
            combine_bundle_1.items.string(type_1.output, "Type")
            combine_bundle_1.items.integer(segment_type_1.output, "Segment Type")
            combine_bundle_1.items.integer(point_count_1.output, "Point Count")
            combine_bundle_1.items.integer(degree_1.output, "Degree")
            combine_bundle_1.items.integer((point_count_1.output - 1).props(hide=True), "Resolution")
            combine_bundle_1.items.geometry(knot_support_1.output, "Knot Support")
            combine_bundle_1.items.float(knot_1.output, "Knot")
            combine_bundle_1.items.float(unique_knot_1.output, "Unique Knot")
            combine_bundle_1.items.integer(multiplicity_1.output, "Multiplicity")
            combine_bundle_1.items.integer(compact_knot_length_1.output, "Compact Knot Length")
            combine_bundle_1.items.matrix(scaled_basis_1.output, "Scaled Basis")
            combine_bundle_1.items.float(min_parameter_1.output, "Min Parameter")
            combine_bundle_1.items.float(max_parameter_1.output, "Max Parameter")
            combine_bundle_1.items.boolean(rational_1.output, "Rational")
            combine_bundle_1.items.boolean(clamped_1.output, "Clamped")
            combine_bundle_1.items.boolean(cyclic_1.output, "Cyclic")
            sp_evaluate_segment = SPEvaluateSegment(**{"Segment CP": segment_1.output, "Segment Info": combine_bundle_1.o.bundle}).props(width=259.48)
            sp_evaluate_segment >> geometry_3.input
            sp_segment_iterator_1 = SPSegmentIterator(**{"Wire Control Geom": realize_instances_1}, Closure=closure_zone_1.closure).props(width=259.48)
        sp_wire_info = SPWireInfo(**{"Is Closed": SPIsWireClosed(**{"Wire Control Geom": realize_instances_1})}).props(width=256.76)
        sample_index = g.SampleIndex.point.integer(realize_instances_1, sp_wire_info.o.segment_count)
        split_to_instances = g.SplitToInstances.edge(realize_instances_1, group_id=sp_wire_info.o.segment_index)
        with g.Frame("Normal/Interpolate mode"):
            boolean = g.Boolean()
            _reroute = g.Reroute().props(label="To finish. Not good enough", width=19.0)
            switch = boolean.o.boolean.switch.geometry(realize_instances, sp_segment_iterator)
            switch_1 = boolean.o.boolean.switch.geometry(split_to_instances, sp_segment_iterator_1)
        split_to_instances_1 = (
            switch
            >> g.CurveToMesh(profile_curve=switch_1 >> g.MeshToCurve() >> g.RealizeInstances())
            >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
        )
        with g.Frame("Interpolate"):
            for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances_1.o.instances)
            geometry_4 = for_each.generated_items.geometry(name="Geometry")
            realize_instances_2 = g.RealizeInstances(for_each.input.o.element)
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": realize_instances_2}).props(width=160.0)
            sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=realize_instances_2, **{"U Count": sp_retrieve_grid_size.o.u_count, "V Count": sp_retrieve_grid_size.o.v_count}).props(width=259.48)
            g.GeometryToInstance(sp_interpolate_bezier_patch_uniform) >> geometry_4.input
        store_named_attribute = g.StoreNamedAttribute.instance.boolean(split_to_instances_1, name="Flip_Normal", value=g.Compare.integer.equal(g.Index().o.index % sample_index, sample_index.o.value - 1))
        (
            SPSetPatchInstanceType(Geometry=boolean.o.boolean.switch.geometry(store_named_attribute, geometry_4.output), Menu="Bezier Surface")
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean": ("FunctionNodeInputBool", (30.1, -36.08), "Frame.004", ()),
            "Closure Input": ("NodeClosureInput", (30.16, -181.39), "Frame", ()),
            "Closure Input.001": ("NodeClosureInput", (30.11, -59.07), "Frame.002", ()),
            "Closure Output": ("NodeClosureOutput", (1151.0, -221.07), "Frame", (("Geometry", "Group.007", "Meshed"), )),
            "Closure Output.001": ("NodeClosureOutput", (1366.36, -317.63), "Frame.002", (("Geometry", "Mesh to Curve.002", "Curve"), )),
            "Combine Bundle": ("NodeCombineBundle", (571.47, -272.78), "Frame", (("Clamped", "Separate Bundle", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Knot", "Separate Bundle", "Knot"), ("Knot Support", "Separate Bundle", "Knot Support"), ("Max Parameter", "Separate Bundle", "Max Parameter"), ("Min Parameter", "Separate Bundle", "Min Parameter"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Point Count", "Separate Bundle", "Point Count"), ("Rational", "Separate Bundle", "Rational"), ("Resolution", "Integer Math.002", "Value"), ("Scaled Basis", "Separate Bundle", "Scaled Basis"), ("Segment Type", "Separate Bundle", "Segment Type"), ("Type", "Separate Bundle", "Type"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Combine Bundle.001": ("NodeCombineBundle", (571.42, -150.47), "Frame.002", (("Clamped", "Separate Bundle.001", "Clamped"), ("Compact Knot Length", "Separate Bundle.001", "Compact Knot Length"), ("Cyclic", "Separate Bundle.001", "Cyclic"), ("Degree", "Separate Bundle.001", "Degree"), ("Knot", "Separate Bundle.001", "Knot"), ("Knot Support", "Separate Bundle.001", "Knot Support"), ("Max Parameter", "Separate Bundle.001", "Max Parameter"), ("Min Parameter", "Separate Bundle.001", "Min Parameter"), ("Multiplicity", "Separate Bundle.001", "Multiplicity"), ("Point Count", "Separate Bundle.001", "Point Count"), ("Rational", "Separate Bundle.001", "Rational"), ("Resolution", "Integer Math.003", "Value"), ("Scaled Basis", "Separate Bundle.001", "Scaled Basis"), ("Segment Type", "Separate Bundle.001", "Segment Type"), ("Type", "Separate Bundle.001", "Type"), ("Unique Knot", "Separate Bundle.001", "Unique Knot"), )),
            "Compare": ("FunctionNodeCompare", (2173.1, -384.71), None, (("A", "Integer Math", "Value"), ("B", "Integer Math.001", "Value"), )),
            "Compare.001": ("FunctionNodeCompare", (-782.26, -464.06), None, (("A", "Index.001", "Index"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (2284.68, 43.02), None, (("Curve", "Switch.002", "Output"), ("Profile Curve", "Realize Instances.003", "Geometry"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (30.0, -125.19), "Frame.001", (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1128.67, -56.23), "Frame.001", (("Geometry", "Geometry to Instance", "Instances"), )),
            "Frame": ("NodeFrame", (-439.41, -666.49), None, ()),
            "Frame.001": ("NodeFrame", (2725.41, -472.2), None, ()),
            "Frame.002": ("NodeFrame", (-686.65, 985.27), None, ()),
            "Frame.004": ("NodeFrame", (1311.88, 115.98), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (937.18, -90.41), "Frame.001", (("Geometry", "Group.008", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-1344.47, -58.16), None, ()),
            "Group Output": ("NodeGroupOutput", (4654.69, 74.8), None, (("Geometry", "Group.002", "Geometry"), )),
            "Group.002": ("GeometryNodeGroup", (4429.17, 81.25), None, (("Geometry", "Switch.001", "Output"), )),
            "Group.003": ("GeometryNodeGroup", (-911.12, -246.74), None, (("Target meshed Curve", "Object Info", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (636.75, -334.56), None, (("Is Closed", "SP - Is Wire Closed.001", "Is Closed"), )),
            "Group.006": ("GeometryNodeGroup", (1360.45, -36.29), "Frame", (("Closure", "Closure Output", "Closure"), ("Wire Control Geom", "Realize Instances.002", "Geometry"), )),
            "Group.007": ("GeometryNodeGroup", (763.35, -158.58), "Frame", (("Segment CP", "Closure Input", "Segment"), ("Segment Info", "Combine Bundle", "Bundle"), )),
            "Group.008": ("GeometryNodeGroup", (621.45, -98.53), "Frame.001", (("Geometry", "Realize Instances.004", "Geometry"), ("U Count", "SP - Retrieve Grid Size", "U Count"), ("V Count", "SP - Retrieve Grid Size", "V Count"), )),
            "Group.009": ("GeometryNodeGroup", (1546.68, -465.84), "Frame.002", (("Closure", "Closure Output.001", "Closure"), ("Wire Control Geom", "Realize Instances.005", "Geometry"), )),
            "Group.010": ("GeometryNodeGroup", (763.3, -36.26), "Frame.002", (("Segment CP", "Closure Input.001", "Segment"), ("Segment Info", "Combine Bundle.001", "Bundle"), )),
            "Group.018": ("GeometryNodeGroup", (1858.89, 778.48), None, ()),
            "Group.019": ("GeometryNodeGroup", (1867.38, 407.95), None, ()),
            "Index": ("GeometryNodeInputIndex", (1756.97, -449.76), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (-995.46, -550.72), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (1977.65, -423.29), None, (("Value", "Index", "Index"), ("Value#1", "Sample Index", "Value"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (1965.44, -571.44), None, (("Value", "Sample Index", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (377.34, -390.0), "Frame", (("Value", "Separate Bundle", "Point Count"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (377.28, -267.68), "Frame.002", (("Value", "Separate Bundle.001", "Point Count"), )),
            "Invert Matrix": ("FunctionNodeInvertMatrix", (-777.09, -663.68), None, (("Matrix", "Object Info", "Transform"), )),
            "Mesh Island": ("GeometryNodeInputMeshIsland", (2273.13, -126.07), None, ()),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-54.7, -31.79), None, (("Mesh", "Split to Instances.002", "Instances"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (1836.6, -112.93), None, (("Mesh", "Switch", "Output"), )),
            "Mesh to Curve.002": ("GeometryNodeMeshToCurve", (1075.8, -96.89), "Frame.002", (("Mesh", "Group.010", "Meshed"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-1174.95, -284.71), None, (("Object", "Group Input", "Profile"), )),
            "Realize Instances": ("GeometryNodeRealizeInstances", (-996.76, 67.71), None, (("Geometry", "Group Input", "Geometry"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (324.04, -48.04), None, (("Geometry", "Set Curve Tilt", "Curve"), )),
            "Realize Instances.002": ("GeometryNodeRealizeInstances", (-71.95, -316.63), None, (("Geometry", "Transform Geometry.005", "Geometry"), )),
            "Realize Instances.003": ("GeometryNodeRealizeInstances", (2009.92, -103.52), None, (("Geometry", "Mesh to Curve.001", "Curve"), )),
            "Realize Instances.004": ("GeometryNodeRealizeInstances", (233.33, -152.55), "Frame.001", (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Realize Instances.005": ("GeometryNodeRealizeInstances", (1310.61, -553.48), "Frame.002", (("Geometry", "SP - Prepare Wire", "Wire"), )),
            "Reroute.001": ("NodeReroute", (124.49, -118.68), "Frame.004", ()),
            "SP - Is Wire Closed.001": ("GeometryNodeGroup", (449.65, -346.76), None, (("Wire Control Geom", "Realize Instances.002", "Geometry"), )),
            "SP - Prepare Wire": ("GeometryNodeGroup", (-830.58, 170.49), None, (("Wire", "Realize Instances", "Geometry"), )),
            "SP - Retrieve Grid Size": ("GeometryNodeGroup", (425.64, -201.75), "Frame.001", (("Mesh Grid", "Realize Instances.004", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (1750.41, -508.73), None, (("Geometry", "Realize Instances.002", "Geometry"), ("Value", "Group.004", "Segment Count"), )),
            "Separate Bundle": ("NodeSeparateBundle", (216.7, -278.31), "Frame", (("Bundle", "Closure Input", "Segment Info"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (216.65, -155.99), "Frame.002", (("Bundle", "Closure Input.001", "Segment Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-543.72, -238.05), None, (("Geometry", "Group.003", "Prepared Wires"), ("Selection", "Compare.001", "Result"), )),
            "Set Curve Tilt": ("GeometryNodeSetCurveTilt", (142.21, -29.77), None, (("Curve", "Mesh to Curve", "Curve"), ("Tilt", "Group Input", "Input"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (2442.2, 20.85), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Group ID", "Mesh Island", "Island Index"), )),
            "Split to Instances.001": ("GeometryNodeSplitToInstances", (1033.78, -218.36), None, (("Geometry", "Realize Instances.002", "Geometry"), ("Group ID", "Group.004", "Segment Index"), )),
            "Split to Instances.002": ("GeometryNodeSplitToInstances", (-225.37, 108.39), None, (("Geometry", "SP - Prepare Wire", "Wire"), ("Group ID", "SP - Prepare Wire", "Segment Index"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (3417.06, 20.08), None, (("Geometry", "Split to Instances", "Instances"), ("Value", "Compare", "Result"), )),
            "Switch": ("GeometryNodeSwitch", (338.7, -252.24), "Frame.004", (("False", "Split to Instances.001", "Instances"), ("Switch", "Boolean", "Boolean"), ("True", "Group.006", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (4048.28, 116.35), None, (("False", "Store Named Attribute", "Geometry"), ("Switch", "Boolean", "Boolean"), ("True", "For Each Geometry Element Output", "Geometry#1"), )),
            "Switch.002": ("GeometryNodeSwitch", (345.12, -75.48), "Frame.004", (("False", "Realize Instances.001", "Geometry"), ("Switch", "Boolean", "Boolean"), ("True", "Group.009", "Geometry"), )),
            "Transform Geometry.005": ("GeometryNodeTransform", (-309.29, -320.27), None, (("Geometry", "Separate Geometry", "Selection"), ("Transform", "Invert Matrix", "Matrix"), )),
        }