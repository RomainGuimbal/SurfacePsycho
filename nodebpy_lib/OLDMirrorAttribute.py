from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class OLDMirrorAttribute(CustomGeometryGroup):
    _name = "OLD Mirror Attribute"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.sp_mirror_attribute", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        attribute = tree.inputs.vector("Attribute", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0)
        axis = tree.inputs.integer("Axis", 0, min_value=0, max_value=2)
        mirror_object = tree.inputs.object("Mirror Object")
        result = tree.outputs.vector("Result")

        object_info = g.ObjectInfo(object=mirror_object, transform_space="RELATIVE")
        rotate_vector = g.IndexSwitch.vector(axis, ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))).o.output.rotate(object_info.o.rotation).props(hide=True)
        vector_math = (attribute - object_info.o.location).props(hide=True).reflect(rotate_vector).props(hide=True)
        (vector_math + object_info.o.location).props(hide=True) >> result

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-493.81, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (472.27, 54.56), None, (("Result", "Vector Math.006", "Vector"), )),
            "Index Switch": ("GeometryNodeIndexSwitch", (-288.84, -182.74), None, (("Index", "Group Input", "Axis"), )),
            "Object Info.005": ("GeometryNodeObjectInfo", (-280.65, 48.24), None, (("Object", "Group Input", "Mirror Object"), )),
            "Rotate Vector": ("FunctionNodeRotateVector", (-89.82, -47.05), None, (("Rotation", "Object Info.005", "Rotation"), ("Vector", "Index Switch", "Output"), )),
            "Vector Math": ("ShaderNodeVectorMath", (110.86, 74.2), None, (("Vector", "Vector Math.007", "Vector"), ("Vector#1", "Rotate Vector", "Vector"), )),
            "Vector Math.006": ("ShaderNodeVectorMath", (293.81, 32.6), None, (("Vector", "Vector Math", "Vector"), ("Vector#1", "Object Info.005", "Location"), )),
            "Vector Math.007": ("ShaderNodeVectorMath", (-87.52, 101.03), None, (("Vector", "Group Input", "Attribute"), ("Vector#1", "Object Info.005", "Location"), )),
        }