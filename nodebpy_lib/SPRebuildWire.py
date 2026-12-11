from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPGlobalToLocal import SPGlobalToLocal
from nodebpy_lib.utils.SPRebuildWireKnot import SPRebuildWireKnot
from nodebpy_lib.utils.attribute_utils.SPGetWeight import SPGetWeight


class SPRebuildWire(CustomGeometryGroup):
    _name = "SP - Rebuild Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_rebuild_wire", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        cp_support = tree.inputs.geometry("CP support")
        keep_position_global = tree.inputs.boolean("Keep Position Global", False, structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Wire Aligned"):
            is_closed = tree.inputs.boolean("Is Closed", False, structure_type="SINGLE", force_non_field=True)
            segment_count = tree.inputs.integer("Segment count", 0)
            segment_offset = tree.inputs.integer("Segment Offset", 0, description="Index offset of wire", structure_type="SINGLE", force_non_field=True)
        with tree.inputs.panel("Segment Aligned"):
            cp_count_per_segment = tree.inputs.integer("CP Count per segment", 0, description="Segment aligned")
            type = tree.inputs.integer("Type", 0, description="Segment aligned")
            degree = tree.inputs.integer("Degree", 0, description="Segment aligned")
            is_clamped = tree.inputs.boolean("Is Clamped", False)
        with tree.inputs.panel("Knot Lists"):
            knot_segment = tree.inputs.integer("Knot Segment", 0, hide_value=True)
            knot = tree.inputs.float("Knot", 0.0, hide_value=True)
            multiplicity = tree.inputs.integer("Multiplicity", 0, hide_value=True)
        wire = tree.outputs.geometry("Wire")

        with g.Frame("CP count"):
            sample_index = g.SampleIndex.point.integer(cp_support, (cp_count_per_segment - 1).max(0).point.leading(), g.Index()).props(hide=True)
            reroute = g.Reroute(input=sample_index.o.value).props(label="P Count accumulate", width=19.0)
        reroute_1 = g.Reroute(input=segment_count).props(width=19.0)
        reroute_2 = g.Reroute(input=type).props(width=19.0)
        reroute_3 = g.Reroute(input=cp_support).props(width=19.0)
        reroute_4 = g.Reroute(input=degree).props(width=19.0)
        reroute_5 = g.Reroute(input=keep_position_global).props(width=19.0)
        with g.Frame("CP Pos"):
            named_attribute = g.NamedAttribute.vector("CP_planar").props(width=255.69)
            named_attribute_1 = g.NamedAttribute.vector("CP_trim_contour_UV").props(width=255.69)
            object_info = g.ObjectInfo(g.SelfObject().props(width=129.53)).props(hide=True, hide_inputs=["As Instance"], hide_outputs=["Location", "Rotation", "Scale", "Geometry"])
            switch = named_attribute.o.exists.switch.vector(g.NamedAttribute.vector("CP_curve").props(width=255.69).o.attribute, named_attribute.o.attribute)
            switch_1 = named_attribute_1.o.exists.switch.vector(switch, named_attribute_1.o.attribute)
            sp_global_to_local = SPGlobalToLocal(Vector=switch_1, **{"Object Transform": object_info.o.transform}).props(width=193.37)
            switch_2 = reroute_5.o.output.switch.vector(sp_global_to_local, switch_1)
        reroute_6 = g.Reroute(input=is_clamped).props(width=19.0)
        reroute_7 = g.Reroute(input=g.Reroute(input=cp_support).props(width=19.0).o.output).props(width=19.0)
        with g.Frame("Endpoints"):
            repeat_zone = g.RepeatZone(reroute_1)
            enpoints = repeat_zone.items.boolean(name="Enpoints")
            compare = g.Compare.integer.equal(g.Index().props(hide=True), reroute.o.output.point.at(repeat_zone.iteration)).props(hide=True)
            (enpoints.current | compare).props(hide=True) >> enpoints.next
            sample_index_1 = g.SampleIndex.point.boolean(reroute_7, enpoints.result, g.Index()).props(hide=True)
        reroute_8 = g.Reroute(input=is_closed).props(width=19.0)
        with g.Frame("First and last point"):
            index = g.Index()
            domain_size = (reroute_3 >> g.DomainSize()).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            compare_1 = g.Compare.integer.equal(index, (domain_size.o.point_count - 1).props(hide=True)).props(hide=True)
            boolean_math = (compare_1.o.result & (~g.Reroute(input=reroute_8.o.output).props(width=19.0).o.output).props(hide=True)).props(hide=True)
            boolean_math_1 = (g.Compare.integer.equal(index, 0).props(hide=True).o.result | boolean_math).props(width=100.0, hide=True)
        with g.Frame():
            boolean_math_2 = (boolean_math_1 | sample_index_1).props(width=100.0, hide=True)
            integer_math = (g.AccumulateField.point.integer(boolean_math_2).props(width=100.0, hide=True).o.leading - 1).props(width=100.0, hide=True)
            evaluate_at_index = g.Reroute(input=reroute_2.o.output).props(width=19.0).o.output.point.at(integer_math)
            evaluate_at_index_1 = g.Reroute(input=reroute_4.o.output).props(width=19.0).o.output.point.at(integer_math)
            evaluate_at_index_2 = reroute_6.o.output.point.at(integer_math)
        reroute_9 = g.Reroute(input=reroute_8.o.output).props(width=19.0)
        with g.Frame("Geom"):
            reroute_10 = g.Reroute(input=reroute_7.o.output).props(width=19.0)
            domain_size_1 = g.DomainSize(reroute_10).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            mesh_line = g.MeshLine(domain_size_1.o.point_count).props(hide=True, hide_inputs=["Start Location", "Offset"])
            reroute_11 = g.Reroute(input=reroute_10.o.output).props(width=19.0)
            sp_get_weight = SPGetWeight(Geometry=reroute_11)
            sample_index_2 = g.SampleIndex.point.float(reroute_11, sp_get_weight.o.weights, g.Index()).props(hide=True)
            sample_index_3 = g.SampleIndex.point.vector(reroute_10, switch_2, g.Index().props(width=100.0, hide=True)).props(hide=True)
            set_position = (
                reroute_9.o.output.switch.geometry(mesh_line, g.MeshCircle(domain_size_1.o.point_count).props(hide=True))
                >> g.SetPosition(position=sample_index_3)
            )
            store_named_attribute = g.StoreNamedAttribute.point.float(set_position, name="Weight", value=sample_index_2).props(width=140.0)
            switch_3 = sp_get_weight.o.exists.switch.geometry(set_position, store_named_attribute)
        reroute_12 = g.Reroute(input=g.Reroute(input=reroute.o.output).props(width=19.0).o.output).props(width=19.0)
        with g.Frame():
            store_named_attribute_1 = (((switch_3 >> g.StoreNamedAttribute.point.boolean(selection=(boolean_math_2 & evaluate_at_index_2).props(hide=True), name="Endpoints", value=True)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Degree", value=evaluate_at_index_1)).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Type", value=evaluate_at_index)).props(width=140.0)
        (
            SPRebuildWireKnot(Geometry=store_named_attribute_1, **{"Segment count": g.Reroute(input=reroute_1.o.output).props(width=19.0), "Segment Offset": g.Reroute(input=segment_offset).props(width=19.0), "Knot Segment": g.Reroute(input=knot_segment).props(width=19.0)}, Knot=g.Reroute(input=knot).props(width=19.0), Multiplicity=g.Reroute(input=multiplicity).props(width=19.0), **{"Count per Segment": cp_count_per_segment, "P Count Accumulate": reroute_12}).props(width=160.0)
            >> wire
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Accumulate Field": ("GeometryNodeAccumulateField", (367.18, -36.28), "Frame", (("Value", "Integer Math", "Value"), )),
            "Accumulate Field.004": ("GeometryNodeAccumulateField", (30.26, -88.6), "Frame.003", (("Value", "Boolean Math.004", "Boolean"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (545.97, -99.43), "Frame.005", (("Boolean", "Compare.005", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (539.03, -135.2), "Frame.005", (("Boolean", "Reroute.001", "Output"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (624.45, -123.81), "Frame.001", (("Boolean", "Repeat Input.001", "Enpoints"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (30.01, -60.89), "Frame.010", (("Boolean", "Boolean Math.004", "Boolean"), ("Boolean#1", "Evaluate at Index.003", "Value"), )),
            "Boolean Math.004": ("FunctionNodeBooleanMath", (30.26, -44.77), "Frame.003", (("Boolean", "Boolean Math.005", "Boolean"), ("Boolean#1", "Sample Index.007", "Value"), )),
            "Boolean Math.005": ("FunctionNodeBooleanMath", (704.33, -68.06), "Frame.005", (("Boolean", "Compare.004", "Result"), ("Boolean#1", "Boolean Math", "Boolean"), )),
            "Compare.002": ("FunctionNodeCompare", (457.73, -154.86), "Frame.001", (("A", "Index.002", "Index"), ("B", "Evaluate at Index.001", "Value"), )),
            "Compare.004": ("FunctionNodeCompare", (372.67, -53.9), "Frame.005", (("A", "Index", "Index"), )),
            "Compare.005": ("FunctionNodeCompare", (369.44, -101.9), "Frame.005", (("A", "Index", "Index"), ("B", "Integer Math.006", "Value"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (73.35, -142.18), "Frame.008", (("Geometry", "Reroute.004", "Output"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (30.2, -103.76), "Frame.005", (("Geometry", "Reroute.003", "Output"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (173.47, -30.22), "Frame.003", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.009", "Output"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (273.07, -206.06), "Frame.001", (("Index", "Repeat Input.001", "Iteration"), ("Value", "Reroute.014", "Output"), )),
            "Evaluate at Index.002": ("GeometryNodeFieldAtIndex", (178.56, -169.18), "Frame.003", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.008", "Output"), )),
            "Evaluate at Index.003": ("GeometryNodeFieldAtIndex", (166.07, -312.26), "Frame.003", (("Index", "Integer Math.007", "Value"), ("Value", "Reroute.010", "Output"), )),
            "Frame": ("NodeFrame", (-1887.35, 308.68), None, ()),
            "Frame.001": ("NodeFrame", (-922.24, 625.27), None, ()),
            "Frame.002": ("NodeFrame", (-1770.35, -506.61), None, ()),
            "Frame.003": ("NodeFrame", (383.29, 550.59), None, ()),
            "Frame.005": ("NodeFrame", (-480.71, 836.51), None, ()),
            "Frame.008": ("NodeFrame", (-290.4, -381.67), None, ()),
            "Frame.010": ("NodeFrame", (793.06, 161.47), None, ()),
            "Group": ("GeometryNodeGroup", (601.81, -382.89), "Frame.002", (("Object Transform", "Object Info.002", "Transform"), ("Vector", "Switch.003", "Output"), )),
            "Group Input": ("NodeGroupInput", (-2307.82, -13.35), None, ()),
            "Group Output": ("NodeGroupOutput", (2178.15, 11.22), None, (("Wire", "Group.001", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (1922.08, 40.0), None, (("Count per Segment", "Group Input", "CP Count per segment"), ("Geometry", "Store Named Attribute.003", "Geometry"), ("Knot", "Reroute.017", "Output"), ("Knot Segment", "Reroute.016", "Output"), ("Multiplicity", "Reroute.018", "Output"), ("P Count Accumulate", "Reroute.020", "Output"), ("Segment Offset", "Reroute.021", "Output"), ("Segment count", "Reroute.019", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (191.2, -35.94), "Frame.005", ()),
            "Index.001": ("GeometryNodeInputIndex", (115.79, -273.88), "Frame.008", ()),
            "Index.002": ("GeometryNodeInputIndex", (274.34, -167.49), "Frame.001", ()),
            "Index.003": ("GeometryNodeInputIndex", (450.36, -525.77), "Frame.008", ()),
            "Index.004": ("GeometryNodeInputIndex", (1018.99, -165.93), "Frame.001", ()),
            "Index.005": ("GeometryNodeInputIndex", (362.37, -238.27), "Frame", ()),
            "Integer Math": ("FunctionNodeIntegerMath", (192.58, -76.14), "Frame", (("Value", "Integer Math.002", "Value"), )),
            "Integer Math.002": ("FunctionNodeIntegerMath", (30.21, -71.21), "Frame", (("Value", "Group Input", "CP Count per segment"), )),
            "Integer Math.006": ("FunctionNodeIntegerMath", (195.84, -103.64), "Frame.005", (("Value", "Domain Size.001", "Point Count"), )),
            "Integer Math.007": ("FunctionNodeIntegerMath", (30.26, -132.42), "Frame.003", (("Value", "Accumulate Field.004", "Leading"), )),
            "Mesh Circle": ("GeometryNodeMeshCircle", (251.43, -162.17), "Frame.008", (("Vertices", "Domain Size", "Point Count"), )),
            "Mesh Line": ("GeometryNodeMeshLine", (251.59, -119.61), "Frame.008", (("Count", "Domain Size", "Point Count"), )),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (37.23, -36.18), "Frame.002", ()),
            "Named Attribute.004": ("GeometryNodeInputNamedAttribute", (32.26, -180.05), "Frame.002", ()),
            "Named Attribute.009": ("GeometryNodeInputNamedAttribute", (30.35, -316.06), "Frame.002", ()),
            "Object Info.002": ("GeometryNodeObjectInfo", (362.73, -499.87), "Frame.002", (("Object", "Self Object.001", "Self Object"), )),
            "Repeat Input.001": ("GeometryNodeRepeatInput", (30.03, -56.1), "Frame.001", (("Iterations", "Reroute", "Output"), )),
            "Repeat Output.001": ("GeometryNodeRepeatOutput", (804.43, -101.19), "Frame.001", (("Enpoints", "Boolean Math.002", "Boolean"), )),
            "Reroute": ("NodeReroute", (-1268.09, -120.75), None, (("Input", "Group Input", "Segment count"), )),
            "Reroute.001": ("NodeReroute", (49.74, -146.87), "Frame.005", (("Input", "Reroute.022", "Output"), )),
            "Reroute.002": ("NodeReroute", (-1269.94, -176.01), None, (("Input", "Group Input", "Type"), )),
            "Reroute.003": ("NodeReroute", (-1727.56, 726.36), None, (("Input", "Group Input", "CP support"), )),
            "Reroute.004": ("NodeReroute", (35.21, -208.21), "Frame.008", (("Input", "Reroute.011", "Output"), )),
            "Reroute.005": ("NodeReroute", (-1269.94, -196.63), None, (("Input", "Group Input", "Degree"), )),
            "Reroute.006": ("NodeReroute", (353.2, -483.61), "Frame.008", (("Input", "Reroute.004", "Output"), )),
            "Reroute.007": ("NodeReroute", (-1268.09, -69.52), None, (("Input", "Group Input", "Keep Position Global"), )),
            "Reroute.008": ("NodeReroute", (79.4, -373.94), "Frame.003", (("Input", "Reroute.005", "Output"), )),
            "Reroute.009": ("NodeReroute", (74.38, -350.99), "Frame.003", (("Input", "Reroute.002", "Output"), )),
            "Reroute.010": ("NodeReroute", (-1269.94, -217.24), None, (("Input", "Group Input", "Is Clamped"), )),
            "Reroute.011": ("NodeReroute", (-597.88, 71.45), None, (("Input", "Reroute.013", "Output"), )),
            "Reroute.012": ("NodeReroute", (-564.67, 40.22), None, (("Input", "Reroute.022", "Output"), )),
            "Reroute.013": ("NodeReroute", (-1262.64, -40.87), None, (("Input", "Group Input", "CP support"), )),
            "Reroute.014": ("NodeReroute", (743.19, -68.51), "Frame", (("Input", "Sample Index.008", "Value"), )),
            "Reroute.015": ("NodeReroute", (-934.9, -293.5), None, (("Input", "Reroute.014", "Output"), )),
            "Reroute.016": ("NodeReroute", (1510.01, -216.05), None, (("Input", "Group Input", "Knot Segment"), )),
            "Reroute.017": ("NodeReroute", (1510.01, -238.05), None, (("Input", "Group Input", "Knot"), )),
            "Reroute.018": ("NodeReroute", (1510.01, -260.05), None, (("Input", "Group Input", "Multiplicity"), )),
            "Reroute.019": ("NodeReroute", (1493.22, -129.7), None, (("Input", "Reroute", "Output"), )),
            "Reroute.020": ("NodeReroute", (1506.98, -287.1), None, (("Input", "Reroute.015", "Output"), )),
            "Reroute.021": ("NodeReroute", (1493.36, -154.39), None, (("Input", "Group Input", "Segment Offset"), )),
            "Reroute.022": ("NodeReroute", (-1268.09, -95.13), None, (("Input", "Group Input", "Is Closed"), )),
            "SP - Get Weight": ("GeometryNodeGroup", (427.75, -331.06), "Frame.008", (("Geometry", "Reroute.006", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (259.04, -211.42), "Frame.008", (("Geometry", "Reroute.004", "Output"), ("Index", "Index.001", "Index"), ("Value", "Switch", "Output"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (633.57, -476.91), "Frame.008", (("Geometry", "Reroute.006", "Output"), ("Index", "Index.003", "Index"), ("Value", "SP - Get Weight", "Weights"), )),
            "Sample Index.007": ("GeometryNodeSampleIndex", (1028.25, -121.84), "Frame.001", (("Geometry", "Reroute.011", "Output"), ("Index", "Index.004", "Index"), ("Value", "Repeat Output.001", "Enpoints"), )),
            "Sample Index.008": ("GeometryNodeSampleIndex", (523.03, -62.08), "Frame", (("Geometry", "Group Input", "CP support"), ("Index", "Index.005", "Index"), ("Value", "Accumulate Field", "Leading"), )),
            "Self Object.001": ("GeometryNodeSelfObject", (208.62, -490.25), "Frame.002", ()),
            "Set Position": ("GeometryNodeSetPosition", (634.97, -110.1), "Frame.008", (("Geometry", "Switch.006", "Output"), ("Position", "Sample Index.001", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (211.85, -29.95), "Frame.010", (("Geometry", "Switch.001", "Output"), ("Selection", "Boolean Math.003", "Boolean"), )),
            "Store Named Attribute.003": ("GeometryNodeStoreNamedAttribute", (524.75, -29.95), "Frame.010", (("Geometry", "Store Named Attribute.004", "Geometry"), ("Value", "Evaluate at Index", "Value"), )),
            "Store Named Attribute.004": ("GeometryNodeStoreNamedAttribute", (368.31, -29.95), "Frame.010", (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Evaluate at Index.002", "Value"), )),
            "Store Named Attribute.005": ("GeometryNodeStoreNamedAttribute", (821.09, -339.38), "Frame.008", (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index.003", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (868.23, -315.48), "Frame.002", (("False", "Group", "Vector"), ("Switch", "Reroute.007", "Output"), ("True", "Switch.003", "Output"), )),
            "Switch.001": ("GeometryNodeSwitch", (981.18, -180.44), "Frame.008", (("False", "Set Position", "Geometry"), ("Switch", "SP - Get Weight", "Exists"), ("True", "Store Named Attribute.005", "Geometry"), )),
            "Switch.002": ("GeometryNodeSwitch", (416.15, -59.9), "Frame.002", (("False", "Named Attribute.003", "Attribute"), ("Switch", "Named Attribute.004", "Exists"), ("True", "Named Attribute.004", "Attribute"), )),
            "Switch.003": ("GeometryNodeSwitch", (414.26, -223.14), "Frame.002", (("False", "Switch.002", "Output"), ("Switch", "Named Attribute.009", "Exists"), ("True", "Named Attribute.009", "Attribute"), )),
            "Switch.006": ("GeometryNodeSwitch", (445.0, -35.81), "Frame.008", (("False", "Mesh Line", "Mesh"), ("Switch", "Reroute.012", "Output"), ("True", "Mesh Circle", "Mesh"), )),
        }