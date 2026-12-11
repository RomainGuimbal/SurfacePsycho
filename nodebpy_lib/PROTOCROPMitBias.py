from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPCropAndBiasBezierPatch import SPCropAndBiasBezierPatch


class PROTOCROPMitBias(CustomGeometryGroup):
    _name = "PROTO CROP mit bias"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 160, "node_tool_idname": "geometry.proto_crop", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_polygon = tree.inputs.geometry("Control Polygon")
        u = tree.inputs.vector("U", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        v = tree.inputs.vector("V", (1.0, 1.0), dimensions=2, min_value=0.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        bias_u = tree.inputs.vector("Bias U", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        bias_v = tree.inputs.vector("Bias V", (0.0, 0.0), dimensions=2, min_value=-1.0, max_value=1.0, structure_type="SINGLE", subtype="FACTOR", force_non_field=True)
        control_polygon_1 = tree.outputs.geometry("Control Polygon")

        separate_geometry = g.SeparateGeometry.point(control_polygon, g.NamedAttribute.float("Trim Contour").o.attribute)
        sp_crop_and_bias_bezier_patch = SPCropAndBiasBezierPatch(Grid=separate_geometry.o.inverted, **{"Range U": u, "Range V": v, "Bias U": bias_u, "Bias V": bias_v}).props(width=237.07)
        join_geometry = g.JoinGeometry((sp_crop_and_bias_bezier_patch, separate_geometry.o.selection))

        join_geometry >> control_polygon_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group Input": ("NodeGroupInput", (-591.98, 42.56), None, ()),
            "Group Output": ("NodeGroupOutput", (439.79, 122.72), None, (("Control Polygon", "Join Geometry", "Geometry"), )),
            "Group.001": ("GeometryNodeGroup", (-80.69, 48.34), None, (("Bias U", "Group Input", "Bias U"), ("Bias V", "Group Input", "Bias V"), ("Grid", "Separate Geometry", "Inverted"), ("Range U", "Group Input", "U"), ("Range V", "Group Input", "V"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (263.51, 129.98), None, (("Geometry", "Group.001", "Grid"), ("Geometry", "Separate Geometry", "Selection"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (-451.62, 218.08), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-254.54, 191.86), None, (("Geometry", "Group Input", "Control Polygon"), ("Selection", "Named Attribute.001", "Attribute"), )),
        }