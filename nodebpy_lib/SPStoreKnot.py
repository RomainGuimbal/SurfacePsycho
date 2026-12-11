from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPStoreKnot(CustomGeometryGroup):
    _name = "SP - Store Knot"
    _color_tag = "GEOMETRY"
    _tree_properties = {"node_tool_idname": "geometry.sp_store_knot", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        u_or_v_count = tree.inputs.integer("U or V Count", 0, structure_type="SINGLE", force_non_field=True)
        to_store_on = tree.inputs.geometry("To store on")
        knot_name = tree.inputs.string("Knot Name", "")
        multiplicity_name = tree.inputs.string("Multiplicity Name", "")
        has_changed = tree.inputs.boolean("Has changed", True)
        original = tree.inputs.geometry("Original")
        modified = tree.inputs.geometry("Modified")
        geometry = tree.outputs.geometry("Geometry")

        index = g.Index()
        boolean_math = ((g.Index() < u_or_v_count).props(hide=True) | (~has_changed).props(hide=True)).props(hide=True)
        reroute = g.Reroute(input=multiplicity_name).props(width=19.0)
        reroute_1 = g.Reroute(input=knot_name).props(width=19.0)
        named_attribute = g.NamedAttribute.float(reroute_1)
        reroute_2 = g.Reroute(input=to_store_on).props(width=19.0)
        switch = has_changed.switch.geometry(original, modified)
        reroute_3 = g.Reroute(input=switch).props(width=19.0)
        sample_index = g.SampleIndex.point.float(reroute_3, named_attribute.o.attribute, index).props(hide=True)
        sample_index_1 = g.SampleIndex.point.integer(reroute_3, g.NamedAttribute.integer(reroute).o.attribute, index).props(hide=True)
        store_named_attribute = g.StoreNamedAttribute.point.float(reroute_2, boolean_math, reroute_1, sample_index).props(width=140.0)
        store_named_attribute_1 = g.StoreNamedAttribute.point.integer(store_named_attribute, boolean_math, reroute, sample_index_1).props(width=140.0)
        (
            g.SampleIndex.point.boolean(switch, named_attribute.o.exists).o.value.switch.geometry(reroute_2, store_named_attribute_1)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (144.63, 123.26), None, (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (-563.47, 12.76), None, (("Boolean", "Group Input", "Has changed"), )),
            "Compare.003": ("FunctionNodeCompare", (-113.83, 175.93), None, (("A", "Index.002", "Index"), ("B", "Group Input", "U or V Count"), )),
            "Group Input": ("NodeGroupInput", (-849.69, 80.2), None, ()),
            "Group Output": ("NodeGroupOutput", (1051.27, -170.88), None, (("Geometry", "Switch", "Output"), )),
            "Index.001": ("GeometryNodeInputIndex", (-101.26, -68.74), None, ()),
            "Index.002": ("GeometryNodeInputIndex", (-277.9, 222.28), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-105.93, 76.69), None, (("Name", "Reroute.002", "Output"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-101.24, -137.38), None, (("Name", "Reroute.001", "Output"), )),
            "Reroute.001": ("NodeReroute", (-136.9, -277.4), None, (("Input", "Group Input", "Multiplicity Name"), )),
            "Reroute.002": ("NodeReroute", (-124.57, -56.84), None, (("Input", "Group Input", "Knot Name"), )),
            "Reroute.004": ("NodeReroute", (369.04, 166.27), None, (("Input", "Group Input", "To store on"), )),
            "Reroute.039": ("NodeReroute", (50.55, -19.4), None, (("Input", "Switch.005", "Output"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (139.11, 29.84), None, (("Geometry", "Reroute.039", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (138.54, -142.61), None, (("Geometry", "Reroute.039", "Output"), ("Index", "Index.001", "Index"), ("Value", "Named Attribute.001", "Attribute"), )),
            "Sample Index.003": ("GeometryNodeSampleIndex", (395.76, 408.54), None, (("Geometry", "Switch.005", "Output"), ("Value", "Named Attribute", "Exists"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (391.41, 102.16), None, (("Geometry", "Reroute.004", "Output"), ("Name", "Reroute.002", "Output"), ("Selection", "Boolean Math", "Boolean"), ("Value", "Sample Index.001", "Value"), )),
            "Store Named Attribute.006": ("GeometryNodeStoreNamedAttribute", (392.27, -130.81), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Name", "Reroute.001", "Output"), ("Selection", "Boolean Math", "Boolean"), ("Value", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (698.12, 229.69), None, (("False", "Reroute.004", "Output"), ("Switch", "Sample Index.003", "Value"), ("True", "Store Named Attribute.006", "Geometry"), )),
            "Switch.005": ("GeometryNodeSwitch", (-348.72, 35.23), None, (("False", "Group Input", "Original"), ("Switch", "Group Input", "Has changed"), ("True", "Group Input", "Modified"), )),
        }