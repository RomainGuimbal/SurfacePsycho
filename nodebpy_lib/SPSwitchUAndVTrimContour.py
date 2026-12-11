from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPSwitchUAndVTrimContour(CustomGeometryGroup):
    _name = "SP - Switch U and V Trim Contour"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_switch_u_and_v_trim_contour", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        geometry_1 = tree.outputs.geometry("Geometry")

        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        position = g.Position().o.position
        set_position = (
            separate_geometry
            >> g.SetPosition(position=g.CombineXYZ(x=position.y, y=(1.0 - position.x).props(mute=True)))
        )
        join_geometry = g.JoinGeometry((set_position, separate_geometry.o.inverted))

        join_geometry >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Combine XYZ": ("ShaderNodeCombineXYZ", (442.68, -119.22), None, (("X", "Separate XYZ", "Y"), ("Y", "Math", "Value"), )),
            "Group Input": ("NodeGroupInput", (-340.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (952.84, -41.76), None, (("Geometry", "Join Geometry", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (766.4, -31.4), None, (("Geometry", "Separate Geometry", "Inverted"), ("Geometry", "Set Position", "Geometry"), )),
            "Math": ("ShaderNodeMath", (252.07, -180.41), None, (("Value#1", "Separate XYZ", "X"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-317.8, -171.84), None, ()),
            "Position": ("GeometryNodeInputPosition", (-121.69, -227.2), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-30.69, 83.05), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Separate XYZ": ("ShaderNodeSeparateXYZ", (60.9, -158.17), None, (("Vector", "Position", "Position"), )),
            "Set Position": ("GeometryNodeSetPosition", (591.75, 171.76), None, (("Geometry", "Separate Geometry", "Selection"), ("Position", "Combine XYZ", "Vector"), )),
        }