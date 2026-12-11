from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPStoreContourKnot import SPStoreContourKnot
from nodebpy_lib.utils.SPLocalToGlobal import SPLocalToGlobal
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPStoreCurveAttributes(CustomGeometryGroup):
    _name = "SP - Store Curve Attributes"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 200, "node_tool_idname": "geometry.sp_store_curve_attributes", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        meshed_wire = tree.inputs.geometry("Meshed Wire", description="Geometry to store a new attribute with the given name on")
        wire = tree.inputs.geometry("Wire")
        segment_count = tree.inputs.integer("Segment Count", 0)
        clamped = tree.inputs.boolean("Clamped", False)
        isclosed = tree.inputs.boolean("IsClosed", False)
        knot_support = tree.inputs.geometry("Knot Support")
        attributes = tree.inputs.bundle("Attributes")
        geometry = tree.outputs.geometry("Geometry")

        with g.Frame():
            integer_math = g.DomainSize(wire).props(hide=True).o.point_count.max(g.DomainSize(knot_support).props(hide=True).o.point_count).props(hide=True)
            integer_math_1 = (integer_math - g.DomainSize(meshed_wire).props(hide=True).o.point_count).props(hide=True)
            join_geometry = g.JoinGeometry((meshed_wire, g.PointsToVertices(g.Points(integer_math_1.max(0)))))
        separate_bundle = g.SeparateBundle(attributes)
        segment_attributes_support = separate_bundle.items.geometry("Segment Attributes Support", structure_type="SINGLE")
        type = separate_bundle.items.integer("Type", structure_type="FIELD")
        point_count = separate_bundle.items.integer("Point Count", structure_type="FIELD")
        degree = separate_bundle.items.integer("Degree", structure_type="FIELD")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="FIELD")
        separate_bundle.items.vector("Visual Midpoints", structure_type="FIELD")
        with g.Frame("Segment Aligned"):
            reroute = g.Reroute(input=segment_attributes_support.output).props(width=19.0)
            with g.Frame():
                store_named_attribute = (join_geometry >> g.StoreNamedAttribute.point.integer(name="Type", value=g.SampleIndex.point.integer(reroute, type.output, g.Index()))).props(width=140.0)
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            with g.Frame("Store CP_Count"):
                store_named_attribute_1 = (store_named_attribute >> g.StoreNamedAttribute.point.integer(name="CP_count", value=g.SampleIndex.point.integer(reroute_1, point_count.output, g.Index()))).props(width=140.0)
            reroute_2 = g.Reroute(input=reroute_1.o.output).props(width=19.0)
            with g.Frame("Store Degree"):
                store_named_attribute_2 = (store_named_attribute_1 >> g.StoreNamedAttribute.point.integer(name="Degree", value=g.SampleIndex.point.integer(reroute_2, degree.output, g.Index()))).props(width=140.0)
            reroute_3 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            with g.Frame():
                index = g.Index()
                store_named_attribute_3 = ((store_named_attribute_2 >> g.StoreNamedAttribute.point.boolean(name="IsClamped", value=g.SampleIndex.point.boolean(reroute_3, clamped, index).props(hide=True))).props(width=140.0) >> g.StoreNamedAttribute.point.boolean(name="IsPeriodic", value=g.SampleIndex.point.boolean(reroute_3, cyclic.output, index).props(hide=True))).props(width=140.0)
        with g.Frame("CP Aligned"):
            index_1 = g.Index()
            reroute_4 = g.Reroute(input=wire).props(width=19.0)
            with g.Frame("Is CP Present"):
                domain_size = g.DomainSize(reroute_4).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
                compare = g.Index() < domain_size.o.point_count
            reroute_5 = g.Reroute(input=reroute_4.o.output).props(width=19.0)
            sp_get_weight = SPGetWeight(Geometry=reroute_5)
            sp_local_to_global = SPLocalToGlobal(Vector=g.SampleIndex.point.vector(reroute_5, g.Position(), index_1).props(hide=True)).props(width=283.33)
            store_named_attribute_4 = (store_named_attribute_3 >> g.StoreNamedAttribute.point.vector(selection=compare, name="CP_curve", value=sp_local_to_global)).props(width=140.0)
            store_named_attribute_5 = g.StoreNamedAttribute.point.float(store_named_attribute_4, compare, "Weight", g.SampleIndex.point.float(reroute_5, sp_get_weight.o.weights, index_1).props(hide=True)).props(width=140.0)
            store_named_attribute_6 = (sp_get_weight.o.exists.switch.geometry(store_named_attribute_4, store_named_attribute_5).props(hide=True) >> g.StoreNamedAttribute.point.integer(selection=compare, name="Wire", value=-1)).props(width=140.0)
        sp_store_contour_knot = SPStoreContourKnot(Geometry=store_named_attribute_6, **{"Knot Support": g.Reroute(input=knot_support).props(width=19.0)}).props(width=163.0)
        with g.Frame("Wire aligned attributes"):
            compare_1 = g.Compare.integer.equal(g.Index(), 0)
            (
                ((sp_store_contour_knot >> g.StoreNamedAttribute.point.integer(selection=compare_1, name="seg_count_per_wire", value=segment_count)).props(width=168.53) >> g.StoreNamedAttribute.point.boolean(selection=compare_1, name="closed", value=isclosed)).props(width=168.53)
                >> geometry
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare.002": ("FunctionNodeCompare", (203.46, -36.29), "Frame.011", (("A", "Index.001", "Index"), ("B", "Domain Size.001", "Point Count"), )),
            "Compare.004": ("FunctionNodeCompare", (212.07, -36.24), "Frame.013", (("A", "Index.003", "Index"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.29, -114.56), "Frame.001", (("Geometry", "Group Input", "Wire"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (29.97, -129.6), "Frame.011", (("Geometry", "Reroute.006", "Output"), )),
            "Domain Size.002": ("GeometryNodeAttributeDomainSize", (30.29, -44.37), "Frame.001", (("Geometry", "Group Input", "Meshed Wire"), )),
            "Domain Size.003": ("GeometryNodeAttributeDomainSize", (30.29, -184.74), "Frame.001", (("Geometry", "Group Input", "Knot Support"), )),
            "Frame": ("NodeFrame", (-2261.89, 573.95), None, ()),
            "Frame.001": ("NodeFrame", (-3438.0, 636.67), None, ()),
            "Frame.003": ("NodeFrame", (30.18, -36.04), "Frame.012", ()),
            "Frame.004": ("NodeFrame", (1999.83, -58.31), "Frame", ()),
            "Frame.005": ("NodeFrame", (675.77, -36.04), "Frame", ()),
            "Frame.006": ("NodeFrame", (1300.48, -63.56), "Frame", ()),
            "Frame.010": ("NodeFrame", (65.36, -52.48), "Frame", ()),
            "Frame.011": ("NodeFrame", (435.39, -681.92), "Frame.012", ()),
            "Frame.012": ("NodeFrame", (-565.62, -309.64), None, ()),
            "Frame.013": ("NodeFrame", (1333.06, 125.51), None, ()),
            "Group Input": ("NodeGroupInput", (-3693.87, 20.17), None, ()),
            "Group Output": ("NodeGroupOutput", (2224.63, -13.19), None, (("Geometry", "Store Named Attribute.020", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (510.59, -100.96), "Frame.003", (("Vector", "Sample Index.012", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (92.51, -338.11), "Frame.003", ()),
            "Index.001": ("GeometryNodeInputIndex", (31.48, -42.0), "Frame.011", ()),
            "Index.003": ("GeometryNodeInputIndex", (30.37, -110.32), "Frame.013", ()),
            "Index.004": ("GeometryNodeInputIndex", (30.41, -226.17), "Frame.005", ()),
            "Index.005": ("GeometryNodeInputIndex", (30.31, -199.21), "Frame.006", ()),
            "Index.006": ("GeometryNodeInputIndex", (30.3, -214.66), "Frame.004", ()),
            "Index.007": ("GeometryNodeInputIndex", (30.38, -187.67), "Frame.010", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (222.91, -80.61), "Frame.001", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size.002", "Point Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (386.65, -97.67), "Frame.001", (("Value", "Integer Math", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (218.59, -128.34), "Frame.001", (("Value", "Domain Size", "Point Count"), ("Value#1", "Domain Size.003", "Point Count"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (971.85, -131.85), "Frame.001", (("Geometry", "Group Input", "Meshed Wire"), ("Geometry", "Points to Vertices", "Mesh"), )),
            "Points": ("GeometryNodePoints", (561.0, -74.56), "Frame.001", (("Count", "Integer Math.001", "Value"), )),
            "Points to Vertices": ("GeometryNodePointsToVertices", (752.96, -85.34), "Frame.001", (("Points", "Points", "Points"), )),
            "Position.003": ("GeometryNodeInputPosition", (79.27, -262.64), "Frame.003", ()),
            "Reroute": ("NodeReroute", (1463.39, -385.28), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (840.05, -385.28), "Frame", (("Input", "Reroute.011", "Output"), )),
            "Reroute.002": ("NodeReroute", (218.05, -217.67), "Frame.003", (("Input", "Reroute.006", "Output"), )),
            "Reroute.003": ("NodeReroute", (972.29, -152.53), None, (("Input", "Group Input", "Knot Support"), )),
            "Reroute.004": ("NodeReroute", (1948.79, -385.28), "Frame", (("Input", "Reroute", "Output"), )),
            "Reroute.006": ("NodeReroute", (35.21, -214.52), "Frame.003", (("Input", "Group Input", "Wire"), )),
            "Reroute.011": ("NodeReroute", (35.21, -385.28), "Frame", (("Input", "Separate Bundle", "Segment Attributes Support"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (399.44, -473.97), "Frame.003", (("Geometry", "Reroute.002", "Output"), )),
            "SP - Store Contour Knot": ("GeometryNodeGroup", (1127.52, -220.37), None, (("Geometry", "Store Named Attribute.010", "Geometry"), ("Knot Support", "Reroute.003", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (219.54, -66.76), "Frame.005", (("Geometry", "Reroute.001", "Output"), ("Index", "Index.004", "Index"), ("Value", "Separate Bundle", "Point Count"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (245.95, -41.93), "Frame.006", (("Geometry", "Reroute", "Output"), ("Index", "Index.005", "Index"), ("Value", "Separate Bundle", "Degree"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (40.61, -172.75), "Frame.004", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.006", "Index"), ("Value", "Group Input", "Clamped"), )),
            "Sample Index.004": ("GeometryNodeSampleIndex", (211.61, -36.3), "Frame.010", (("Geometry", "Reroute.011", "Output"), ("Index", "Index.007", "Index"), ("Value", "Separate Bundle", "Type"), )),
            "Sample Index.005": ("GeometryNodeSampleIndex", (195.17, -223.25), "Frame.004", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.006", "Index"), ("Value", "Separate Bundle", "Cyclic"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (330.49, -185.7), "Frame.003", (("Geometry", "Reroute.002", "Output"), ("Index", "Index", "Index"), ("Value", "Position.003", "Position"), )),
            "Sample Index.015": ("GeometryNodeSampleIndex", (675.52, -385.71), "Frame.003", (("Geometry", "Reroute.002", "Output"), ("Index", "Index", "Index"), ("Value", "SP - Get Weight", "Weights"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-2677.22, -111.12), None, (("Bundle", "Group Input", "Attributes"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (411.76, -36.03), "Frame.005", (("Geometry", "Store Named Attribute.008", "Geometry"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (861.71, -36.09), "Frame.003", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Group.004", "Vector"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (453.68, -36.07), "Frame.006", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Sample Index.002", "Value"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (194.48, -30.17), "Frame.004", (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Sample Index.003", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (368.99, -84.41), "Frame.004", (("Geometry", "Store Named Attribute.003", "Geometry"), ("Value", "Sample Index.005", "Value"), )),
            "Store Named Attribute.008": ("GeometryNodeStoreNamedAttribute", (419.33, -30.44), "Frame.010", (("Geometry", "Join Geometry", "Geometry"), ("Value", "Sample Index.004", "Value"), )),
            "Store Named Attribute.009": ("GeometryNodeStoreNamedAttribute", (858.1, -217.9), "Frame.003", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare.002", "Result"), ("Value", "Sample Index.015", "Value"), )),
            "Store Named Attribute.010": ("GeometryNodeStoreNamedAttribute", (1323.35, -273.78), "Frame.012", (("Geometry", "Switch", "Output"), ("Selection", "Compare.002", "Result"), )),
            "Store Named Attribute.016": ("GeometryNodeStoreNamedAttribute", (412.62, -63.15), "Frame.013", (("Geometry", "SP - Store Contour Knot", "Geometry"), ("Selection", "Compare.004", "Result"), ("Value", "Group Input", "Segment Count"), )),
            "Store Named Attribute.020": ("GeometryNodeStoreNamedAttribute", (607.83, -92.44), "Frame.013", (("Geometry", "Store Named Attribute.016", "Geometry"), ("Selection", "Compare.004", "Result"), ("Value", "Group Input", "IsClosed"), )),
            "Switch": ("GeometryNodeSwitch", (1042.23, -225.49), "Frame.003", (("False", "Store Named Attribute.001", "Geometry"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.009", "Geometry"), )),
        }