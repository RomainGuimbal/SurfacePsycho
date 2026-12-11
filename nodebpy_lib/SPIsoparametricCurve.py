from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPIsoparametricCurveIntern import SPIsoparametricCurveIntern


class SPIsoparametricCurve(CustomGeometryGroup):
    _name = "SP - Isoparametric Curve"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_isoparametric_curve", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        _geometry = tree.inputs.geometry("Geometry")
        target_patch = tree.inputs.object("Target Patch", optional_label=True)
        direction = tree.inputs.menu("Direction", "U", expanded=True, optional_label=True)
        parameter = tree.inputs.float("Parameter", 0.5, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            SPIsoparametricCurveIntern(**{"Meshed Patch": g.ObjectInfo(target_patch).o.geometry, "Direction U/V": g.MenuSwitch.boolean(direction, {"U": False, "V": True}).o.output}, Parameter=parameter).props(width=314.44)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (450.19, -280.41), None, ()),
            "Group Output": ("NodeGroupOutput", (1915.5, -321.16), None, (("Geometry", "Group.002", "Output"), )),
            "Group.002": ("GeometryNodeGroup", (1514.16, -270.56), None, (("Direction U/V", "Menu Switch", "Output"), ("Meshed Patch", "Object Info", "Geometry"), ("Parameter", "Group Input", "Parameter"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (1076.89, -193.47), None, (("Menu", "Group Input", "Direction"), )),
            "Object Info": ("GeometryNodeObjectInfo", (1084.09, 34.83), None, (("Object", "Group Input", "Target Patch"), )),
        }