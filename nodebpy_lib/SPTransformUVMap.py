from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPTransformUVMap(CustomGeometryGroup):
    _name = "SP - Transform UVMap"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_transform_uvmap", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        location = tree.inputs.vector("Location", (0.0, 0.0), dimensions=2, min_value=-10_000.0, max_value=10_000.0, structure_type="FIELD", subtype="TRANSLATION")
        angle = tree.inputs.float("Angle", 0.0, min_value=-10_000.0, max_value=10_000.0, subtype="ANGLE")
        scale = tree.inputs.vector("Scale", (1.0, 1.0), dimensions=2, min_value=-10_000.0, max_value=10_000.0, subtype="XYZ")
        geometry_1 = tree.outputs.geometry("Geometry")

        rotate_vector = (g.NamedAttribute.vector("UVMap").o.attribute + location).rotate(g.CombineXYZ(z=angle).props(hide=True))
        (
            (geometry >> g.StoreNamedAttribute.corner.vector_2d(name="UVMap", value=rotate_vector * scale)).props(width=140.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-491.95, -20.66), None, (("Z", "Group Input", "Angle"), )),
            "Group Input": ("NodeGroupInput", (-740.06, -47.88), None, ()),
            "Group Output": ("NodeGroupOutput", (289.05, 9.29), None, (("Geometry", "Store Named Attribute", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-704.01, 152.53), None, ()),
            "Rotate Vector": ("FunctionNodeRotateVector", (-283.64, 48.29), None, (("Rotation", "Combine XYZ", "Vector"), ("Vector", "Vector Math.001", "Vector"), )),
            "Store Named Attribute": ("GeometryNodeStoreNamedAttribute", (96.23, 57.96), None, (("Geometry", "Group Input", "Geometry"), ("Value", "Vector Math", "Vector"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-92.54, -63.01), None, (("Vector", "Rotate Vector", "Vector"), ("Vector#1", "Group Input", "Scale"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-495.29, 142.47), None, (("Vector", "Named Attribute", "Attribute"), ("Vector#1", "Group Input", "Location"), )),
        }