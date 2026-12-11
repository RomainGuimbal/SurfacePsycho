from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInterpolateContour import SPInterpolateContour


class SPInterpolateCurveOrFlatPatch(CustomGeometryGroup):
    _name = "SP - Interpolate Curve or FlatPatch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 230, "node_tool_idname": "geometry.sp_interpolate_curve_or_flatpatch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        parametrization = tree.inputs.menu("Parametrization", "Uniform", optional_label=True)
        overwrite_knot = tree.inputs.boolean("Overwrite Knot", True, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        (
            SPInterpolateContour(**{"Contour Control Points": geometry}, Parametrization=parametrization, **{"Overwrite Knot": overwrite_knot}).props(width=257.42)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (783.32, -631.72), None, ()),
            "Group Output": ("NodeGroupOutput", (1288.01, -604.77), None, (("Geometry", "SP - Interpolate Wire.002", "Sampled Contour"), )),
            "SP - Interpolate Wire.002": ("GeometryNodeGroup", (991.0, -600.01), None, (("Contour Control Points", "Group Input", "Geometry"), ("Overwrite Knot", "Group Input", "Overwrite Knot"), ("Parametrization", "Group Input", "Parametrization"), )),
        }