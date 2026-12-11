from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPRaiseOrLowerCurveDegree import SPRaiseOrLowerCurveDegree


class SPRaiseOrLowerCurveDegreeTool(CustomGeometryGroup):
    _name = "SP - Raise or Lower Curve Degree [Tool]"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 250, "node_tool_idname": "geometry.sp_raise_or_lower_curve_degree", "show_modifier_manage_panel": False, "is_tool": True, "is_mode_edit": True, "is_type_mesh": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        iterations = tree.inputs.integer("Iterations", 0, description="Negative value to lower order and positive to raise", min_value=-10, max_value=10, structure_type="SINGLE", force_non_field=True)
        method = tree.inputs.menu("Method", "Accurate", optional_label=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            SPRaiseOrLowerCurveDegree(Geometry=geometry, Iterations=iterations, Method=method).props(width=291.93)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (531.37, -374.11), None, ()),
            "Group Output": ("NodeGroupOutput", (1044.09, -363.25), None, (("Geometry", "Group.005", "Geometry"), )),
            "Group.005": ("GeometryNodeGroup", (718.69, -355.95), None, (("Geometry", "Group Input", "Geometry"), ("Iterations", "Group Input", "Iterations"), ("Method", "Group Input", "Method"), )),
        }