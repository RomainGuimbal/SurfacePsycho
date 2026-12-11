from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropNURBSPatch import SPCropNURBSPatch
from nodebpy_lib.utils.uv_utils.SPGridCoordinates import SPGridCoordinates


class SPNURBSPatchIsoparametric(CustomGeometryGroup):
    _name = "SP - NURBS Patch Isoparametric"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 210, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        direction_u_v = tree.inputs.boolean("Direction U/V", False)
        parameter = tree.inputs.float("Parameter", 0.5, min_value=-10_000.0, max_value=10_000.0)
        selection = tree.outputs.geometry("Selection", description="The parts of the geometry in the selection")

        math_1 = 1.0 - parameter
        compare = g.Compare.float.equal(math_1, 0.0, 0.0).props(hide=True)
        reroute = g.Reroute(input=direction_u_v).props(width=19.0)
        _reroute_1 = g.Reroute().props(label="So dirty :c", width=19.0)
        reroute_2 = g.Reroute(input=direction_u_v).props(width=19.0)
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        separate_bundle.items.boolean("Clamped U")
        separate_bundle.items.boolean("Clamped V")
        separate_bundle.items.boolean("Cyclic U")
        separate_bundle.items.boolean("Cyclic V")
        reroute_3 = g.Reroute(input=grid.output).props(width=19.0)
        with g.Frame():
            reroute_4 = g.Reroute(input=reroute_2.o.output).props(width=19.0)
            sp_crop_nurbs_patch = SPCropNURBSPatch(Geometry=reroute_3, **{"Degree U": degree_u.output, "Degree V": degree_v.output, "U Start": reroute_4.o.output.switch.float(math_1, 1.0), "V Start": reroute_4.o.output.switch.float(1.0, math_1)}).props(width=300.81)
        switch = reroute_2.o.output.switch.integer(u_count.output - 1, v_count.output - 1)
        with g.Frame():
            sp_grid_coordinates = SPGridCoordinates(**{"U Count": compare.o.result.switch.integer(sp_crop_nurbs_patch.o.u_count, u_count.output)}).props(width=160.0)
            switch_1 = reroute.o.output.switch.integer(sp_grid_coordinates.o.index_u, sp_grid_coordinates.o.index_v)
            compare_1 = g.Compare.integer.equal(switch_1, 0)
            compare_2 = g.Compare.integer.equal(switch_1, switch)
            _switch_2 = compare.o.result.switch.integer(sp_crop_nurbs_patch.o.v_count, v_count.output)
        (
            (compare.o.result.switch.geometry((sp_crop_nurbs_patch >> g.SeparateGeometry.point(selection=compare_1)).o.selection, g.SeparateGeometry.point(reroute_3, compare_2).o.selection) >> g.StoreNamedAttribute.point.integer(name="Degree", value=reroute.o.output.switch.integer(degree_u.output, degree_v.output))).props(width=140.0)
            >> selection
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (642.11, -30.18), "Frame.002", (("A", "Switch.002", "Output"), )),
            "Compare.001": ("FunctionNodeCompare", (638.99, -197.79), "Frame.002", (("A", "Switch.002", "Output"), ("B", "Switch.004", "Output"), )),
            "Compare.002": ("FunctionNodeCompare", (-533.81, 1127.19), None, (("A", "Math", "Value"), )),
            "Frame.001": ("NodeFrame", (-792.72, 985.24), None, ()),
            "Frame.002": ("NodeFrame", (68.29, 246.71), None, ()),
            "Group Input": ("NodeGroupInput", (-1256.36, -133.02), None, ()),
            "Group Output": ("NodeGroupOutput", (1912.13, -11.59), None, (("Selection", "Store Named Attribute", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (228.68, -64.79), "Frame.002", (("U Count", "Switch.005", "Output"), )),
            "Integer Math": ("FunctionNodeIntegerMath", (54.95, -350.21), None, (("Value", "Separate Bundle", "U Count"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (52.42, -484.05), None, (("Value", "Separate Bundle", "V Count"), )),
            "Math": ("ShaderNodeMath", (-1082.83, 847.65), None, (("Value#1", "Group Input", "Parameter"), )),
            "Reroute": ("NodeReroute", (407.3, -185.02), None, (("Input", "Group Input", "Direction U/V"), )),
            "Reroute.001": ("NodeReroute", (1294.44, 80.99), None, ()),
            "Reroute.002": ("NodeReroute", (-990.59, 142.03), None, (("Input", "Group Input", "Direction U/V"), )),
            "Reroute.003": ("NodeReroute", (35.21, -133.85), "Frame.001", (("Input", "Reroute.002", "Output"), )),
            "Reroute.004": ("NodeReroute", (-577.28, 322.37), None, (("Input", "Separate Bundle", "Grid"), )),
            "SP - Reorder Curve Index": ("GeometryNodeGroup", (433.06, -30.05), "Frame.001", (("Degree U", "Separate Bundle", "Degree U"), ("Degree V", "Separate Bundle", "Degree V"), ("Geometry", "Reroute.004", "Output"), ("U Start", "Switch", "Output"), ("V Start", "Switch.001", "Output"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-980.16, -235.11), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1097.03, 609.26), None, (("Geometry", "SP - Reorder Curve Index", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (1105.69, 429.41), None, (("Geometry", "Reroute.004", "Output"), ("Selection", "Compare.001", "Result"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1654.02, 126.13), None, (("Geometry", "Switch.007", "Output"), ("Value", "Switch.003", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (75.2, -40.51), "Frame.001", (("False", "Math", "Value"), ("Switch", "Reroute.003", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (69.1, -199.35), "Frame.001", (("Switch", "Reroute.003", "Output"), ("True", "Math", "Value"), )),
            "Switch.002": ("GeometryNodeSwitch", (449.63, -122.82), "Frame.002", (("False", "Group.005", "Index U"), ("Switch", "Reroute", "Output"), ("True", "Group.005", "Index V"), )),
            "Switch.003": ("GeometryNodeSwitch", (1447.15, -89.21), None, (("False", "Separate Bundle", "Degree U"), ("Switch", "Reroute", "Output"), ("True", "Separate Bundle", "Degree V"), )),
            "Switch.004": ("GeometryNodeSwitch", (316.98, -304.1), None, (("False", "Integer Math", "Value"), ("Switch", "Reroute.002", "Output"), ("True", "Integer Math.001", "Value"), )),
            "Switch.005": ("GeometryNodeSwitch", (32.5, -49.86), "Frame.002", (("False", "SP - Reorder Curve Index", "U Count"), ("Switch", "Compare.002", "Result"), ("True", "Separate Bundle", "U Count"), )),
            "Switch.006": ("GeometryNodeSwitch", (30.13, -207.42), "Frame.002", (("False", "SP - Reorder Curve Index", "V Count"), ("Switch", "Compare.002", "Result"), ("True", "Separate Bundle", "V Count"), )),
            "Switch.007": ("GeometryNodeSwitch", (1376.7, 777.49), None, (("False", "Separate Geometry", "Selection"), ("Switch", "Compare.002", "Result"), ("True", "Separate Geometry.001", "Selection"), )),
        }