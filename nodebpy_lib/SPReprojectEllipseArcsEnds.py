from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPassTrough import SPPassTrough
from nodebpy_lib.SPReprojectEllipseArcsEndsIntern import SPReprojectEllipseArcsEndsIntern


class SPReprojectEllipseArcsEnds(CustomGeometryGroup):
    _name = "SP - Reproject Ellipse Arcs Ends"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_reproject_ellipse_arcs_ends", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        ellipse_arc_cp = tree.inputs.geometry("Ellipse Arc CP")
        geometry = tree.outputs.geometry("Geometry")

        named_attribute = g.NamedAttribute.boolean("Trim Contour")
        sample_index = g.SampleIndex.point.boolean(ellipse_arc_cp, named_attribute.o.exists)
        separate_geometry = g.SeparateGeometry.point(ellipse_arc_cp, named_attribute.o.attribute)
        sp_reproject_ellipse_arcs_ends_intern = SPReprojectEllipseArcsEndsIntern(Mesh=sample_index.o.value.switch.geometry(ellipse_arc_cp, separate_geometry.o.selection)).props(width=300.41)
        switch = sample_index.o.value.switch.geometry(sp_reproject_ellipse_arcs_ends_intern, g.JoinGeometry((separate_geometry.o.inverted, sp_reproject_ellipse_arcs_ends_intern)))
        SPPassTrough(Geom=switch, All=ellipse_arc_cp) >> geometry

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Group": ("GeometryNodeGroup", (2393.12, 534.59), None, (("All", "Group Input", "Ellipse Arc CP"), ("Geom", "Switch.002", "Output"), )),
            "Group Input": ("NodeGroupInput", (665.3, 476.9), None, ()),
            "Group Output": ("NodeGroupOutput", (2567.85, 534.46), None, (("Geometry", "Group", "Geom"), )),
            "Group.001": ("GeometryNodeGroup", (1598.58, 400.01), None, (("Mesh", "Switch", "Output"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1980.71, 326.46), None, (("Geometry", "Group.001", "Prepared Wires"), ("Geometry", "Separate Geometry", "Inverted"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (759.35, 316.59), None, ()),
            "Sample Index": ("GeometryNodeSampleIndex", (1186.73, 650.0), None, (("Geometry", "Group Input", "Ellipse Arc CP"), ("Value", "Named Attribute", "Exists"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (1194.34, 314.17), None, (("Geometry", "Group Input", "Ellipse Arc CP"), ("Selection", "Named Attribute", "Attribute"), )),
            "Switch": ("GeometryNodeSwitch", (1402.43, 437.95), None, (("False", "Group Input", "Ellipse Arc CP"), ("Switch", "Sample Index", "Value"), ("True", "Separate Geometry", "Selection"), )),
            "Switch.002": ("GeometryNodeSwitch", (2190.34, 423.3), None, (("False", "Group.001", "Prepared Wires"), ("Switch", "Sample Index", "Value"), ("True", "Join Geometry", "Geometry"), )),
        }