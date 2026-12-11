from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPFitPatchIntern import SPFitPatchIntern
from nodebpy_lib.SPInterpolateBezierPatchUniform import SPInterpolateBezierPatchUniform
from nodebpy_lib.SPInterpolatePatch import SPInterpolatePatch
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex


class PROTOHybriidi(CustomGeometryGroup):
    _name = "PROTO hybriidi"
    _tree_properties = {"default_group_node_width": 130, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        object = tree.inputs.object("Object", optional_label=True)
        _value = tree.inputs.float("Value", 0.0, hide_value=True)
        attribute_name = tree.inputs.string("Attribute Name", "")
        geometry_1 = tree.outputs.geometry("Geometry")

        object_info = g.ObjectInfo(object=object, transform_space="RELATIVE")
        with g.Frame("Attribute check"):
            reroute = g.Reroute(input=object_info.o.geometry).props(width=19.0)
            get_attribute_names = g.GetAttributeNames(geometry=reroute, filter_domain=True, domain="Face")
            filter_list = get_attribute_names.o.names.filter(g.Compare.string.equal(get_attribute_names, attribute_name))
            get_attribute_names_1 = g.GetAttributeNames(geometry=reroute, data_type="Boolean", filter_domain=True, domain="Edge")
            filter_list_1 = get_attribute_names_1.o.names.filter(g.Compare.string.equal(get_attribute_names_1, attribute_name))
            get_attribute_names_2 = g.GetAttributeNames(geometry=reroute, data_type="Boolean", filter_domain=True)
            filter_list_2 = get_attribute_names_2.o.names.filter(g.Compare.string.equal(get_attribute_names_2, attribute_name))
            compare = g.Compare.integer.equal(filter_list.list_length(), 0).props(width=100.0, hide=True)
            compare_1 = g.Compare.integer.equal(filter_list_1.list_length(), 0).props(width=100.0, hide=True)
            boolean_math = (g.Compare.integer.equal(filter_list_2.list_length(), 0).props(width=100.0, hide=True).o.result & compare_1).props(hide=True)
            join_strings = g.JoinStrings((g.String("No attribute named").props(width=145.0), attribute_name, g.String("on target").props(width=145.0)), delimiter=" ")
            _warning = g.Warning(show=(boolean_math & compare).props(hide=True), message=join_strings)
            g.Frame("Should also be compatible with integers to avoid a wall of attr").props(width=830.86, height=340.42)
        with g.Frame("Isolate geom depending on attribute domain"):
            index = g.Index()
            named_attribute = g.NamedAttribute.boolean(attribute_name)
            reroute_1 = g.Reroute(input=object_info.o.geometry).props(width=19.0)
            separate_geometry = g.SeparateGeometry.point(reroute_1, g.SampleIndex.point.boolean(reroute_1, named_attribute.o.attribute, index))
            separate_geometry_1 = g.SeparateGeometry.edge(reroute_1, g.SampleIndex.edge.boolean(object_info.o.geometry, named_attribute.o.attribute, index))
            separate_geometry_2 = g.SeparateGeometry.face(reroute_1, g.SampleIndex.face.boolean(object_info.o.geometry, named_attribute.o.attribute, index))
            switch = (~compare_1.o.result).props(hide=True).switch.geometry(separate_geometry.o.selection, separate_geometry_1.o.selection)
            switch_1 = (~compare.o.result).props(hide=True).switch.geometry(switch, separate_geometry_2.o.selection)
        SPFitPatchIntern(Geometry=switch_1).props(width=428.47) >> geometry_1
        sp_reorder_grid_index = SPReorderGridIndex(Geometry=switch_1, **{"Rotate UV": "90°"})
        _sp_interpolate_bezier_patch_uniform = SPInterpolateBezierPatchUniform(Geometry=sp_reorder_grid_index, **{"U Count": sp_reorder_grid_index.o.u_count, "V Count": sp_reorder_grid_index.o.v_count}).props(width=240.0)
        _sp_interpolate_patch = SPInterpolatePatch(Geometry=sp_reorder_grid_index, **{"Patch Type": "NURBS", "Degree U": 5, "Degree V": 5})

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (1033.07, -411.73), "Frame", (("Boolean", "Boolean Math.001", "Boolean"), ("Boolean#1", "Compare.001", "Result"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (1032.28, -372.25), "Frame", (("Boolean", "Compare.003", "Result"), ("Boolean#1", "Compare.002", "Result"), )),
            "Boolean Math.002": ("FunctionNodeBooleanMath", (457.18, -776.82), "Frame.001", (("Boolean", "Compare.001", "Result"), )),
            "Boolean Math.003": ("FunctionNodeBooleanMath", (460.31, -741.82), "Frame.001", (("Boolean", "Compare.002", "Result"), )),
            "Compare": ("FunctionNodeCompare", (275.29, -428.83), "Frame", (("A", "Get Attribute Names", "Names"), ("B", "Group Input", "Attribute Name"), )),
            "Compare.001": ("FunctionNodeCompare", (812.01, -435.81), "Frame", (("A", "List Length", "Length"), )),
            "Compare.002": ("FunctionNodeCompare", (812.25, -283.85), "Frame", (("A", "List Length.002", "Length"), )),
            "Compare.003": ("FunctionNodeCompare", (814.62, -144.88), "Frame", (("A", "List Length.001", "Length"), )),
            "Compare.004": ("FunctionNodeCompare", (275.29, -255.5), "Frame", (("A", "Get Attribute Names.001", "Names"), ("B", "Group Input", "Attribute Name"), )),
            "Compare.005": ("FunctionNodeCompare", (275.29, -82.17), "Frame", (("A", "Get Attribute Names.002", "Names"), ("B", "Group Input", "Attribute Name"), )),
            "Filter List": ("GeometryNodeFilterList", (471.7, -445.24), "Frame", (("List", "Get Attribute Names", "Names"), ("Selection", "Compare", "Result"), )),
            "Filter List.001": ("GeometryNodeFilterList", (471.7, -281.07), "Frame", (("List", "Get Attribute Names.001", "Names"), ("Selection", "Compare.004", "Result"), )),
            "Filter List.002": ("GeometryNodeFilterList", (475.76, -108.79), "Frame", (("List", "Get Attribute Names.002", "Names"), ("Selection", "Compare.005", "Result"), )),
            "Frame": ("NodeFrame", (235.33, -890.02), None, ()),
            "Frame.001": ("NodeFrame", (930.71, -15.44), None, ()),
            "Frame.002": ("NodeFrame", (1422.96, -118.87), "Frame", ()),
            "Get Attribute Names": ("GeometryNodeGetAttributeNames", (74.26, -436.38), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Get Attribute Names.001": ("GeometryNodeGetAttributeNames", (76.46, -248.38), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Get Attribute Names.002": ("GeometryNodeGetAttributeNames", (82.8, -56.01), "Frame", (("Geometry", "Reroute.001", "Output"), )),
            "Group": ("GeometryNodeGroup", (2261.56, 124.99), None, (("Geometry", "Switch.001", "Output"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (2917.05, -221.58), None, (("Geometry", "Group", "Geometry"), )),
            "Group.027": ("GeometryNodeGroup", (2459.27, -232.17), None, (("Geometry", "SP - Sweep.001", "Geometry"), ("U Count", "SP - Sweep.001", "U Count"), ("V Count", "SP - Sweep.001", "V Count"), )),
            "Index": ("GeometryNodeInputIndex", (30.42, -460.93), "Frame.001", ()),
            "Join Strings": ("GeometryNodeStringJoin", (1139.24, -579.14), "Frame", (("Strings", "Group Input", "Attribute Name"), ("Strings", "String", "String"), ("Strings", "String.001", "String"), )),
            "List Length": ("GeometryNodeListLength", (647.66, -394.2), "Frame", (("List", "Filter List", "Selection"), )),
            "List Length.001": ("GeometryNodeListLength", (655.16, -104.03), "Frame", (("List", "Filter List.002", "Selection"), )),
            "List Length.002": ("GeometryNodeListLength", (657.38, -244.61), "Frame", (("List", "Filter List.001", "Selection"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (33.35, -325.71), "Frame.001", (("Name", "Group Input", "Attribute Name"), )),
            "Object Info": ("GeometryNodeObjectInfo", (-52.03, -71.91), None, (("Object", "Group Input", "Object"), )),
            "Reroute": ("NodeReroute", (116.88, -188.49), "Frame.001", (("Input", "Object Info", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (35.21, -80.43), "Frame", (("Input", "Object Info", "Geometry"), )),
            "SP - Sweep": ("GeometryNodeGroup", (2426.15, -426.2), None, (("Geometry", "SP - Sweep.001", "Geometry"), )),
            "SP - Sweep.001": ("GeometryNodeGroup", (2104.27, -296.68), None, (("Geometry", "Switch.001", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (256.99, -55.98), "Frame.001", (("Geometry", "Reroute", "Output"), ("Index", "Index", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (257.78, -259.7), "Frame.001", (("Geometry", "Object Info", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (257.78, -480.79), "Frame.001", (("Geometry", "Object Info", "Geometry"), ("Index", "Index", "Index"), ("Value", "Named Attribute", "Attribute"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (467.64, -110.61), "Frame.001", (("Geometry", "Reroute", "Output"), ("Selection", "Sample Index", "Value"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (472.02, -272.47), "Frame.001", (("Geometry", "Reroute", "Output"), ("Selection", "Sample Index.001", "Value"), )),
            "Separate Geometry.002": ("GeometryNodeSeparateGeometry", (467.64, -429.95), "Frame.001", (("Geometry", "Reroute", "Output"), ("Selection", "Sample Index.002", "Value"), )),
            "String": ("FunctionNodeInputString", (967.79, -568.74), "Frame", ()),
            "String.001": ("FunctionNodeInputString", (968.95, -633.49), "Frame", ()),
            "Switch": ("GeometryNodeSwitch", (721.79, -266.46), "Frame.001", (("False", "Separate Geometry", "Selection"), ("Switch", "Boolean Math.003", "Boolean"), ("True", "Separate Geometry.001", "Selection"), )),
            "Switch.001": ("GeometryNodeSwitch", (909.67, -289.36), "Frame.001", (("False", "Switch", "Output"), ("Switch", "Boolean Math.002", "Boolean"), ("True", "Separate Geometry.002", "Selection"), )),
            "Warning": ("GeometryNodeWarning", (1351.56, -418.73), "Frame", (("Message", "Join Strings", "String"), ("Show", "Boolean Math", "Boolean"), )),
        }