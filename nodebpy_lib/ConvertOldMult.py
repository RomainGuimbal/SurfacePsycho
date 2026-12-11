from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class ConvertOldMult(CustomGeometryGroup):
    _name = "Convert old mult"
    _tree_properties = {"node_tool_idname": "geometry.convert_old_mult", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        math_1 = g.Math.snap(g.NamedAttribute.float("Multiplicity U OLD").o.attribute, 0.1).o.value * 10.0
        math_2 = g.Math.snap(g.NamedAttribute.float("Multiplicity V OLD").o.attribute, 0.1).o.value * 10.0
        (
            ((geometry >> g.StoreNamedAttribute.point.integer(name="Multiplicity U", value=g.FloatToInteger(float=math_1, rounding_mode="FLOOR"))).props(width=140.0) >> g.StoreNamedAttribute.point.integer(name="Multiplicity V", value=g.FloatToInteger(float=math_2, rounding_mode="FLOOR"))).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Float to Integer": ("FunctionNodeFloatToInt", (46.05, -159.38), None, (("Float", "Math.001", "Value"), )),
            "Float to Integer.001": ("FunctionNodeFloatToInt", (38.36, -331.63), None, (("Float", "Math.003", "Value"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (731.88, 23.28), None, (("Geometry", "Store Named Attribute.001", "Geometry"), )),
            "Math": ("ShaderNodeMath", (-313.96, -134.98), None, (("Value", "Named Attribute", "Attribute"), )),
            "Math.001": ("ShaderNodeMath", (-134.23, -138.31), None, (("Value", "Math", "Value"), )),
            "Math.002": ("ShaderNodeMath", (-321.65, -307.23), None, (("Value", "Named Attribute.001", "Attribute"), )),
            "Math.003": ("ShaderNodeMath", (-141.92, -310.56), None, (("Value", "Math.002", "Value"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-543.18, -148.85), None, ()),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-550.87, -321.1), None, ()),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (225.96, 10.33), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Float to Integer", "Integer"), )),
            "Store Named Attribute.001": ("GeometryNodeStoreNamedAttribute", (503.24, 10.47), None, (("Geometry", "Store Named Attribute", "Geometry"), ("Value", "Float to Integer.001", "Integer"), )),
        }