from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPDetectOuterWire(CustomGeometryGroup):
    _name = "SP - Detect Outer Wire"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        island_index = tree.outputs.integer("Island Index")

        reroute = g.Reroute(input=geometry).props(width=19.0)
        attribute_statistic = g.AttributeStatistic.point.vector(reroute, attribute=g.Position()).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        capture = g.CaptureAttribute.point(geometry=reroute)
        island_index_1 = capture.items.integer(g.MeshIsland().o.island_index, "Island Index")
        (
            capture.o.geometry
            >> g.SortElements.point(sort_weight=0.0 - g.Position().o.position.distance(attribute_statistic.o.median).props(hide=True))
            >> g.SampleIndex.point.integer(value=island_index_1.output)
            >> island_index
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.002": ("GeometryNodeAttributeStatistic", (-190.45, -139.53), None, (("Attribute", "Position.006", "Position"), ("Geometry", "Reroute.030", "Output"), )),
            "Capture Attribute.002": ("GeometryNodeCaptureAttribute", (-48.12, 92.32), None, (("Geometry", "Reroute.030", "Output"), ("Island Index", "Mesh Island.004", "Island Index"), )),
            "Group Input": ("NodeGroupInput", (-532.28, 101.79), None, ()),
            "Group Output": ("NodeGroupOutput", (582.76, 0.0), None, (("Island Index", "Sample Index.012", "Value"), )),
            "Math.003": ("ShaderNodeMath", (-20.93, -138.33), None, (("Value#1", "Vector Math.004", "Value"), )),
            "Mesh Island.004": ("GeometryNodeInputMeshIsland", (-263.05, 177.73), None, ()),
            "Position.006": ("GeometryNodeInputPosition", (-355.56, -237.27), None, ()),
            "Position.007": ("GeometryNodeInputPosition", (-194.18, -67.8), None, ()),
            "Reroute.030": ("NodeReroute", (-269.04, 43.37), None, (("Input", "Group Input", "Geometry"), )),
            "Sample Index.012": ("GeometryNodeSampleIndex", (352.37, 92.47), None, (("Geometry", "Sort Elements.002", "Geometry"), ("Value", "Capture Attribute.002", "Island Index"), )),
            "Sort Elements.002": ("GeometryNodeSortElements", (181.01, 138.42), None, (("Geometry", "Capture Attribute.002", "Geometry"), ("Sort Weight", "Math.003", "Value"), )),
            "Vector Math.004": ("ShaderNodeVectorMath", (-20.49, -95.87), None, (("Vector", "Position.007", "Position"), ("Vector#1", "Attribute Statistic.002", "Median"), )),
        }