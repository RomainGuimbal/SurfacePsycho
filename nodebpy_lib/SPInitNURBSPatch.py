from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPSetNURBSAttributes import SPSetNURBSAttributes
from nodebpy_lib.utils.SPLimitDegree import SPLimitDegree
from nodebpy_lib.utils.SPRetrieveGridSize import SPRetrieveGridSize
from nodebpy_lib.utils.attribute_utils.SPInputFromNURBSAttributes import SPInputFromNURBSAttributes


class SPInitNURBSPatch(CustomGeometryGroup):
    _name = "SP - Init NURBS Patch"
    _color_tag = "INPUT"
    _tree_properties = {"default_group_node_width": 170, "node_tool_idname": "geometry.sp_init_nurbs_patch", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        control_geometry = tree.inputs.geometry("Control Geometry", description="Geometry to split into two parts")
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        trim_contour = tree.inputs.boolean("Trim Contour", False, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", True, structure_type="SINGLE", force_non_field=True)
        clamped_v = tree.inputs.boolean("Clamped V", True, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        geom_info = tree.outputs.bundle("Geom Info")
        has_trim = tree.outputs.boolean("Has Trim")
        trim_contour_1 = tree.outputs.geometry("Trim Contour", description="The parts of the geometry in the selection")

        _sp_set_nurbs_attributes = SPSetNURBSAttributes().props(width=287.72)
        separate_geometry = g.SeparateGeometry.point(control_geometry, g.NamedAttribute.boolean("Trim Contour").props(width=173.0).o.attribute)
        with g.Frame():
            domain_size = g.DomainSize(separate_geometry.o.selection).props(hide=True, hide_outputs=["Edge Count", "Face Count", "Face Corner Count"])
            (
                ((domain_size.o.point_count > 0).props(hide=True) & trim_contour).props(hide=True)
                >> has_trim
            )
        sp_retrieve_grid_size = SPRetrieveGridSize(**{"Mesh Grid": separate_geometry.o.inverted}).props(width=198.67)
        combine_bundle = g.CombineBundle()
        combine_bundle.items.geometry(separate_geometry.o.inverted, "Grid")
        combine_bundle.items.integer(degree_u, "Degree U")
        combine_bundle.items.integer(degree_v, "Degree V")
        combine_bundle.items.integer(sp_retrieve_grid_size.o.u_count, "U Count")
        combine_bundle.items.integer(sp_retrieve_grid_size.o.v_count, "V Count")
        combine_bundle.items.boolean(clamped_u, "Clamped U")
        combine_bundle.items.boolean(clamped_v, "Clamped V")
        combine_bundle.items.boolean(cyclic_u, "Cyclic U")
        combine_bundle.items.boolean(cyclic_v, "Cyclic V")
        (
            SPLimitDegree(**{"Geom Info": SPInputFromNURBSAttributes(**{"Geom Info": combine_bundle.o.bundle}).props(width=250.15)}).props(width=203.58)
            >> geom_info
        )

        separate_geometry >> trim_contour_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Boolean Math": ("FunctionNodeBooleanMath", (30.28, -109.7), "Frame", (("Boolean", "Compare", "Result"), ("Boolean#1", "Group Input", "Trim Contour"), )),
            "Combine Bundle.002": ("NodeCombineBundle", (-242.39, -234.91), None, (("Clamped U", "Group Input", "Clamped U"), ("Clamped V", "Group Input", "Clamped V"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), ("Grid", "Separate Geometry", "Inverted"), ("U Count", "Group.002", "U Count"), ("V Count", "Group.002", "V Count"), )),
            "Compare": ("FunctionNodeCompare", (30.28, -71.95), "Frame", (("A", "Domain Size", "Point Count"), )),
            "Domain Size": ("GeometryNodeAttributeDomainSize", (30.28, -34.21), "Frame", (("Geometry", "Separate Geometry", "Selection"), )),
            "Frame": ("NodeFrame", (-398.12, 62.79), None, ()),
            "Group Input": ("NodeGroupInput", (-1124.01, -311.44), None, ()),
            "Group Output": ("NodeGroupOutput", (813.14, -142.85), None, (("Geom Info", "Group.007", "Geom Info"), ("Has Trim", "Boolean Math", "Boolean"), ("Trim Contour", "Separate Geometry", "Selection"), )),
            "Group.002": ("GeometryNodeGroup", (-562.68, -326.08), None, (("Mesh Grid", "Separate Geometry", "Inverted"), )),
            "Group.006": ("GeometryNodeGroup", (44.3, -60.96), None, (("Geom Info", "Combine Bundle.002", "Bundle"), )),
            "Group.007": ("GeometryNodeGroup", (337.73, -21.97), None, (("Geom Info", "Group.006", "Bundle"), )),
            "Group.008": ("GeometryNodeGroup", (-41.07, 324.46), None, ()),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-989.46, -137.72), None, ()),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-750.29, -130.21), None, (("Geometry", "Group Input", "Control Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
        }