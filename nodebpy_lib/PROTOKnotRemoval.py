from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPKnotInsertionOnExistingKnot import SPKnotInsertionOnExistingKnot
from nodebpy_lib.SPKnotInsertionOnExistingKnotSAVENOITERATIONVERSIONWIP import SPKnotInsertionOnExistingKnotSAVENOITERATIONVERSIONWIP
from nodebpy_lib.SPKnotRemoval import SPKnotRemoval
from nodebpy_lib.SPSegmentInfo import SPSegmentInfo


class PROTOKnotRemoval(CustomGeometryGroup):
    _name = "PROTO knot removal"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.proto_knot_removal", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        view = tree.inputs.menu("View", "In", optional_label=True)
        unique_knot_index = tree.inputs.integer("Unique Knot index", 1, min_value=0)
        iteration_addition_removal = tree.inputs.integer("Iteration (addition-removal)", 1, min_value=0, max_value=10)
        clamped = tree.inputs.boolean("Clamped", True)
        geometry_1 = tree.outputs.geometry("Geometry")

        _sp_knot_insertion_on_existing_knot_save_no_iteration_version_wip = SPKnotInsertionOnExistingKnotSAVENOITERATIONVERSIONWIP().props(width=514.51)
        curve_to_mesh = geometry >> g.MeshToCurve() >> g.CurveToMesh()
        reroute = g.Reroute(input=g.Reroute(input=unique_knot_index).props(width=19.0).o.output).props(width=19.0)
        reroute_1 = g.Reroute(input=g.Reroute(input=iteration_addition_removal).props(width=19.0).o.output).props(width=19.0)
        separate_bundle = g.SeparateBundle(SPSegmentInfo(**{"Segment CP": curve_to_mesh}, Clamped=clamped).props(width=210.0))
        separate_bundle.items.string("Type", structure_type="SINGLE")
        separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
        separate_bundle.items.integer("Point Count", structure_type="SINGLE")
        degree = separate_bundle.items.integer("Degree", structure_type="SINGLE")
        separate_bundle.items.integer("Resolution", structure_type="SINGLE")
        separate_bundle.items.geometry("Knot Support", structure_type="SINGLE")
        separate_bundle.items.float("Knot", structure_type="FIELD")
        unique_knot = separate_bundle.items.float("Unique Knot", structure_type="FIELD")
        multiplicity = separate_bundle.items.integer("Multiplicity", structure_type="FIELD")
        compact_knot_length = separate_bundle.items.integer("Compact Knot Length", structure_type="SINGLE")
        separate_bundle.items.matrix("Scaled Basis", structure_type="SINGLE")
        separate_bundle.items.float("Min Parameter", structure_type="SINGLE")
        separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        cyclic = separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        sp_knot_insertion_on_existing_knot = SPKnotInsertionOnExistingKnot(**{"Control Geom": curve_to_mesh}, Degree=degree.output, **{"Unique Knot": unique_knot.output}, Multiplicity=multiplicity.output, **{"Compact Knot Length": compact_knot_length.output}, Clamped=clamped, Cyclic=cyclic.output, **{"Added Unique Knot Index": reroute}, Iteration=reroute_1).props(width=514.51)
        sp_knot_removal = SPKnotRemoval(**{"Control Geom": sp_knot_insertion_on_existing_knot.o.control_geom}, Degree=degree.output, **{"Unique Knot": sp_knot_insertion_on_existing_knot.o.unique_knot}, Multiplicity=sp_knot_insertion_on_existing_knot.o.multiplicity, **{"Removed Unique Knot Index": reroute}, Iterations=sp_knot_insertion_on_existing_knot.o.effective_iteration).props(width=269.78)
        store_named_attribute = ((sp_knot_removal >> g.StoreNamedAttribute.point.float(name="Knot", value=sp_knot_removal.o.unique_knot)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity", value=sp_knot_removal.o.multiplicity)).props(width=140.0)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(sp_knot_insertion_on_existing_knot.o.control_geom, name="Multiplicity", value=sp_knot_insertion_on_existing_knot.o.multiplicity).props(width=140.0)
        store_named_attribute_2 = g.StoreNamedAttribute.point.float(store_named_attribute_1, name="Knot", value=sp_knot_insertion_on_existing_knot.o.unique_knot).props(width=140.0)
        switch = g.Compare.integer.equal(iteration_addition_removal, 0).o.result.switch.integer(g.MenuSwitch.integer(view, {"In": 0, "Insert": 1, "Insert-Remove": 2}).o.output)
        (
            g.IndexSwitch.geometry(switch, (curve_to_mesh, store_named_attribute_2, store_named_attribute)).props(width=157.08)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (1249.8, 559.25), None, (("A", "Group Input", "Iteration (addition-removal)"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-575.37, 257.03), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Group": ("GeometryNodeGroup", (819.05, -69.57), None, (("Control Geom", "Group.011", "Control Geom"), ("Degree", "Separate Bundle", "Degree"), ("Iterations", "Group.011", "Effective Iteration"), ("Multiplicity", "Group.011", "Multiplicity"), ("Removed Unique Knot Index", "Reroute.002", "Output"), ("Unique Knot", "Group.011", "Unique Knot"), )),
            "Group Input": ("NodeGroupInput", (-988.18, 217.54), None, ()),
            "Group Output": ("NodeGroupOutput", (2095.01, 95.13), None, (("Geometry", "Index Switch", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (-376.04, -171.48), None, (("Clamped", "Group Input", "Clamped"), ("Segment CP", "Curve to Mesh", "Mesh"), )),
            "Group.005": ("GeometryNodeGroup", (158.79, 720.46), None, ()),
            "Group.011": ("GeometryNodeGroup", (130.9, 104.69), None, (("Added Unique Knot Index", "Reroute.002", "Output"), ("Clamped", "Group Input", "Clamped"), ("Compact Knot Length", "Separate Bundle", "Compact Knot Length"), ("Control Geom", "Curve to Mesh", "Mesh"), ("Cyclic", "Separate Bundle", "Cyclic"), ("Degree", "Separate Bundle", "Degree"), ("Iteration", "Reroute.003", "Output"), ("Multiplicity", "Separate Bundle", "Multiplicity"), ("Unique Knot", "Separate Bundle", "Unique Knot"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (1701.48, 257.72), None, (("0", "Curve to Mesh", "Mesh"), ("1", "Store Named Attribute.004", "Geometry"), ("2", "Store Named Attribute.001", "Geometry"), ("Index", "Switch", "Output"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1205.31, 364.49), None, (("Menu", "Group Input", "View"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-722.83, 250.81), None, (("Mesh", "Group Input", "Geometry"), )),
            "Reroute.002": ("NodeReroute", (75.41, -298.86), None, (("Input", "Reroute.010", "Output"), )),
            "Reroute.003": ("NodeReroute", (73.19, -329.64), None, (("Input", "Reroute.011", "Output"), )),
            "Reroute.010": ("NodeReroute", (7.91, -100.34), None, (("Input", "Group Input", "Unique Knot index"), )),
            "Reroute.011": ("NodeReroute", (-8.17, -115.76), None, (("Input", "Group Input", "Iteration (addition-removal)"), )),
            "Separate Bundle": ("NodeSeparateBundle", (-132.71, -262.01), None, (("Bundle", "Group.001", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1299.69, 23.03), None, (("Geometry", "Group", "Control Geom"), ("Value", "Group", "Unique Knot"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (1474.88, -7.31), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Group", "Multiplicity"), )),
            "Store Named Attribute.002": ("GeometryNodeStoreNamedAttribute", (842.99, 192.62), None, (("Geometry", "Group.011", "Control Geom"), ("Value", "Group.011", "Multiplicity"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (998.93, 156.48), None, (("Geometry", "Store Named Attribute.002", "Geometry"), ("Value", "Group.011", "Unique Knot"), )),
            "Switch": ("GeometryNodeSwitch", (1500.75, 374.71), None, (("False", "Menu Switch", "Output"), ("Switch", "Compare", "Result"), )),
        }