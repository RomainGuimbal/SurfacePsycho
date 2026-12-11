from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class PROTO1(CustomGeometryGroup):
    _name = "PROTO 1"
    _tree_properties = {"default_group_node_width": 100, "node_tool_idname": "geometry.proto_001", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        y = tree.inputs.float("Y", 0.5, min_value=-10_000.0, max_value=10_000.0)
        geometry_1 = tree.outputs.geometry("Geometry")
        value = tree.outputs.boolean("Value")

        index = g.Index()
        named_attribute = g.NamedAttribute.float("Endpoints")
        sample_index = g.SampleIndex.point.boolean(geometry, named_attribute.o.attribute, index.o.index - 1)
        boolean_math = sample_index.o.value | g.SampleIndex.point.boolean(geometry, named_attribute.o.attribute, index.o.index - 2)
        set_position = g.SetPosition(geometry=geometry, selection=boolean_math, position=g.Position().o.position * (1.0, 0.0, 1.0), offset=g.CombineXYZ(y=y))

        set_position >> geometry_1
        sample_index >> value

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (411.28, -101.21), None, (("Boolean", "Sample Index", "Value"), ("Boolean#1", "Sample Index.001", "Value"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (866.74, -124.79), None, (("Y", "Group Input", "Y"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (1576.88, 31.16), None, (("Geometry", "Set Position", "Geometry"), ("Value", "Sample Index", "Value"), )),
            "Index": ("GeometryNodeInputIndex", (-240.45, -376.67), None, ()),
            "Integer Math": ("FunctionNodeIntegerMath", (-34.19, -295.02), None, (("Value", "Index", "Index"), )),
            "Integer Math.001": ("FunctionNodeIntegerMath", (-46.41, -432.2), None, (("Value", "Index", "Index"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-279.48, -225.62), None, ()),
            "Position": ("GeometryNodeInputPosition", (503.61, 184.52), None, ()),
            "Sample Index": ("GeometryNodeSampleIndex", (96.88, -43.49), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Integer Math", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Sample Index.001": ("GeometryNodeSampleIndex", (204.78, -234.31), None, (("Geometry", "Group Input", "Geometry"), ("Index", "Integer Math.001", "Value"), ("Value", "Named Attribute", "Attribute"), )),
            "Set Position": ("GeometryNodeSetPosition", (1204.36, 107.47), None, (("Geometry", "Group Input", "Geometry"), ("Offset", "Combine XYZ", "Vector"), ("Position", "Vector Math.002", "Vector"), ("Selection", "Boolean Math", "Boolean"), )),
            "Vector Math.002": ("ShaderNodeVectorMath", (692.23, 237.12), None, (("Vector", "Position", "Position"), )),
        }