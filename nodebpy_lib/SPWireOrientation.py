from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPWireOrientation(CustomGeometryGroup):
    _name = "SP - Wire Orientation"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        wire_cp = tree.inputs.geometry("Wire CP", description="Geometry to get the domain sizes of. Only the root geometry is considered, not nested instances")
        normal = tree.inputs.vector("Normal", (0.0, 0.0, 1.0), min_value=-10_000.0, max_value=10_000.0)
        isreversed = tree.outputs.boolean("IsReversed")

        with g.Frame("Polyline Area [shoelace method]"):
            position = g.Position()
            evaluate_at_index = position.o.position.point.at((g.Index().o.index + 1) % g.DomainSize(wire_cp).o.edge_count)
            attribute_statistic = g.AttributeStatistic.point.float(wire_cp, attribute=position.o.position.cross(evaluate_at_index).dot(normal)).props(hide_inputs=["Selection"], hide_outputs=["Mean", "Median", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        (attribute_statistic.o.sum < 0.0) >> isreversed

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (1211.66, -166.91), "Frame", (("Attribute", "Vector Math.001", "Value"), ("Geometry", "Group Input", "Wire CP"), )),
            "Compare": ("FunctionNodeCompare", (504.35, -135.79), None, (("A", "Attribute Statistic.001", "Sum"), )),
            "Domain Size.001": ("GeometryNodeAttributeDomainSize", (176.14, -191.95), "Frame", (("Geometry", "Group Input", "Wire CP"), )),
            "Evaluate at Index.001": ("GeometryNodeFieldAtIndex", (523.64, -91.92), "Frame", (("Index", "Integer Math.003", "Value"), ("Value", "Position", "Position"), )),
            "Frame": ("NodeFrame", (-897.35, 34.98), None, ()),
            "Group Input": ("NodeGroupInput", (-1117.6, -219.3), None, ()),
            "Group Output": ("NodeGroupOutput", (691.26, -172.66), None, (("IsReversed", "Compare", "Result"), )),
            "Index.002": ("GeometryNodeInputIndex", (30.13, -50.26), "Frame", ()),
            "Integer Math.002": ("FunctionNodeIntegerMath", (188.39, -39.01), "Frame", (("Value", "Index.002", "Index"), )),
            "Integer Math.003": ("FunctionNodeIntegerMath", (347.57, -105.43), "Frame", (("Value", "Integer Math.002", "Value"), ("Value#1", "Domain Size.001", "Edge Count"), )),
            "Position": ("GeometryNodeInputPosition", (349.94, -36.26), "Frame", ()),
            "Vector Math": ("ShaderNodeVectorMath", (721.12, -52.32), "Frame", (("Vector", "Position", "Position"), ("Vector#1", "Evaluate at Index.001", "Value"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (920.91, -79.54), "Frame", (("Vector", "Vector Math", "Vector"), ("Vector#1", "Group Input", "Normal"), )),
        }