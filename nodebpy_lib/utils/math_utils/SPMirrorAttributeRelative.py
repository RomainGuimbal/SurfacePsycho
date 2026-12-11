from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPMirrorAttributeRelative(CustomGeometryGroup):
    _name = "SP - Mirror Attribute Relative"
    _color_tag = "VECTOR"
    _tree_properties = {"default_group_node_width": 210, "node_tool_idname": "geometry.sp_mirror_attribute_relative", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        attribute = tree.inputs.vector("Attribute", (0.0, 0.0, 0.0), min_value=-10_000.0, max_value=10_000.0, hide_value=True)
        axis = tree.inputs.menu("Axis", "X", expanded=True, optional_label=True)
        mirror_object = tree.inputs.object("Mirror Object", optional_label=True)
        result = tree.outputs.vector("Result")

        menu_switch = g.MenuSwitch.vector(axis, {"X": (1.0, 0.0, 0.0), "Y": (0.0, 1.0, 0.0), "Z": (0.0, 0.0, 1.0)}).props(label="Axis")
        object_info = g.ObjectInfo(object=mirror_object, transform_space="RELATIVE")
        vector_math = (attribute - object_info.o.location).reflect(menu_switch.o.output.rotate(object_info.o.rotation))
        (vector_math + object_info.o.location).props(hide=True) >> result