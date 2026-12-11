from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPCopyCompoundNearestShapes(CustomGeometryGroup):
    _name = "SP - Copy Compound Nearest Shapes"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        compound = tree.inputs.object("Compound", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        domain_size = g.DomainSize(geometry).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        instance_bounds = g.InstanceBounds(False)
        object_info = g.ObjectInfo(object=compound, transform_space="RELATIVE")
        separate_components = g.SeparateComponents(object_info.o.geometry).props(width=140.0, hide_outputs=["Mesh", "Curve", "Grease Pencil", "Point Cloud", "Volume"])
        capture = g.CaptureAttribute.instance(geometry=separate_components.o.instances)
        result = capture.items.vector(g.Mix.vector(0.5, instance_bounds.o.min, instance_bounds.o.max).o.result_vector, "Result")
        switch = g.Compare.integer.equal(domain_size.o.point_count, 0).o.result.switch.geometry(geometry, g.Points(radius=0.0).props(hide=True))
        reroute = g.Reroute(input=switch).props(width=19.0)
        sample_nearest = (
            capture.o.geometry
            >> g.InstancesToPoints(position=result.output.transform(object_info.o.transform))
            >> g.SampleNearest.point()
        )
        sample_index = g.SampleIndex.point.integer(reroute, sample_nearest, g.Index())
        sample_index_1 = g.SampleIndex.point.vector(separate_components.o.instances, g.Position(), sample_index).props(hide=True)
        sample_index_2 = g.SampleIndex.instance.integer(separate_components.o.instances, g.NamedAttribute.integer("SP_type").o.attribute, sample_index)
        (
            (g.SetPosition(geometry=reroute, position=sample_index_1) >> g.InstanceOnPoints(instance=separate_components.o.instances, instance_index=sample_index, pick_instance=True) >> g.StoreNamedAttribute.instance.integer(name="SP_type", value=sample_index_2)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-16.55, -405.73), None, (("Geometry", "Separate Components", "Instances"), ("Result", "Mix", "Result#1"), )),
            "Compare": ("FunctionNodeCompare", (-327.78, 59.35), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-516.33, 56.45), None, (("Geometry", "Group Input", "Geometry"), )),
            "Group Input": ("NodeGroupInput", (-824.86, -84.9), None, ()),
            "Group Output": ("NodeGroupOutput", (2123.8, -239.13), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Index.001": ("GeometryNodeInputIndex", (542.87, -570.21), None, ()),
            "Instance Bounds": ("GeometryNodeInputInstanceBounds", (-452.54, -554.12), None, ()),
            "Instance on Points": ("GeometryNodeInstanceOnPoints", (1569.22, -153.7), None, (("Instance", "Separate Components", "Instances"), ("Instance Index", "Sample Index", "Value"), ("Points", "Set Position", "Geometry"), )),
            "Instances to Points": ("GeometryNodeInstancesToPoints", (350.97, -416.43), None, (("Instances", "Capture Attribute", "Geometry"), ("Position", "Transform Point", "Vector"), )),
            "Mix": ("ShaderNodeMix", (-277.99, -460.03), None, (("A#1", "Instance Bounds", "Min"), ("B#1", "Instance Bounds", "Max"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (993.77, -628.04), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (-522.59, -217.32), None, (("Object", "Group Input", "Compound"), )),
            "Points": ("GeometryNodePoints", (-329.78, -122.28), None, ()),
            "Position": ("GeometryNodeInputPosition", (754.99, -211.22), None, ()),
            "Reroute": ("NodeReroute", (549.69, -124.97), None, (("Input", "Switch", "Output"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (755.71, -319.45), None, (("Geometry", "Reroute", "Output"), ("Index", "Index.001", "Index"), ("Value", "Sample Nearest", "Index"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (993.15, -167.83), None, (("Geometry", "Separate Components", "Instances"), ("Index", "Sample Index", "Value"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (1161.57, -492.75), None, (("Geometry", "Separate Components", "Instances"), ("Index", "Sample Index", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Nearest": ("GeometryNodeSampleNearest", (542.0, -427.06), None, (("Geometry", "Instances to Points", "Points"), )),
            "Separate Components": ("GeometryNodeSeparateComponents", (-260.61, -250.29), None, (("Geometry", "Object Info", "Geometry"), )),
            "Set Position": ("GeometryNodeSetPosition", (1222.61, -90.29), None, (("Geometry", "Reroute", "Output"), ("Position", "Sample Index.001", "Value"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (1838.88, -220.63), None, (("Geometry", "Instance on Points", "Instances"), ("Value", "Sample Index.002", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (-139.3, 11.85), None, (("False", "Group Input", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Points", "Points"), )),
            "Transform Point": ("FunctionNodeTransformPoint", (167.98, -512.55), None, (("Transform", "Object Info", "Transform"), ("Vector", "Capture Attribute", "Result"), )),
        }