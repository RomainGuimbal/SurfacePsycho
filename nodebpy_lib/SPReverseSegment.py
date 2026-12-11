from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPReverseSegment(CustomGeometryGroup):
    _name = "SP - Reverse Segment"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_switch_curve_direction", "show_modifier_manage_panel": False, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        segment = tree.inputs.geometry("Segment")
        segment_info = tree.inputs.bundle("Segment Info", description="Bundles to join together on the top level for each bundle. When there are duplicates, only the first occurrence is used")
        geometry = tree.outputs.geometry("Geometry")

        compare = g.Compare.integer.equal(g.Index(), 0)
        with g.Frame():
            curve_to_mesh = g.MeshToCurve(segment) >> g.ReverseCurve() >> g.CurveToMesh()
        remove_named_attribute = ((g.RemoveNamedAttribute(geometry=curve_to_mesh, pattern_mode="Wildcard", name="Knot*").props(warning_propagation="NONE") >> g.RemoveNamedAttribute(pattern_mode="Wildcard", name="Multiplicity*")).props(warning_propagation="NONE") >> g.RemoveNamedAttribute(name="Degree")).props(warning_propagation="NONE")
        separate_bundle = g.SeparateBundle(segment_info)
        separate_bundle.items.string("Type", structure_type="SINGLE")
        segment_type = separate_bundle.items.integer("Segment Type", structure_type="SINGLE")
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
        max_parameter = separate_bundle.items.float("Max Parameter", structure_type="SINGLE")
        separate_bundle.items.boolean("Rational", structure_type="SINGLE")
        separate_bundle.items.boolean("Clamped", structure_type="SINGLE")
        separate_bundle.items.boolean("Cyclic", structure_type="SINGLE")
        integer_math = (compact_knot_length.output - 1).props(hide=True) - g.Index()
        reroute = g.Reroute(input=segment_type.output).props(width=19.0)
        store_named_attribute = g.StoreNamedAttribute.point.integer(curve_to_mesh, compare, "Degree", degree.output).props(width=140.0)
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": store_named_attribute, "Knot support": segment, "Unique Knot": (max_parameter.output - unique_knot.output).point.at(integer_math)}, Multiplicity=multiplicity.output.point.at(integer_math)).props(width=175.0)
        (
            (g.Compare.integer.equal(reroute, 1).o.result.switch.geometry(remove_named_attribute, sp_store_segment_knot) >> g.StoreNamedAttribute.point.integer(selection=compare, name="Type", value=reroute)).props(width=140.0)
            >> geometry
        )
        _transfer_attributes = g.TransferAttributes()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (572.11, -330.24), None, (("A", "Index", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (1614.88, 553.96), None, (("A", "Reroute", "Output"), )),
            "Curve to Mesh.001": ("GeometryNodeCurveToMesh", (341.5, -32.1), "Frame", (("Curve", "Reverse Curve", "Curve"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (820.52, 196.47), None, (("Index", "Integer Math", "Value"), ("Value", "Separate Bundle.001", "Multiplicity"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (820.08, 333.68), None, (("Index", "Integer Math", "Value"), ("Value", "Math", "Value"), )),
            "Frame": ("NodeFrame", (183.18, -6.35), None, ()),
            "Group Input": ("NodeGroupInput", (-211.6, -150.55), None, ()),
            "Group Output": ("NodeGroupOutput", (2357.59, -149.03), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (410.83, -388.92), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (295.36, 207.36), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (561.13, 345.42), None, (("Value", "Integer Math.001", "Value"), ("Value#1", "Index.001", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (383.02, 295.2), None, (("Value", "Separate Bundle.001", "Compact Knot Length"), )),
            "Math": ("ShaderNodeMath", (563.33, 207.52), None, (("Value", "Separate Bundle.001", "Max Parameter"), ("Value#1", "Separate Bundle.001", "Unique Knot"), )),
            "Mesh to Curve.001": ("GeometryNodeMeshToCurve", (30.03, -30.3), "Frame", (("Mesh", "Group Input", "Segment"), )),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (858.72, -36.88), None, (("Geometry", "Curve to Mesh.001", "Mesh"), )),
            "Remove Named Attribute.001": ("GeometryNodeRemoveAttribute", (1062.21, -41.07), None, (("Geometry", "Remove Named Attribute", "Geometry"), )),
            "Remove Named Attribute.002": ("GeometryNodeRemoveAttribute", (1264.37, -36.93), None, (("Geometry", "Remove Named Attribute.001", "Geometry"), )),
            "Reroute": ("NodeReroute", (1424.05, 448.15), None, (("Input", "Separate Bundle.001", "Segment Type"), )),
            "Reverse Curve": ("GeometryNodeReverseCurve", (185.02, -32.99), "Frame", (("Curve", "Mesh to Curve.001", "Curve"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1346.98, -166.2), None, (("Knot support", "Group Input", "Segment"), ("Multiplicity", "Evaluate at Index", "Value"), ("Segment CP", "Store Named Attribute", "Geometry"), ("Unique Knot", "Evaluate at Index.001", "Value"), )),
            "Separate Bundle.001": ("NodeSeparateBundle", (-8.48, 516.92), None, (("Bundle", "Group Input", "Segment Info"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (982.5, -379.54), None, (("Geometry", "Curve to Mesh.001", "Mesh"), ("Selection", "Compare", "Result"), ("Value", "Separate Bundle.001", "Degree"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (2166.07, -36.84), None, (("Geometry", "Switch", "Output"), ("Selection", "Compare", "Result"), ("Value", "Reroute", "Output"), )),
            "Switch": ("GeometryNodeSwitch", (1909.97, 7.08), None, (("False", "Remove Named Attribute.002", "Geometry"), ("Switch", "Compare.001", "Result"), ("True", "SP - Store Segment Knot", "Segment CP"), )),
            "Transfer Attributes": ("GeometryNodeTransferAttributes", (1310.97, -451.84), None, ()),
        }