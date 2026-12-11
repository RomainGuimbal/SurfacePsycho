from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPExtrudeCompound import SPExtrudeCompound
from nodebpy_lib.SPFilletCurveOrFlatPatch import SPFilletCurveOrFlatPatch


class SPSlabCompound(CustomGeometryGroup):
    _name = "SP - Slab Compound"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 150, "node_tool_idname": "geometry.sp_slab_compound", "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        offset = tree.inputs.float("Offset", 0.1, min_value=-10_000.0, max_value=10_000.0, structure_type="SINGLE", subtype="DISTANCE", force_non_field=True)
        with tree.inputs.panel("Fillet", default_closed=True):
            fillet = tree.inputs.boolean("Fillet", True, is_panel_toggle=True)
            method = tree.inputs.menu("Method", "Distance (Fast)", optional_label=True)
            fillet_1 = tree.inputs.float("Fillet", 0.1, min_value=0.0, max_value=2.0, subtype="FACTOR")
            continuity_level = tree.inputs.menu("Continuity Level", "G3", expanded=True, optional_label=True)
            tension_offset = tree.inputs.float("Tension Offset", 0.0, min_value=-10_000.0, max_value=10_000.0)
            method_1 = tree.inputs.menu("Method", "Bevel Weight", optional_label=True)
            custom_attribute = tree.inputs.float("Custom Attribute", 1.0, min_value=0.0, max_value=1.0, hide_value=True, subtype="FACTOR")
        geometry_1 = tree.outputs.geometry("Geometry")

        attribute_statistic = g.AttributeStatistic.point.vector(geometry, attribute=g.Position()).props(hide_inputs=["Selection"], hide_outputs=["Median", "Sum", "Min", "Max", "Range", "Standard Deviation", "Variance"])
        transform_geometry = g.TransformGeometry(geometry=geometry, translation=((0.0, 0.0, 0.0) - attribute_statistic.o.mean).props(hide=True), scale=(1.0, 1.0, 0.0)).props(width=140.0)
        transform_geometry_1 = g.TransformGeometry(geometry=transform_geometry, translation=attribute_statistic.o.mean, scale=(1.0, 1.0, 0.0)).props(width=140.0)
        sp_fillet_curve_or_flatpatch = SPFilletCurveOrFlatPatch(Geometry=transform_geometry_1, Fillet=fillet_1, **{"Continuity Level": continuity_level, "Tension Offset": tension_offset, "Custom Attribute": custom_attribute}, _named_links=[("Method", method), ("Method", method_1)]).props(width=185.29)
        (
            SPExtrudeCompound(Geometry=fillet.switch.geometry(transform_geometry_1, sp_fillet_curve_or_flatpatch), **{"Exrude Self": True}, Offset=offset).props(width=185.29)
            >> geometry_1
        )
        _linear_gizmo = g.LinearGizmo(value=(offset,), position=attribute_statistic.o.mean + g.CombineXYZ(z=offset), draw_style="BOX")
        _viewer = g.Viewer()

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (-492.14, 287.59), None, (("Attribute", "Position", "Position"), ("Geometry", "Group Input", "Geometry"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (-424.03, -353.83), None, (("Z", "Group Input", "Offset"), )),
            "Group Input": ("NodeGroupInput", (-715.44, -151.88), None, ()),
            "Group Output": ("NodeGroupOutput", (1280.82, -60.09), None, (("Geometry", "SP - Local to Global.002", "Geometry"), )),
            "Linear Gizmo": ("GeometryNodeGizmoLinear", (4.76, -210.77), None, (("Position", "Vector Math.001", "Vector"), ("Value", "Group Input", "Offset"), )),
            "Position": ("GeometryNodeInputPosition", (-665.64, 199.92), None, ()),
            "SP - Local to Global.001": ("GeometryNodeGroup", (424.87, 102.97), None, (("Continuity Level", "Group Input", "Continuity Level"), ("Custom Attribute", "Group Input", "Custom Attribute"), ("Fillet", "Group Input", "Fillet#1"), ("Geometry", "Transform Geometry.001", "Geometry"), ("Method", "Group Input", "Method"), ("Method#1", "Group Input", "Method#1"), ("Tension Offset", "Group Input", "Tension Offset"), )),
            "SP - Local to Global.002": ("GeometryNodeGroup", (1020.65, -46.12), None, (("Geometry", "Switch", "Output"), ("Offset", "Group Input", "Offset"), )),
            "Switch": ("GeometryNodeSwitch", (700.63, 206.68), None, (("False", "Transform Geometry.001", "Geometry"), ("Switch", "Group Input", "Fillet"), ("True", "SP - Local to Global.001", "Geometry"), )),
            "Transform Geometry": ("GeometryNodeTransform", (-44.44, 231.3), None, (("Geometry", "Group Input", "Geometry"), ("Translation", "Vector Math", "Vector"), )),
            "Transform Geometry.001": ("GeometryNodeTransform", (169.33, 321.17), None, (("Geometry", "Transform Geometry", "Geometry"), ("Translation", "Attribute Statistic", "Mean"), )),
            "Vector Math": ("ShaderNodeVectorMath", (-235.48, 216.69), None, (("Vector#1", "Attribute Statistic", "Mean"), )),
            "Vector Math.001": ("ShaderNodeVectorMath", (-237.77, -327.59), None, (("Vector", "Attribute Statistic", "Mean"), ("Vector#1", "Combine XYZ", "Vector"), )),
            "Viewer": ("GeometryNodeViewer", (861.59, 311.76), None, ()),
        }