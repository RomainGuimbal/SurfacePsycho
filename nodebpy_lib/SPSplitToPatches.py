from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPReorderGridIndex import SPReorderGridIndex
from nodebpy_lib.utils.attribute_utils.SPObjectTypeID import SPObjectTypeID


class SPSplitToPatches(CustomGeometryGroup):
    _name = "SP - Split to Patches"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_split_to_patches", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        flattness_sensitivity = tree.inputs.float("Flattness Sensitivity", 0.01, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")

        with g.Frame("Split patches"):
            boolean_math = g.NamedAttribute.boolean("uv_seam").o.attribute | g.NamedAttribute.boolean("sharp_edge").o.attribute
            split_to_instances = (
                geometry
                >> g.SplitEdges(selection=boolean_math)
                >> g.SplitToInstances.point(group_id=g.MeshIsland().o.island_index)
            )
        with g.Frame():
            for_each = g.ForEachGeometryElementZone.instance(geometry=split_to_instances.o.instances)
            output = for_each.main_items.integer(name="Output")
            instances = for_each.generated_items.geometry(name="Instances")
            realize_instances = g.RealizeInstances(geometry=for_each.input.o.element, realize_to_point_domain=True)
            attribute_statistic = g.AttributeStatistic.face.vector(realize_instances, attribute=g.Normal().o.normal).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Sum", "Min", "Max", "Range", "Variance"])
            compare = attribute_statistic.o.standard_deviation.length() > g.Reroute(input=flattness_sensitivity).props(width=19.0)
            switch = compare.switch.geometry(for_each.input.o.element, g.GeometryToInstance(SPReorderGridIndex(Geometry=realize_instances).props(width=240.0)))
            switch_1 = compare.switch.integer(SPObjectTypeID().props(width=160.0), SPObjectTypeID(**{"Object Type": "Bezier Surface"}).props(width=160.0))
            switch_1 >> output.input
            switch >> instances.input
        store_named_attribute = g.StoreNamedAttribute.instance.integer(instances.output, name="SP_type", value=for_each.output >> g.SampleIndex.instance.integer(value=output.output, index=g.Index())).props(width=140.0)
        separate_geometry = g.SeparateGeometry.instance(store_named_attribute, g.Compare.integer.equal(g.Index(), 8))
        _realize_instances_1 = g.RealizeInstances(separate_geometry.o.selection)

        store_named_attribute >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (421.6, -248.7), "Frame.001", (("Attribute", "Normal", "Normal"), ("Geometry", "Realize Instances", "Geometry"), )),
            "Boolean Math": ("FunctionNodeBooleanMath", (201.0, -89.0), "Frame", (("Boolean", "Named Attribute.003", "Attribute"), ("Boolean#1", "Named Attribute.002", "Attribute"), )),
            "Compare": ("FunctionNodeCompare", (3089.27, -713.62), None, (("A", "Index.001", "Index"), )),
            "Compare.001": ("FunctionNodeCompare", (878.61, -275.74), "Frame.001", (("A", "Vector Math", "Value"), ("B", "Reroute", "Output"), )),
            "For Each Geometry Element Input.001": ("GeometryNodeForeachGeometryElementInput", (30.18, -214.38), "Frame.001", (("Geometry", "Split to Instances.002", "Instances"), )),
            "For Each Geometry Element Output.001": ("GeometryNodeForeachGeometryElementOutput", (1440.53, -186.12), "Frame.001", (("Instances", "Switch", "Output"), ("Output", "Switch.001", "Output"), )),
            "Frame": ("NodeFrame", (187.94, -185.79), None, ()),
            "Frame.001": ("NodeFrame", (987.35, -190.06), None, ()),
            "Geometry to Instance": ("GeometryNodeGeometryToInstance", (827.91, -30.07), "Frame.001", (("Geometry", "SP - Reorder Grid Index", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (225.67, -606.36), None, ()),
            "Group Output": ("NodeGroupOutput", (3443.7, -464.94), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Index": ("GeometryNodeInputIndex", (2716.69, -402.3), None, ()),
            "Index.001": ("GeometryNodeInputIndex", (2824.68, -800.42), None, ()),
            "Mesh Island.002": ("GeometryNodeInputMeshIsland", (371.66, -213.78), "Frame", ()),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (31.41, -174.0), "Frame", ()),
            "Named Attribute.003": ("GeometryNodeInputNamedAttribute", (30.28, -36.12), "Frame", ()),
            "Normal": ("GeometryNodeInputNormal", (219.98, -371.89), "Frame.001", ()),
            "Realize Instances": ("GeometryNodeRealizeInstances", (221.55, -202.78), "Frame.001", (("Geometry", "For Each Geometry Element Input.001", "Element"), )),
            "Realize Instances.001": ("GeometryNodeRealizeInstances", (3573.58, -610.16), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Reroute": ("NodeReroute", (771.16, -479.46), "Frame.001", (("Input", "Group Input", "Flattness Sensitivity"), )),
            "SP - Object Type ID": ("GeometryNodeGroup", (852.65, -469.94), "Frame.001", ()),
            "SP - Object Type ID.001": ("GeometryNodeGroup", (851.15, -589.97), "Frame.001", ()),
            "SP - Reorder Grid Index": ("GeometryNodeGroup", (503.5, -29.92), "Frame.001", (("Geometry", "Realize Instances", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (2903.35, -215.9), None, (("Geometry", "For Each Geometry Element Output.001", "Geometry"), ("Index", "Index", "Index"), ("Value", "For Each Geometry Element Output.001", "Output"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (3344.04, -629.45), None, (("Geometry", "Store Named Attribute.001", "Geometry"), ("Selection", "Compare", "Result"), )),
            "Split Edges": ("GeometryNodeSplitEdges", (372.56, -106.7), "Frame", (("Mesh", "Group Input", "Geometry"), ("Selection", "Boolean Math", "Boolean"), )),
            "Split to Instances.002": ("GeometryNodeSplitToInstances", (546.13, -115.41), "Frame", (("Geometry", "Split Edges", "Mesh"), ("Group ID", "Mesh Island.002", "Island Index"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (3105.08, -387.24), None, (("Geometry", "For Each Geometry Element Output.001", "Instances"), ("Value", "Sample Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (1240.06, -146.95), "Frame.001", (("False", "For Each Geometry Element Input.001", "Element"), ("Switch", "Compare.001", "Result"), ("True", "Geometry to Instance", "Instances"), )),
            "Switch.001": ("GeometryNodeSwitch", (1113.16, -333.45), "Frame.001", (("False", "SP - Object Type ID", "ID"), ("Switch", "Compare.001", "Result"), ("True", "SP - Object Type ID.001", "ID"), )),
            "Vector Math": ("ShaderNodeVectorMath", (693.49, -293.95), "Frame.001", (("Vector", "Attribute Statistic", "Standard Deviation"), )),
        }