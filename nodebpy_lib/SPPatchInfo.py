from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize


class SPPatchInfo(CustomGeometryGroup):
    _name = "SP - Patch Info"
    _color_tag = "INPUT"
    _tree_properties = {"node_tool_idname": "geometry.sp_patch_info", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geom = tree.inputs.geometry("Control Geom")
        use_trim_contour = tree.inputs.boolean("Use Trim Contour", True)
        control_grid = tree.outputs.geometry("Control Grid")
        u_count = tree.outputs.integer("U Count")
        v_count = tree.outputs.integer("V Count")
        trim_contour_cp = tree.outputs.geometry("Trim Contour CP")
        has_and_uses_trim_contour = tree.outputs.boolean("Has and Uses Trim Contour")

        separate_geometry = g.SeparateGeometry.point(control_geom, g.NamedAttribute.float("Trim Contour").o.attribute)
        domain_size = g.DomainSize(separate_geometry.o.selection).props(hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
        (
            (use_trim_contour & (domain_size.o.point_count > 0).props(hide=True)).props(hide=True)
            >> has_and_uses_trim_contour
        )
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=226.92)
        transform_geometry = g.TransformGeometry(geometry=separate_geometry.o.selection, scale=(1.0, 1.0, 0.0)).props(width=136.81, hide=True)

        separate_geometry.o.inverted >> control_grid
        sp_retrieve_grid_size >> u_count
        sp_retrieve_grid_size.o.v_count >> v_count
        transform_geometry >> trim_contour_cp

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math.001": ("FunctionNodeBooleanMath", (11.45, 8.11), None, (("Boolean", "Group Input", "Use Trim Contour"), ("Boolean#1", "Compare.004", "Result"), )),
            "Compare.004": ("FunctionNodeCompare", (9.58, -37.27), None, (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (5.38, -93.3), None, (("Geometry", "Separate Geometry", "Selection"), )),
            "Group Input": ("NodeGroupInput", (-435.0, 0.0), None, ()),
            "Group Output": ("NodeGroupOutput", (645.79, -81.18), None, (("Control Grid", "Separate Geometry", "Inverted"), ("Has and Uses Trim Contour", "Boolean Math.001", "Boolean"), ("Trim Contour CP", "Transform Geometry.002", "Geometry"), ("U Count", "Group.001", "U Count"), ("V Count", "Group.001", "V Count"), )),
            "Group.001": ("GeometryNodeGroup", (287.87, 34.62), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-255.67, -239.57), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (2.4, -224.67), None, (("Geometry", "Group Input", "Control Geom"), ("Selection", "Named Attribute", "Attribute"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (384.0, -258.35), None, (("Geometry", "Separate Geometry", "Selection"), )),
        }