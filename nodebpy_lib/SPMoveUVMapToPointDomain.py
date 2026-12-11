from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMoveUVMapToPointDomain(CustomGeometryGroup):
    _name = "SP - Move UVMap to Point Domain"
    _color_tag = "ATTRIBUTE"
    _tree_properties = {"default_group_node_width": 220}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        inverted = tree.inputs.geometry("Inverted", description="The parts of the geometry not in the selection")
        geometry = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.vector("UVMap")
        evaluate_at_index = named_attribute.o.attribute.corner.at(g.CornersOfVertex().props(hide=True).o.corner_index)
        capture = g.CaptureAttribute.point(geometry=inverted)
        value = capture.items.vector(evaluate_at_index, "Value")
        store_named_attribute = (
            capture.o.geometry
            >> g.RemoveNamedAttribute(name="UVMap")
            >> g.StoreNamedAttribute.point.vector(name="UVMap", value=value.output)
        )
        (
            g.SampleIndex.point.boolean(inverted, named_attribute.o.exists).props(hide=True).o.value.switch.geometry(inverted, store_named_attribute)
            >> geometry
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Capture Attribute": ("GeometryNodeCaptureAttribute", (-30.85, -46.28), None, (("Geometry", "Group Input", "Inverted"), ("Value", "Evaluate at Index.005", "Value"), )),
            "Corners of Vertex.001": ("GeometryNodeCornersOfVertex", (-411.58, -299.17), None, ()),
            "Evaluate at Index.005": ("GeometryNodeFieldAtIndex", (-197.46, -59.67), None, (("Index", "Corners of Vertex.001", "Corner Index"), ("Value", "Named Attribute.002", "Attribute"), )),
            "Group Input": ("NodeGroupInput", (-589.96, 23.59), None, ()),
            "Group Output": ("NodeGroupOutput", (859.49, 68.7), None, (("Geometry", "Switch", "Output"), )),
            "Named Attribute.002": ("GeometryNodeInputNamedAttribute", (-413.87, -159.96), None, ()),
            "Remove Named Attribute": ("GeometryNodeRemoveAttribute", (138.35, -65.9), None, (("Geometry", "Capture Attribute", "Geometry"), )),
            "Sample Index": ("GeometryNodeSampleIndex", (-155.65, 34.86), None, (("Geometry", "Group Input", "Inverted"), ("Value", "Named Attribute.002", "Exists"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (354.97, -52.0), None, (("Geometry", "Remove Named Attribute", "Geometry"), ("Value", "Capture Attribute", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (598.39, 59.47), None, (("False", "Group Input", "Inverted"), ("Switch", "Sample Index", "Value"), ("True", "Store Named Attribute", "Geometry"), )),
        }