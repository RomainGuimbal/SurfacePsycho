from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPSetKnotNURBSPatch(CustomGeometryGroup):
    _name = "SP - Set Knot NURBS Patch"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_set_knot_nurbs_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        knot_u = tree.inputs.float("Knot U", 0.0)
        knot_v = tree.inputs.float("Knot V", 0.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Skip cond"):
            attribute_statistic = g.AttributeStatistic.point.float(geometry, attribute=knot_u).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Max", "Standard Deviation", "Variance"])
            attribute_statistic_1 = g.AttributeStatistic.point.float(geometry, attribute=knot_v).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Max", "Standard Deviation", "Variance"])
            compare = g.Compare.float.equal(attribute_statistic.o.range, 0.0, 0.0)
            compare_1 = g.Compare.float.equal(attribute_statistic_1.o.range, 0.0, 0.0)
            boolean_math = compare.o.result & compare_1
        reroute = g.Reroute(input=knot_v).props(width=19.0)
        reroute_1 = g.Reroute(input=knot_u).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").props(width=173.0).o.attribute)
        with g.Frame():
            sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.67)
            combine_bundle = g.CombineBundle()
            combine_bundle.items.geometry(name="Grid", structure_type="SINGLE")
            combine_bundle.items.integer(degree_u, "Degree U", structure_type="SINGLE")
            combine_bundle.items.integer(degree_v, "Degree V", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.u_count, "U Count", structure_type="SINGLE")
            combine_bundle.items.integer(sp_retrieve_grid_size.o.v_count, "V Count", structure_type="SINGLE")
            combine_bundle.items.boolean(True, "Clamped U", structure_type="SINGLE")
            combine_bundle.items.boolean(True, "Clamped V", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic U", structure_type="SINGLE")
            combine_bundle.items.boolean(name="Cyclic V", structure_type="SINGLE")
            separate_bundle = g.SeparateBundle(SPLimitDegree(**{"Geom Info": combine_bundle.o.bundle}))
            separate_bundle.items.geometry("Grid")
            degree_u_1 = separate_bundle.items.integer("Degree U")
            degree_v_1 = separate_bundle.items.integer("Degree V")
            separate_bundle.items.integer("U Count")
            separate_bundle.items.integer("V Count")
            separate_bundle.items.boolean("Clamped U")
            separate_bundle.items.boolean("Clamped V")
            separate_bundle.items.boolean("Cyclic U")
            separate_bundle.items.boolean("Cyclic V")
            integer_math = sp_retrieve_grid_size.o.v_count - degree_v_1.output
            integer_math_1 = sp_retrieve_grid_size.o.u_count - degree_u_1.output
        with g.Frame():
            with g.Frame("Ends"):
                index = g.Index()
                compare_2 = g.Compare.integer.equal(index, 0)
                boolean_math_1 = (compare_2.o.result | g.Compare.integer.equal(index, integer_math)).props(hide=True)
                boolean_math_2 = (compare_2.o.result | g.Compare.integer.equal(index, integer_math_1)).props(hide=True)
            switch = boolean_math_2.switch.integer(1, (degree_u_1.output + 1).props(hide=True))
            switch_1 = boolean_math_1.switch.integer(1, (degree_v_1.output + 1).props(hide=True))
        with g.Frame():
            index_1 = g.Index()
            compare_3 = index_1 < integer_math_1 + 1
            compare_4 = index_1 < integer_math + 1
        with g.Frame():
            reroute_2 = g.Reroute(input=separate_geometry.o.inverted).props(width=19.0)
            reroute_3 = g.Reroute(input=compare_3).props(width=19.0)
            store_named_attribute = g.StoreNamedAttribute.point.float(reroute_2, reroute_3, "Knot U", reroute_1).props(width=140.0)
            store_named_attribute_1 = g.StoreNamedAttribute.point.integer(store_named_attribute, reroute_3, "Multiplicity U", switch).props(width=201.32)
            switch_2 = compare.o.result.switch.geometry(store_named_attribute_1, reroute_2)
        with g.Frame():
            reroute_4 = g.Reroute(input=compare_4).props(width=19.0)
            reroute_5 = g.Reroute(input=switch_2).props(width=19.0)
            store_named_attribute_2 = g.StoreNamedAttribute.point.float(reroute_5, reroute_4, "Knot V", reroute).props(width=140.0)
            store_named_attribute_3 = g.StoreNamedAttribute.point.integer(store_named_attribute_2, reroute_4, "Multiplicity V", switch_1).props(width=188.73)
            switch_3 = compare_1.o.result.switch.geometry(store_named_attribute_3, reroute_5)
        (
            boolean_math.switch.geometry(g.JoinGeometry((switch_3, separate_geometry.o.selection)), geometry)
            >> geometry_1
        )
        viewer = g.Viewer()
        viewer.items.geometry(reroute_2, "Inverted")
        viewer.items.boolean(compare_4, "Result")

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (30.22, -57.24), "Frame", (("Attribute", "Group Input", "Knot U"), ("Geometry", "Group Input", "Geometry"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (31.72, -220.76), "Frame", (("Attribute", "Group Input", "Knot V"), ("Geometry", "Group Input", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (491.63, -138.35), "Frame.005", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.004", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (479.48, -311.05), "Frame.005", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.005", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (438.17, -128.55), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Compare.006", "Result"), )),
            "Combine Bundle": ("NodeCombineBundle", (322.05, -181.22), "Frame.004", (("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("U Count", "Group.002", "U Count"), ("V Count", "Group.002", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (205.5, -35.84), "Frame", (("A", "Attribute Statistic", "Range"), )),
            "Compare.001": ("FunctionNodeCompare", (216.79, -46.17), "Frame.006", (("A", "Index.001", "Index"), ("B", "Integer Math.004", "Value"), )),
            "Compare.002": ("FunctionNodeCompare", (211.5, -203.7), "Frame.006", (("A", "Index.001", "Index"), ("B", "Integer Math.005", "Value"), )),
            "Compare.003": ("FunctionNodeCompare", (291.9, -36.14), "Frame.005", (("A", "Index", "Index"), )),
            "Compare.004": ("FunctionNodeCompare", (291.9, -192.12), "Frame.005", (("A", "Index", "Index"), ("B", "Integer Math.003", "Value"), )),
            "Compare.005": ("FunctionNodeCompare", (291.9, -348.1), "Frame.005", (("A", "Index", "Index"), ("B", "Integer Math.002", "Value"), )),
            "Compare.006": ("FunctionNodeCompare", (202.68, -211.86), "Frame", (("A", "Attribute Statistic.001", "Range"), )),
            "Frame": ("NodeFrame", (32.29, 420.39), None, ()),
            "Frame.001": ("NodeFrame", (635.58, -510.35), None, ()),
            "Frame.002": ("NodeFrame", (622.0, -191.65), None, ()),
            "Frame.003": ("NodeFrame", (-372.18, -806.26), None, ()),
            "Frame.004": ("NodeFrame", (-1082.65, -309.18), None, ()),
            "Frame.005": ("NodeFrame", (30.18, -30.18), "Frame.003", ()),
            "Frame.006": ("NodeFrame", (55.06, -387.0), None, ()),
            "Group Input": ("NodeGroupInput", (-1237.85, 2.87), None, ()),
            "Group Output": ("NodeGroupOutput", (1992.13, 65.04), None, (("Geometry", "Switch", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (30.41, -127.79), "Frame.004", (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.007": ("GeometryNodeGroup", (475.35, -188.9), "Frame.004", (("Geom Info", "Combine Bundle", "Bundle"), )),
            "Index": ("GeometryNodeInputIndex", (29.98, -206.02), "Frame.005", ()),
            "Index.001": ("GeometryNodeInputIndex", (30.12, -30.31), "Frame.006", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (336.06, -574.93), "Frame.003", (("Value", "Separate Bundle", "Degree U"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (338.17, -617.97), "Frame.003", (("Value", "Separate Bundle", "Degree V"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (818.19, -169.75), "Frame.004", (("Value", "Group.002", "V Count"), ("Value#1", "Separate Bundle", "Degree V"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (822.16, -30.4), "Frame.004", (("Value", "Group.002", "U Count"), ("Value#1", "Separate Bundle", "Degree U"), )),
            "Integer Math.004": ("FunctionNodeIntegerMath", (34.58, -93.78), "Frame.006", (("Value", "Integer Math.003", "Value"), )),
            "Integer Math.005": ("FunctionNodeIntegerMath", (39.87, -235.1), "Frame.006", (("Value", "Integer Math.002", "Value"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1555.67, -68.54), None, (("Geometry", "Separate Geometry", "Selection"), ("Geometry", "Switch.004", "Output"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1240.9, -202.15), None, ()),
            "Reroute.002": ("NodeReroute", (429.91, -350.85), None, (("Input", "Group Input", "Knot V"), )),
            "Reroute.003": ("NodeReroute", (429.23, -328.74), None, (("Input", "Group Input", "Knot U"), )),
            "Reroute.004": ("NodeReroute", (35.21, -247.57), "Frame.001", (("Input", "Compare.002", "Result"), )),
            "Reroute.005": ("NodeReroute", (35.21, -63.63), "Frame.002", (("Input", "Separate Geometry", "Inverted"), )),
            "Reroute.006": ("NodeReroute", (37.6, -85.79), "Frame.001", (("Input", "Switch.003", "Output"), )),
            "Reroute.007": ("NodeReroute", (46.11, -240.67), "Frame.002", (("Input", "Compare.001", "Result"), )),
            "Separate Bundle": ("NodeSeparateBundle", (643.14, -189.88), "Frame.004", (("Bundle", "Group.007", "Geom Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-899.57, -64.29), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (88.66, -32.67), "Frame.002", (("Geometry", "Reroute.005", "Output"), ("Selection", "Reroute.007", "Output"), ("Value", "Reroute.003", "Output"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (70.4, -54.77), "Frame.001", (("Geometry", "Reroute.006", "Output"), ("Selection", "Reroute.004", "Output"), ("Value", "Reroute.002", "Output"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (287.34, -43.24), "Frame.002", (("Geometry", "Store Named Attribute", "Geometry"), ("Selection", "Reroute.007", "Output"), ("Value", "Switch.001", "Output"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (259.75, -53.58), "Frame.001", (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Reroute.004", "Output"), ("Value", "Switch.002", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1774.15, 97.66), None, (("False", "Join Geometry", "Geometry"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Group Input", "Geometry"), )),
            "Switch.001": ("GeometryNodeSwitch", (732.34, -132.55), "Frame.003", (("Switch", "Boolean Math", "Boolean"), ("True", "Integer Math", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (735.52, -302.82), "Frame.003", (("Switch", "Boolean Math.001", "Boolean"), ("True", "Integer Math.001", "Value"), )),
            "Switch.003": ("GeometryNodeSwitch", (523.25, -30.19), "Frame.002", (("False", "Store Named Attribute.002", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Reroute.005", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (505.62, -29.91), "Frame.001", (("False", "Store Named Attribute.003", "Geometry"), ("Switch", "Compare.006", "Result"), ("True", "Reroute.006", "Output"), )),
            "Viewer": ("GeometryNodeViewer", (831.25, -839.78), None, (("Inverted", "Reroute.005", "Output"), ("Result", "Compare.002", "Result"), )),
        }