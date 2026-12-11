from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreContourKnot import SPStoreContourKnot
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPStoreUVSpaceTrimContour(CustomGeometryGroup):
    _name = "SP - Store UV space trim contour"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_store_uv_space_trim_contour", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        attributes = tree.inputs.bundle("Attributes")
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_bundle = g.SeparateBundle(attributes)
        knot_support = separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="FIELD")
        segment_point_count = separate_bundle.items.integer("Segment Point Count", structure_type="FIELD")
        segment_degree = separate_bundle.items.integer("Segment Degree", structure_type="FIELD")
        clamped = separate_bundle.items.boolean("Clamped", structure_type="FIELD")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        cp = separate_bundle.items.geometry("CP", structure_type="SINGLE")
        cp_exists = separate_bundle.items.boolean("CP Exists", structure_type="FIELD")
        separate_bundle.items.float("CP Weight", structure_type="FIELD")
        cp_wire = separate_bundle.items.integer("CP Wire", structure_type="FIELD")
        segment_count_per_wire = separate_bundle.items.integer("Segment Count per Wire", structure_type="FIELD")
        closed_wire = separate_bundle.items.boolean("Closed Wire", structure_type="FIELD")
        with g.Frame("Segment Aligned"):
            store_named_attribute = (((((geometry >> g.StoreNamedAttribute.point.integer(name="Type", value=segment_type.output)).props(width=168.53) >> g.StoreNamedAttribute.point.integer(name="CP_count_trim_contour_UV", value=segment_point_count.output)).props(width=187.6) >> g.StoreNamedAttribute.point.integer(name="Contour Degree", value=segment_degree.output)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="IsClamped_trim_contour", value=clamped.output)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="IsPeriodic_trim_contour", value=cyclic.output)).props(width=168.53)
        with g.Frame("CP Aligned"):
            reroute = g.Reroute(input=cp_exists.output).props(width=19.0)
            with g.Frame("Position"):
                store_named_attribute_1 = (store_named_attribute >> g.StoreNamedAttribute.point.vector_2d(selection=reroute, name="CP_trim_contour_UV", value=g.SampleIndex.point.vector(cp.output, g.Position(), g.Index()))).props(width=180.11)
            with g.Frame("Weight"):
                reroute_1 = g.Reroute(input=cp.output).props(width=19.0)
                sp_get_weight = SPGetWeight(Geometry=reroute_1)
                store_named_attribute_2 = g.StoreNamedAttribute.point.float(store_named_attribute_1, reroute, "Weight", g.SampleIndex.point.float(reroute_1, sp_get_weight.o.weights, g.Index())).props(width=180.11)
                switch = sp_get_weight.o.exists.switch.geometry(store_named_attribute_1, store_named_attribute_2).props(hide=True)
            store_named_attribute_3 = (switch >> g.StoreNamedAttribute.point.integer(selection=reroute, name="Wire", value=cp_wire.output)).props(width=168.53)
        sp_store_contour_knot = SPStoreContourKnot(Geometry=store_named_attribute_3, **{"Knot Support": knot_support.output}).props(width=163.0)
        with g.Frame("Wire aligned attributes"):
            (
                ((sp_store_contour_knot >> g.StoreNamedAttribute.point.integer(name="seg_count_per_wire", value=segment_count_per_wire.output)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(name="closed", value=closed_wire.output)).props(width=168.53)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame": ("NodeFrame", (-267.94, 444.25), None, ()),
            "Frame.001": ("NodeFrame", (-572.82, 1096.45), None, ()),
            "Frame.002": ("NodeFrame", (30.18, -321.39), "Frame", ()),
            "Frame.003": ("NodeFrame", (80.0, -36.04), "Frame", ()),
            "Frame.013": ("NodeFrame", (362.12, -412.38), None, ()),
            "Group Input": ("NodeGroupInput", (-1463.47, -205.78), None, ()),
            "Group Output": ("NodeGroupOutput", (1230.64, -425.28), None, (("Geometry", "Store Named Attribute.020", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (31.36, -159.78), "Frame.003", ()),
            "Index.004": ("GeometryNodeInputIndex", (62.78, -248.54), "Frame.002", ()),
            "Position": ("GeometryNodeInputPosition", (30.31, -101.02), "Frame.003", ()),
            "Reroute": ("NodeReroute", (159.18, -248.82), "Frame", (("Input", "Separate Bundle", "CP Exists"), )),
            "Reroute.001": ("NodeReroute", (35.21, -134.61), "Frame.002", (("Input", "Separate Bundle", "CP"), )),
            "SP - Get Weight.001": ("GeometryNodeGroup", (63.81, -120.52), "Frame.002", (("Geometry", "Reroute.001", "Output"), )),
            "SP - Store Contour Knot": ("GeometryNodeGroup", (132.11, -324.7), None, (("Geometry", "Store Named Attribute.011", "Geometry"), ("Knot Support", "Separate Bundle", "Knot Support"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (199.82, -38.61), "Frame.003", (("Geometry", "Separate Bundle", "CP"), ("Index", "Index", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (261.24, -89.79), "Frame.002", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.004", "Index"), ("Value", "SP - Get Weight.001", "Weights"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1209.66, -170.7), None, (("Bundle", "Group Input", "Attributes"), )),
            "Store Named Attribute.007": ("GeometryNodeStoreNamedAttribute", (385.99, -36.18), "Frame.003", (("Geometry", "Store Named Attribute.013", "Geometry"), ("Selection", "Reroute", "Output"), ("Value", "Sample Index", "Value"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (30.09, -217.99), "Frame.001", (("Geometry", "Store Named Attribute.014", "Geometry"), ("Value", "Separate Bundle", "Segment Point Count"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (466.01, -35.93), "Frame.002", (("Geometry", "Store Named Attribute.007", "Geometry"), ("Selection", "Reroute", "Output"), ("Value", "Sample Index.005", "Value"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (1027.1, -455.86), "Frame", (("Geometry", "Switch.001", "Output"), ("Selection", "Reroute", "Output"), ("Value", "Separate Bundle", "CP Wire"), )),
            "Store Named Attribute.012": ("GeometryNodeStoreNamedAttribute", (40.15, -402.42), "Frame.001", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Value", "Separate Bundle", "Segment Degree"), )),
            "Store Named Attribute.013": ("GeometryNodeStoreNamedAttribute", (37.76, -768.9), "Frame.001", (("Geometry", "Store Named Attribute.015", "Geometry"), ("Value", "Separate Bundle", "Cyclic"), )),
            "Store Named Attribute.014": ("GeometryNodeStoreNamedAttribute", (43.34, -36.01), "Frame.001", (("Geometry", "Group Input", "Geometry"), ("Value", "Separate Bundle", "Segment Type"), )),
            "Store Named Attribute.015": ("GeometryNodeStoreNamedAttribute", (37.76, -584.47), "Frame.001", (("Geometry", "Store Named Attribute.012", "Geometry"), ("Value", "Separate Bundle", "Clamped"), )),
            "Store Named Attribute.017": ("GeometryNodeStoreNamedAttribute", (30.39, -35.95), "Frame.013", (("Geometry", "SP - Store Contour Knot", "Geometry"), ("Value", "Separate Bundle", "Segment Count per Wire"), )),
            "Store Named Attribute.020": ("GeometryNodeStoreNamedAttribute", (225.6, -65.23), "Frame.013", (("Geometry", "Store Named Attribute.017", "Geometry"), ("Value", "Separate Bundle", "Closed Wire"), )),
            "Switch.001": ("GeometryNodeSwitch", (665.37, -98.48), "Frame.002", (("False", "Store Named Attribute.007", "Geometry"), ("Switch", "SP - Get Weight.001", "Exists"), ("True", "Store Named Attribute.010", "Geometry"), )),
        }