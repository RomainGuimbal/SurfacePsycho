from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPDirectionSelector import SPDirectionSelector


class SPOffsetPrecisely(CustomGeometryGroup):
    _name = "SP - Offset Precisely"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_offset_precisely", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        method = tree.inputs.menu("Method", "Along Axis", expanded=True, optional_label=True)
        object = tree.inputs.object("Object", description="Optional for along axis method")
        influence_group = tree.inputs.boolean("Influence Group", True, hide_value=True)
        with tree.inputs.panel("Along Axis"):
            direction = tree.inputs.vector("Direction", (0.0, 0.0, 0.5), min_value=-10_000.0, max_value=10_000.0)
            distance = tree.inputs.float("Distance", 0.1, min_value=-10_000.0, max_value=10_000.0, subtype="DISTANCE")
        with tree.inputs.panel("Toward Target"):
            factor = tree.inputs.float("Factor", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_direction_selector = SPDirectionSelector(Method=method, Object=object, Direction=direction, Distance=distance, Factor=factor).props(width=200.0)
        (
            geometry
            >> g.SetPosition(selection=influence_group & ~g.NamedAttribute.float("Trim Contour").o.attribute, offset=sp_direction_selector)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (816.61, -54.96), None, (("Boolean", "Group Input", "Influence Group"), ("Boolean#1", "Boolean Math.001", "Boolean"), )),
            "Boolean Math.001": ("FunctionNodeBooleanMath", (610.37, -211.89), None, (("Boolean", "Named Attribute", "Attribute"), )),
            "Group": ("GeometryNodeGroup", (414.7, 215.91), None, (("Direction", "Group Input", "Direction"), ("Distance", "Group Input", "Distance"), ("Factor", "Group Input", "Factor"), ("Method", "Group Input", "Method"), ("Object", "Group Input", "Object"), )),
            "Group Input": ("NodeGroupInput", (-45.29, 30.64), None, ()),
            "Group Output": ("NodeGroupOutput", (1243.36, -52.24), None, (("Geometry", "Set Position", "Geometry"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (432.13, -209.33), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (1013.01, 16.96), None, (("Geometry", "Group Input", "Geometry"), ("Offset", "Group", "Output"), ("Selection", "Boolean Math", "Boolean"), )),
        }