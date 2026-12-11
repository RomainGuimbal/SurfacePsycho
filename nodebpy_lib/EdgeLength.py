from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class EdgeLength(CustomGeometryGroup):
    _name = "Edge length"
    _tree_properties = {"default_group_node_width": 120}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        index = tree.inputs.integer("Index", 0)
        value = tree.outputs.float("Value")

        position = g.Position()
        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=index).props(width=19.0)
        (
            g.SampleIndex.point.vector(reroute, position, reroute_1).o.value.distance(g.SampleIndex.point.vector(reroute, position, reroute_1.o.output + 1.0))
            >> value
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-552.48, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (542.48, 0.0), None, (("Value", "Vector Math.002", "Value"), )),
            "Math": ("ShaderNodeMath", (-86.28, -115.46), None, (("Value", "Reroute.001", "Output"), )),
            "Position": ("GeometryNodeInputPosition", (-86.59, 78.78), None, ()),
            "Reroute": ("NodeReroute", (-270.85, 6.53), None, (("Input", "Group Input", "Geometry"), )),
            "Reroute.001": ("NodeReroute", (-259.33, -20.76), None, (("Input", "Group Input", "Index"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (129.03, 148.74), None, (("Geometry", "Reroute", "Output"), ("Index", "Reroute.001", "Output"), ("Value", "Position", "Position"), )),
            "Sample Index.002": ("GeometryNodeSampleIndex", (114.16, -50.6), None, (("Geometry", "Reroute", "Output"), ("Index", "Math", "Value"), ("Value", "Position", "Position"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (352.48, 67.48), None, (("Vector", "Sample Index.001", "Value"), ("Vector#1", "Sample Index.002", "Value"), )),
        }