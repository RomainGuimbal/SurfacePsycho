from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInitNURBSPatch import SPInitNURBSPatch
from nodebpy_lib.SPNURBSCurveDegreeElevation import SPNURBSCurveDegreeElevation
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo
from nodebpy_lib.shapes.SPGridMesh import SPGridMesh
from nodebpy_lib.utils.index_utils.SPSwitchUAndV import SPSwitchUAndV
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class PROTODegreeElevation(CustomGeometryGroup):
    _name = "PROTO Degree Elevation"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.proto_degree_elevation", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True, structure_type="SINGLE", force_non_field=True)
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", False, structure_type="SINGLE", force_non_field=True)
        clamped_v = tree.inputs.boolean("Clamped V", False, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        elevation = tree.inputs.integer("Elevation", 0, min_value=0, max_value=100)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_init_nurbs_patch = SPInitNURBSPatch(**{"Control Geometry": geometry, "Degree U": degree_u, "Degree V": degree_v, "Clamped U": clamped_u, "Clamped V": clamped_v, "Cyclic U": cyclic_u, "Cyclic V": cyclic_v}).props(width=208.8)
        menu_switch = g.MenuSwitch.boolean(direction, {"U": False, "V": True})
        reroute = g.Reroute(input=menu_switch.o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(sp_init_nurbs_patch.o.geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u_1 = separate_bundle.items.integer("Degree U")
        degree_v_1 = separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        clamped_u_1 = separate_bundle.items.boolean("Clamped U")
        clamped_v_1 = separate_bundle.items.boolean("Clamped V")
        cyclic_u_1 = separate_bundle.items.boolean("Cyclic U")
        cyclic_v_1 = separate_bundle.items.boolean("Cyclic V")
        sp_grid_coordinates = SPGridCoordinates(**{"U Count": u_count.output}).props(width=137.11)
        switch = menu_switch.o.output.switch.integer(sp_grid_coordinates.o.index_v, sp_grid_coordinates.o.index_u)
        for_each = g.ForEachGeometryElementZone.instance(geometry=(grid.output >> g.SplitToInstances.point(group_id=switch)).o.instances)
        geometry_2 = for_each.generated_items.geometry(name="Geometry")
        realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True).props(hide=True)
        store_named_attribute = g.StoreNamedAttribute.point.integer(realize_instances, name="Degree", value=menu_switch.o.output.switch.integer(degree_u_1.output, degree_v_1.output)).props(width=140.0)
        sp_segment_info = SPSegmentInfo(**{"Segment CP": store_named_attribute}, Clamped=menu_switch.o.output.switch.boolean(clamped_u_1.output, clamped_v_1.output), **{"On Closed Wire": menu_switch.o.output.switch.boolean(cyclic_u_1.output, cyclic_v_1.output)}).props(width=241.21)
        sp_nurbs_curve_degree_elevation = SPNURBSCurveDegreeElevation(**{"Segment CP": realize_instances, "Segment Info": sp_segment_info}, Elevation=elevation).props(width=241.21)
        sp_nurbs_curve_degree_elevation >> geometry_2.input
        with g.Frame():
            reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
            reroute_2 = g.Reroute(input=v_count.output).props(width=19.0)
            reroute_3 = g.Reroute(input=u_count.output).props(width=19.0)
            domain_size = g.DomainSize(geometry_2.output)
            switch_1 = reroute_1.o.output.switch.integer(g.IntegerMath.divide(domain_size.o.point_count, reroute_2), reroute_3)
            switch_2 = reroute_1.o.output.switch.integer(reroute_2, g.IntegerMath.divide(domain_size.o.point_count, reroute_3))
            sp_grid_mesh = SPGridMesh(**{"U Count": switch_1, "V Count": switch_2}).props(width=241.21)
        reroute_4 = g.Reroute(input=switch_1).props(width=19.0)
        _sp_grid_coordinates_1 = SPGridCoordinates(**{"U Count": reroute_4})
        sp_switch_u_and_v = SPSwitchUAndV(Enable=reroute, **{"U Count": reroute_4, "V Count": g.Reroute(input=switch_2).props(width=19.0)}).props(width=241.21)
        _sp_grid_coordinates_2 = SPGridCoordinates(**{"U Count": sp_switch_u_and_v.o.u_count})
        set_position = (
            sp_grid_mesh
            >> g.SetPosition(position=g.SampleIndex.point.vector(geometry_2.output, g.Position(), sp_switch_u_and_v.o.index))
        )
        with g.Frame():
            index = g.Index()
            reroute_5 = g.Reroute(input=menu_switch.o.output).props(width=19.0)
            reroute_6 = g.Reroute(input=geometry_2.output).props(width=19.0)
            sample_index = g.SampleIndex.point.integer(reroute_6, g.NamedAttribute.integer("Multiplicity").o.attribute, index)
            (
                ((set_position >> g.StoreNamedAttribute.point.float(name=reroute_5.o.output.switch.string("Knot U", "Knot V"), value=g.SampleIndex.point.float(reroute_6, g.NamedAttribute.float("Knot").o.attribute, index))).props(width=140.0, mute=True) >> g.StoreNamedAttribute.point.integer(name=reroute_5.o.output.switch.string("Multiplicity U", "Multiplicity V"), value=sample_index)).props(width=140.0, mute=True)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.15, -56.02), "Frame", (("Geometry", "For Each Geometry Element Output", "Geometry#1"), )),
            "For Each Geometry Element Input": ("GeometryNodeForeachGeometryElementInput", (-60.37, -265.81), None, (("Geometry", "Split to Instances", "Instances"), )),
            "For Each Geometry Element Output": ("GeometryNodeForeachGeometryElementOutput", (1162.87, -306.41), None, (("Geometry", "Group.001", "Geometry"), )),
            "Frame": ("NodeFrame", (1480.76, 181.59), None, ()),
            "Frame.001": ("NodeFrame", (1776.17, -841.24), None, ()),
            "Group Input": ("NodeGroupInput", (-1573.27, -77.69), None, ()),
            "Group Output": ("NodeGroupOutput", (3813.12, -383.31), None, (("Geometry", "Store Named Attribute.012", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (871.61, -325.26), None, (("Elevation", "Group Input", "Elevation"), ("Segment CP", "Realize Instances", "Geometry"), ("Segment Info", "Group.003", "Segment Info"), )),
            "Group.002": ("GeometryNodeGroup", (-810.11, -237.23), None, (("U Count", "Separate Bundle", "U Count"), )),
            "Group.003": ("GeometryNodeGroup", (540.91, -418.47), None, (("Clamped", "Switch.002", "Output"), ("On Closed Wire", "Switch.005", "Output"), ("Segment CP", "Store Named Attribute", "Geometry"), )),
            "Group.004": ("GeometryNodeGroup", (923.1, -177.7), "Frame", (("U Count", "Switch.003", "Output"), ("V Count", "Switch.004", "Output"), )),
            "Group.006": ("GeometryNodeGroup", (2383.24, -569.17), None, (("Enable", "Reroute.001", "Output"), ("U Count", "Reroute.006", "Output"), ("V Count", "Reroute.007", "Output"), )),
            "Group.009": ("GeometryNodeGroup", (-1268.12, -476.11), None, (("Clamped U", "Group Input", "Clamped U"), ("Clamped V", "Group Input", "Clamped V"), ("Control Geometry", "Group Input", "Geometry"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), )),
            "Index.001": ("GeometryNodeInputIndex", (682.34, -462.91), "Frame.001", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (344.76, -59.65), "Frame", (("Value", "Domain Size", "Point Count"), ("Value#1", "Reroute.002", "Output"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (331.71, -207.01), "Frame", (("Value", "Domain Size", "Point Count"), ("Value#1", "Reroute.003", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (-844.08, 193.91), None, (("Menu", "Group Input", "Direction"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (678.36, -173.32), "Frame.001", ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (679.42, -307.76), "Frame.001", ()),
            "Position": ("GeometryNodeInputPosition", (2422.25, -467.63), None, ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (139.42, -377.79), None, (("Geometry", "For Each Geometry Element Input", "Element"), )),
            "Reroute": ("NodeReroute", (508.01, -38.54), "Frame", (("Input", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (1102.04, 145.89), None, (("Input", "Menu Switch", "Output"), )),
            "Reroute.002": ("NodeReroute", (215.73, -304.77), "Frame", (("Input", "Separate Bundle", "V Count"), )),
            "Reroute.003": ("NodeReroute", (206.78, -284.54), "Frame", (("Input", "Separate Bundle", "U Count"), )),
            "Reroute.004": ("NodeReroute", (35.21, -307.67), "Frame.001", (("Input", "Menu Switch", "Output"), )),
            "Reroute.005": ("NodeReroute", (859.34, -100.1), "Frame.001", (("Input", "For Each Geometry Element Output", "Geometry#1"), )),
            "Reroute.006": ("NodeReroute", (2298.43, -377.82), None, (("Input", "Switch.003", "Output"), )),
            "Reroute.007": ("NodeReroute", (2281.39, -404.2), None, (("Input", "Switch.004", "Output"), )),
            "SP - Grid Coordinates": ("GeometryNodeGroup", (2780.26, -542.4), None, (("U Count", "Group.006", "U Count"), )),
            "SP - Grid Coordinates.001": ("GeometryNodeGroup", (2826.18, 47.47), None, (("U Count", "Reroute.006", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2710.78, -312.4), None, (("Geometry", "For Each Geometry Element Output", "Geometry#1"), ("Index", "Group.006", "Index"), ("Value", "Position", "Position"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (936.51, -30.3), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (943.43, -230.96), "Frame.001", (("Geometry", "Reroute.005", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-1021.99, -508.0), None, (("Bundle", "Group.009", "Geom Info"), )),
            "Set Position": ("GeometryNodeSetPosition", (2898.6, -230.77), None, (("Geometry", "Group.004", "Mesh"), ("Position", "Sample Index", "Value"), )),
            "Split to Instances": ("GeometryNodeSplitToInstances", (-293.98, -300.79), None, (("Geometry", "Separate Bundle", "Grid"), ("Group ID", "Switch", "Output"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (348.68, -477.13), None, (("Geometry", "Realize Instances", "Geometry"), ("Value", "Switch.001", "Output"), )),
            "Store Named Attribute.011": ("GeometryNodeStoreNamedAttribute", (1351.5, -37.35), "Frame.001", (("Geometry", "Set Position", "Geometry"), ("Name", "Switch.006", "Output"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.012": ("GeometryNodeStoreNamedAttribute", (1350.07, -209.03), "Frame.001", (("Geometry", "Store Named Attribute.011", "Geometry"), ("Name", "Switch.007", "Output"), ("Value", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (-567.55, -222.73), None, (("False", "Group.002", "Index V"), ("Switch", "Menu Switch", "Output"), ("True", "Group.002", "Index U"), )),
            "Switch.001": ("GeometryNodeSwitch", (-569.95, -382.91), None, (("False", "Separate Bundle", "Degree U"), ("Switch", "Menu Switch", "Output"), ("True", "Separate Bundle", "Degree V"), )),
            "Switch.002": ("GeometryNodeSwitch", (-567.14, -539.53), None, (("False", "Separate Bundle", "Clamped U"), ("Switch", "Menu Switch", "Output"), ("True", "Separate Bundle", "Clamped V"), )),
            "Switch.003": ("GeometryNodeSwitch", (562.54, -30.3), "Frame", (("False", "Integer Math.002", "Value"), ("Switch", "Reroute", "Output"), ("True", "Reroute.003", "Output"), )),
            "Switch.004": ("GeometryNodeSwitch", (550.14, -209.98), "Frame", (("False", "Reroute.002", "Output"), ("Switch", "Reroute", "Output"), ("True", "Integer Math.003", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (-573.7, -697.08), None, (("False", "Separate Bundle", "Cyclic U"), ("Switch", "Menu Switch", "Output"), ("True", "Separate Bundle", "Cyclic V"), )),
            "Switch.006": ("GeometryNodeSwitch", (185.69, -127.53), "Frame.001", (("Switch", "Reroute.004", "Output"), )),
            "Switch.007": ("GeometryNodeSwitch", (190.31, -281.38), "Frame.001", (("Switch", "Reroute.004", "Output"), )),
        }