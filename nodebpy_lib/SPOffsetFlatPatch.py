from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup


class SPOffsetFlatPatch(CustomGeometryGroup):
    _name = "SP - Offset Flat patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_offset_flat_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        offset = tree.inputs.integer("Offset", 0, min_value=0, max_value=3)
        geometry_1 = tree.outputs.geometry("Geometry")

        evaluate_at_index = g.Position().o.position.point.at(g.Math(value=g.Index(), value_001=offset).o.value % g.DomainSize(geometry).o.point_count)
        set_position = (
            g.MeshToCurve(geometry)
            >> g.CurveToMesh()
            >> g.SetPosition(position=evaluate_at_index)
        )
        with g.Frame("skip"):
            (
                g.Compare.integer.equal(offset, 0).o.result.switch.geometry(set_position, geometry)
                >> geometry_1
            )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (29.96, -35.95), "Frame", (("A", "Group Input", "Offset"), )),
            "Curve to Mesh": ("GeometryNodeCurveToMesh", (-206.17, 49.24), None, (("Curve", "Mesh to Curve", "Curve"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (-544.05, -287.44), None, (("Geometry", "Group Input", "Geometry"), )),
            "Evaluate at Index": ("GeometryNodeFieldAtIndex", (-183.12, -88.7), None, (("Index", "Math.001", "Value"), ("Value", "Position", "Position"), )),
            "Frame": ("NodeFrame", (-31.24, 275.86), None, ()),
            "Group Input": ("NodeGroupInput", (-908.44, 75.89), None, ()),
            "Group Output": ("NodeGroupOutput", (362.12, 21.36), None, (("Geometry", "Switch", "Output"), )),
            "Index": ("GeometryNodeInputIndex", (-720.0, -138.32), None, ()),
            "Math": ("ShaderNodeMath", (-546.23, -89.77), None, (("Value", "Index", "Index"), ("Value#1", "Group Input", "Offset"), )),
            "Math.001": ("ShaderNodeMath", (-360.42, -129.99), None, (("Value", "Math", "Value"), ("Value#1", "Domain Size", "Point Count"), )),
            "Mesh to Curve": ("GeometryNodeMeshToCurve", (-372.23, 34.07), None, (("Mesh", "Group Input", "Geometry"), )),
            "Position": ("GeometryNodeInputPosition", (-361.28, -288.62), None, ()),
            "Set Position": ("GeometryNodeSetPosition", (31.88, 3.52), None, (("Geometry", "Curve to Mesh", "Mesh"), ("Position", "Evaluate at Index", "Value"), )),
            "Switch": ("GeometryNodeSwitch", (213.7, -82.48), "Frame", (("False", "Set Position", "Geometry"), ("Switch", "Compare", "Result"), ("True", "Group Input", "Geometry"), )),
        }