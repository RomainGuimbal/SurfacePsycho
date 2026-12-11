from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreContourKnot import SPStoreContourKnot
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal


class SPStoreFlatPatchAttributes(CustomGeometryGroup):
    _name = "SP - Store FlatPatch Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_store_flatpatch_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry", description="Geometry to store a new attribute with the given name on")
        orient = tree.inputs.boolean("Orient", False)
        transform = tree.inputs.matrix("Transform")
        flip_normal = tree.inputs.boolean("Flip Normal", False)
        contour_attributes = tree.inputs.bundle("Contour Attributes")
        output = tree.outputs.geometry("Output")

        reroute = g.Reroute(input=flip_normal).props(width=19.0)
        separate_bundle = g.SeparateBundle(contour_attributes)
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="FIELD")
        segment_point_count = separate_bundle.items.integer("Segment Point Count", structure_type="FIELD")
        segment_degree = separate_bundle.items.integer("Segment Degree", structure_type="FIELD")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="FIELD")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        cp = separate_bundle.items.geometry("CP", structure_type="SINGLE")
        cp_exists = separate_bundle.items.boolean("CP Exists", structure_type="FIELD")
        cp_weight = separate_bundle.items.float("CP Weight", structure_type="FIELD")
        cp_wire = separate_bundle.items.integer("CP Wire", structure_type="FIELD")
        segment_count_per_wire = separate_bundle.items.integer("Segment Count per Wire", structure_type="FIELD")
        closed_wire = separate_bundle.items.boolean("Closed Wire", structure_type="FIELD")
        with g.Frame():
            integer_math = g.DomainSize(knot_support.output).props(hide=True).o.point_count.max(g.DomainSize(cp.output).props(hide=True).o.point_count)
            points = g.Points(count=(integer_math - g.DomainSize(geometry).props(hide=True).o.point_count).max(0), radius=0.0)
            join_geometry = g.JoinGeometry((geometry, g.PointsToVertices(points)))
        with g.Frame("Segment aligned"):
            reroute_1 = g.Reroute(input=knot_support.output).props(width=19.0)
            reroute_2 = g.Reroute(input=segment_point_count.output).props(width=19.0)
            reroute_3 = g.Reroute(input=clamped.output).props(width=19.0)
            reroute_4 = g.Reroute(input=segment_type.output).props(width=19.0)
            reroute_5 = g.Reroute(input=cyclic.output).props(width=19.0)
            reroute_6 = g.Reroute(input=segment_degree.output).props(width=19.0)
        with g.Frame("CP Aligned"):
            reroute_7 = g.Reroute(input=cp_weight.output).props(width=19.0)
            reroute_8 = g.Reroute(input=cp_wire.output).props(width=19.0)
            reroute_9 = g.Reroute(input=cp_exists.output).props(width=19.0)
        with g.Frame("Wire Aligned"):
            reroute_10 = g.Reroute(input=segment_count_per_wire.output).props(width=19.0)
            reroute_11 = g.Reroute(input=closed_wire.output).props(width=19.0)
        with g.Frame("Segment aligned attributes"):
            store_named_attribute = (((((join_geometry >> g.StoreNamedAttribute.point.integer(name="CP_count", value=reroute_2)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute_6)).props(width=168.53) >> g.StoreNamedAttribute.point.integer(name="Type", value=reroute_4)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="IsClamped", value=reroute_3)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="IsPeriodic", value=reroute_5)).props(label="DEPRECATED", width=168.53)
        with g.Frame("CP aligned attributes"):
            index = g.Index()
            reroute_12 = g.Reroute(input=transform).props(width=19.0)
            reroute_13 = g.Reroute(input=cp.output).props(width=19.0)
            reroute_14 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            reroute_15 = g.Reroute(input=reroute_11.o.output).props(width=19.0)
            reroute_16 = g.Reroute(input=g.Reroute(input=reroute_9.o.output).props(width=19.0).o.output).props(width=19.0)
            transform_point = g.SampleIndex.point.vector(reroute_13, g.Position(), index).props(hide=True).o.value.transform(reroute_12)
            store_named_attribute_1 = (((store_named_attribute >> g.StoreNamedAttribute.point.vector(selection=reroute_16, name="CP_planar", value=SPLocalToGlobal(Vector=transform_point).props(width=224.89))).props(width=140.0) >> g.StoreNamedAttribute.point.float(selection=reroute_16, name="Weight", value=g.SampleIndex.point.float(reroute_13, reroute_7, index).props(hide=True))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(selection=reroute_16, name="Wire", value=g.SampleIndex.point.integer(reroute_13, reroute_8, index).props(hide=True))).props(width=168.53)
        with g.Frame("Wire aligned attributes"):
            store_named_attribute_2 = ((store_named_attribute_1 >> g.StoreNamedAttribute.point.integer(name="seg_count_per_wire", value=reroute_14)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="closed", value=reroute_15)).props(width=168.53)
        with g.Frame("Flipped"):
            store_named_attribute_3 = (store_named_attribute_2 >> g.StoreNamedAttribute.point.boolean(selection=g.Compare.integer.equal(g.Index(), 0), name="IsFlipped", value=reroute)).props(width=140.0)
        sp_store_contour_knot = SPStoreContourKnot(Geometry=store_named_attribute_3, **{"Knot Support": reroute_1}).props(width=163.31)
        with g.Frame("Patch Aligned attribute"):
            compare = g.Compare.integer.equal(g.Index(), 0).props(hide=True)
            separate_matrix = g.SeparateMatrix(reroute_12)
            combine_xyz = g.CombineXYZ(x=separate_matrix.o.column_4_row_1, y=separate_matrix.o.column_4_row_2, z=separate_matrix.o.column_4_row_3).props(hide=True)
            combine_xyz_1 = g.CombineXYZ(x=separate_matrix.o.column_3_row_1, y=separate_matrix.o.column_3_row_2, z=separate_matrix.o.column_3_row_3).props(hide=True)
            reroute_17 = g.Reroute(input=g.Reroute(input=sp_store_contour_knot.o.geometry).props(label="Mesh", width=19.0).o.output).props(width=19.0)
            store_named_attribute_4 = g.StoreNamedAttribute.point.vector(reroute_17, compare, "planar_orient", combine_xyz_1).props(width=163.18)
            store_named_attribute_5 = g.StoreNamedAttribute.point.vector(store_named_attribute_4, compare, "planar_offset", (g.ObjectInfo(g.SelfObject()).o.scale * combine_xyz).props(hide=True)).props(width=168.53)
            (
                g.Reroute(input=orient).props(width=19.0).o.output.switch.geometry(reroute_17, store_named_attribute_5).props(hide=True)
                >> output
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (330.93, -575.32), "Frame.007", (("X", "Separate Matrix", "Column 4 Row 1"), ("Y", "Separate Matrix", "Column 4 Row 2"), ("Z", "Separate Matrix", "Column 4 Row 3"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (328.71, -511.74), "Frame.007", (("X", "Separate Matrix", "Column 3 Row 1"), ("Y", "Separate Matrix", "Column 3 Row 2"), ("Z", "Separate Matrix", "Column 3 Row 3"), )),
            "Compare.002": ("FunctionNodeCompare", (199.88, -88.26), "Frame.005", (("A", "Index.003", "Index"), )),
            "Compare.012": ("FunctionNodeCompare", (432.47, -187.01), "Frame.007", (("A", "Index.017", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.4, -51.58), "Frame.001", (("Geometry", "Separate Bundle", "Knot Support"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (32.02, -112.27), "Frame.001", (("Geometry", "Separate Bundle", "CP"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (183.05, -203.31), "Frame.001", (("Geometry", "Group Input", "Geometry"), )),
            "Frame": ("NodeFrame", (-1416.18, 1191.21), None, ()),
            "Frame.001": ("NodeFrame", (-2899.59, 1145.65), None, ()),
            "Frame.002": ("NodeFrame", (-2822.03, 108.93), None, ()),
            "Frame.003": ("NodeFrame", (-2823.03, -107.69), None, ()),
            "Frame.004": ("NodeFrame", (-2822.28, -236.79), None, ()),
            "Frame.005": ("NodeFrame", (-372.71, 472.8), None, ()),
            "Frame.007": ("NodeFrame", (630.53, 534.79), None, ()),
            "Frame.009": ("NodeFrame", (-1562.29, 409.27), None, ()),
            "Frame.011": ("NodeFrame", (-350.47, 158.33), None, ()),
            "Group": ("GeometryNodeGroup", (357.77, 263.48), None, (("Geometry", "Store Named Attribute.006", "Geometry"), ("Knot Support", "Reroute.004", "Output"), )),
            "Group Input": ("NodeGroupInput", (-3465.16, 299.99), None, ()),
            "Group Output": ("NodeGroupOutput", (2018.7, 248.41), None, (("Output", "Switch.007", "Output"), )),
            "Group.010": ("GeometryNodeGroup", (615.55, -129.41), "Frame.009", (("Vector", "Transform Point", "Vector"), )),
            "Index": ("GeometryNodeInputIndex", (30.58, -396.73), "Frame.009", ()),
            "Index.003": ("GeometryNodeInputIndex", (29.97, -76.57), "Frame.005", ()),
            "Index.017": ("GeometryNodeInputIndex", (431.74, -126.44), "Frame.007", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (381.37, -136.91), "Frame.001", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (547.39, -131.39), "Frame.001", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (190.03, -29.98), "Frame.001", (("Value", "Domain Size", "Point Count"), ("Value#1", "Domain Size.001", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1132.59, -165.57), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Geometry", "Points to Vertices", "Mesh"), )),
            "Object Info": ("GeometryNodeObjectInfo", (187.18, -106.97), "Frame.007", (("Object", "Self Object", "Self Object"), )),
            "Points": ("GeometryNodePoints", (721.74, -108.28), "Frame.001", (("Count", "Integer Math.001", "Value"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (913.7, -119.06), "Frame.001", (("Points", "Points", "Points"), )),
            "Position.003": ("GeometryNodeInputPosition", (30.13, -332.66), "Frame.009", ()),
            "Reroute": ("NodeReroute", (-423.13, -89.96), None, (("Input", "Group Input", "Flip Normal"), )),
            "Reroute.001": ("NodeReroute", (111.4, -466.44), "Frame.009", (("Input", "Separate Bundle", "CP"), )),
            "Reroute.002": ("NodeReroute", (819.55, -351.42), "Frame.009", (("Input", "Reroute.019", "Output"), )),
            "Reroute.003": ("NodeReroute", (145.34, -57.3), "Frame.007", (("Input", "Group Input", "Orient"), )),
            "Reroute.004": ("NodeReroute", (35.21, -41.06), "Frame.002", (("Input", "Separate Bundle", "Knot Support"), )),
            "Reroute.005": ("NodeReroute", (35.21, -81.74), "Frame.002", (("Input", "Separate Bundle", "Segment Point Count"), )),
            "Reroute.006": ("NodeReroute", (35.21, -136.7), "Frame.002", (("Input", "Separate Bundle", "Clamped"), )),
            "Reroute.007": ("NodeReroute", (35.21, -61.83), "Frame.002", (("Input", "Separate Bundle", "Segment Type"), )),
            "Reroute.008": ("NodeReroute", (35.21, -161.0), "Frame.002", (("Input", "Separate Bundle", "Cyclic"), )),
            "Reroute.009": ("NodeReroute", (148.78, -73.09), "Frame.007", (("Input", "Group", "Geometry"), )),
            "Reroute.010": ("NodeReroute", (35.21, -106.7), "Frame.002", (("Input", "Separate Bundle", "Segment Degree"), )),
            "Reroute.011": ("NodeReroute", (1015.65, -693.16), "Frame.009", (("Input", "Reroute.015", "Output"), )),
            "Reroute.012": ("NodeReroute", (36.87, -65.12), "Frame.003", (("Input", "Separate Bundle", "CP Weight"), )),
            "Reroute.013": ("NodeReroute", (36.87, -84.08), "Frame.003", (("Input", "Separate Bundle", "CP Wire"), )),
            "Reroute.014": ("NodeReroute", (35.21, -41.06), "Frame.003", (("Input", "Separate Bundle", "CP Exists"), )),
            "Reroute.015": ("NodeReroute", (36.2, -41.06), "Frame.004", (("Input", "Separate Bundle", "Segment Count per Wire"), )),
            "Reroute.016": ("NodeReroute", (35.21, -61.91), "Frame.004", (("Input", "Separate Bundle", "Closed Wire"), )),
            "Reroute.017": ("NodeReroute", (1039.68, -714.81), "Frame.009", (("Input", "Reroute.016", "Output"), )),
            "Reroute.018": ("NodeReroute", (572.18, -67.76), "Frame.007", (("Input", "Reroute.009", "Output"), )),
            "Reroute.019": ("NodeReroute", (415.65, -469.1), "Frame.009", (("Input", "Reroute.014", "Output"), )),
            "Reroute.023": ("NodeReroute", (269.33, -243.67), "Frame.009", (("Input", "Group Input", "Transform"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (228.39, -493.2), "Frame.009", (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Reroute.012", "Output"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (227.61, -541.07), "Frame.009", (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Reroute.013", "Output"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (227.29, -442.75), "Frame.009", (("Geometry", "Reroute.001", "Output"), ("Index", "Index", "Index"), ("Value", "Position.003", "Position"), )),
            "Self Object": ("GeometryNodeSelfObject", (30.07, -226.52), "Frame.007", ()),
            "Separate Bundle": ("NodeSeparateBundle", (-3263.84, 45.79), None, (("Bundle", "Group Input", "Contour Attributes"), )),
            "Separate Matrix": ("FunctionNodeSeparateMatrix", (151.94, -409.0), "Frame.007", (("Matrix", "Reroute.023", "Output"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (30.04, -36.27), "Frame", (("Geometry", "Join Geometry", "Geometry"), ("Value", "Reroute.005", "Output"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (915.63, -35.91), "Frame.009", (("Geometry", "Store Named Attribute.015", "Geometry"), ("Selection", "Reroute.002", "Output"), ("Value", "Group.010", "Vector"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (370.17, -35.8), "Frame.005", (("Geometry", "Store Named Attribute.020", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Reroute", "Output"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (640.34, -131.71), "Frame.007", (("Geometry", "Reroute.018", "Output"), ("Selection", "Compare.012", "Result"), ("Value", "Combine XYZ.001", "Vector"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (842.49, -133.1), "Frame.007", (("Geometry", "Store Named Attribute.009", "Geometry"), ("Selection", "Compare.012", "Result"), ("Value", "Vector Math", "Vector"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (901.96, -422.8), "Frame.009", (("Geometry", "Store Named Attribute.019", "Geometry"), ("Selection", "Reroute.002", "Output"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.012": ("GeometryNodeStoreNamedAttribute", (186.24, -132.59), "Frame", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Reroute.010", "Output"), )),
            "Store Named Attribute.013": ("GeometryNodeStoreNamedAttribute", (370.12, -242.25), "Frame", (("Geometry", "Store Named Attribute.012", "Geometry"), ("Value", "Reroute.007", "Output"), )),
            "Store Named Attribute.014": ("GeometryNodeStoreNamedAttribute", (548.62, -349.17), "Frame", (("Geometry", "Store Named Attribute.013", "Geometry"), ("Value", "Reroute.006", "Output"), )),
            "Store Named Attribute.015": ("GeometryNodeStoreNamedAttribute", (739.25, -450.82), "Frame", (("Geometry", "Store Named Attribute.014", "Geometry"), ("Value", "Reroute.008", "Output"), )),
            "Store Named Attribute.016": ("GeometryNodeStoreNamedAttribute", (30.04, -36.28), "Frame.011", (("Geometry", "Store Named Attribute.011", "Geometry"), ("Value", "Reroute.011", "Output"), )),
            "Store Named Attribute.019": ("GeometryNodeStoreNamedAttribute", (913.38, -225.55), "Frame.009", (("Geometry", "Store Named Attribute.005", "Geometry"), ("Selection", "Reroute.002", "Output"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.020": ("GeometryNodeStoreNamedAttribute", (225.25, -65.56), "Frame.011", (("Geometry", "Store Named Attribute.016", "Geometry"), ("Value", "Reroute.017", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (1041.37, -44.92), "Frame.007", (("False", "Reroute.018", "Output"), ("Switch", "Reroute.003", "Output"), ("True", "Store Named Attribute.010", "Geometry"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (450.25, -188.15), "Frame.009", (("Transform", "Reroute.023", "Output"), ("Vector", "Sample Index.008", "Value"), )),
            "Vector Math": ("ShaderNodeVectorMath", (643.38, -311.88), "Frame.007", (("Vector", "Object Info", "Scale"), ("Vector#1", "Combine XYZ", "Vector"), )),
        }