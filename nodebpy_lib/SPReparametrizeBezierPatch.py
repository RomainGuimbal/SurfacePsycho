from bpy.types import GeometryNodeTree
from nodebpy import TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPRotateBezierPatchParameter import SPRotateBezierPatchParameter


class SPReparametrizeBezierPatch(CustomGeometryGroup):
    _name = "SP - Reparametrize Bezier Patch"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        range_u = tree.inputs.vector("Range U", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        range_v = tree.inputs.vector("Range V", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        angle = tree.inputs.float("Angle", 0.0, description="Angle to rotate the input vector by", subtype="ANGLE")
        additional_sample_u = tree.inputs.integer("Additional Sample U", 1, min_value=-10, max_value=10)
        additional_sample_v = tree.inputs.integer("Additional Sample V", 1, min_value=-10, max_value=10)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_rotate_bezier_patch_parameter = SPRotateBezierPatchParameter(Geometry=geometry, Angle=angle, **{"Additional Sample U": additional_sample_u, "Additional Sample V": additional_sample_v, "Range U": range_u, "Range V": range_v}).props(width=238.17)
        (
            SPPassTrough(Geom=sp_rotate_bezier_patch_parameter, All=geometry).props(width=160.0)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (501.91, -84.79), None, (("Additional Sample U", "Group Input", "Additional Sample U"), ("Additional Sample V", "Group Input", "Additional Sample V"), ("Angle", "Group Input", "Angle"), ("Geometry", "Group Input", "Geometry"), ("Range U", "Group Input", "Range U"), ("Range V", "Group Input", "Range V"), )),
            "Group Input": ("NodeGroupInput", (222.19, -7.27), None, ()),
            "Group Output": ("NodeGroupOutput", (1202.07, -46.96), None, (("Geometry", "SP - Pass Trough", "Geom"), )),
            "SP - Pass Trough": ("GeometryNodeGroup", (833.69, 49.29), None, (("All", "Group Input", "Geometry"), ("Geom", "Group", "Geometry"), )),
        }