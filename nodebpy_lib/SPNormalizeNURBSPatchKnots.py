from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPInitNURBSPatch import SPInitNURBSPatch
from nodebpy_lib.SPPreparePatchKnots import SPPreparePatchKnots
from nodebpy_lib.utils.attribute_utils.SPStoreSegmentKnot import SPStoreSegmentKnot


class SPNormalizeNURBSPatchKnots(CustomGeometryGroup):
    _name = "SP - Normalize NURBS Patch Knots"
    _color_tag = "GEOMETRY"
    _tree_properties = {"default_group_node_width": 220, "node_tool_idname": "geometry.sp_normalize_nurbs_patch_knots", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        degree_u = tree.inputs.integer("Degree U", 0, structure_type="SINGLE", force_non_field=True)
        degree_v = tree.inputs.integer("Degree V", 0, structure_type="SINGLE", force_non_field=True)
        clamped_u = tree.inputs.boolean("Clamped U", True, structure_type="SINGLE", force_non_field=True)
        clamped_v = tree.inputs.boolean("Clamped V", True, structure_type="SINGLE", force_non_field=True)
        cyclic_u = tree.inputs.boolean("Cyclic U", False, structure_type="SINGLE", force_non_field=True)
        cyclic_v = tree.inputs.boolean("Cyclic V", False, structure_type="SINGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        sp_init_nurbs_patch = SPInitNURBSPatch(**{"Control Geometry": geometry, "Degree U": degree_u, "Degree V": degree_v, "Trim Contour": True, "Clamped U": clamped_u, "Clamped V": clamped_v, "Cyclic U": cyclic_u, "Cyclic V": cyclic_v}).props(width=208.8)
        sp_prepare_patch_knots = SPPreparePatchKnots(**{"Geom Info": sp_init_nurbs_patch.o.geom_info}).props(width=222.8)
        with g.Frame("Knot range"):
            attribute_statistic = g.AttributeStatistic.point.float(sp_prepare_patch_knots.o.knot_support_u, attribute=sp_prepare_patch_knots.o.unique_knot_u)
            attribute_statistic_1 = g.AttributeStatistic.point.float(sp_prepare_patch_knots.o.knot_support_v, attribute=sp_prepare_patch_knots.o.unique_knot_v)
            math_1 = 1.0 / (attribute_statistic.o.max - attribute_statistic.o.min)
            math_2 = 1.0 / (attribute_statistic_1.o.max - attribute_statistic_1.o.min)
            combine_xyz = g.CombineXYZ(x=math_1, y=math_2)
            combine_xyz_1 = g.CombineXYZ(x=0.0 - attribute_statistic.o.min, y=0.0 - attribute_statistic_1.o.min)
        with g.Frame():
            math_3 = math_1 * (sp_prepare_patch_knots.o.unique_knot_u - attribute_statistic.o.min)
            math_4 = math_2 * (sp_prepare_patch_knots.o.unique_knot_v - attribute_statistic_1.o.min)
        _reroute = g.Reroute().props(label="TODO Circle to ellipse", width=19.0)
        separate_geometry = g.SeparateGeometry.point(geometry, g.NamedAttribute.boolean("Trim Contour").o.attribute)
        reroute_1 = g.Reroute(input=separate_geometry.o.selection).props(width=19.0)
        with g.Frame():
            transform_geometry = ((reroute_1 >> g.TransformGeometry(translation=combine_xyz_1)).props(width=140.0) >> g.TransformGeometry(scale=combine_xyz)).props(width=140.0)
        join_geometry = g.JoinGeometry((g.Reroute(input=separate_geometry.o.inverted).props(width=19.0), transform_geometry))
        sp_store_segment_knot = SPStoreSegmentKnot(**{"Segment CP": join_geometry, "Knot support": sp_prepare_patch_knots.o.knot_support_u, "Unique Knot": math_3}, Multiplicity=sp_prepare_patch_knots.o.multiplicity_u, **{"Knot Name": "Knot U", "Multiplicity Name": "Multiplicity U"}).props(width=286.33)
        (
            SPStoreSegmentKnot(**{"Segment CP": sp_store_segment_knot, "Knot support": sp_prepare_patch_knots.o.knot_support_v, "Unique Knot": math_4}, Multiplicity=sp_prepare_patch_knots.o.multiplicity_v, **{"Knot Name": "Knot V", "Multiplicity Name": "Multiplicity V"}).props(width=286.33)
            >> geometry_1
        )

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Attribute Statistic": ("GeometryNodeAttributeStatistic", (32.89, -39.73), "Frame", (("Attribute", "Group.005", "Unique Knot U"), ("Geometry", "Group.005", "Knot Support U"), )),
            "Attribute Statistic.001": ("GeometryNodeAttributeStatistic", (30.18, -398.46), "Frame", (("Attribute", "Group.005", "Unique Knot V"), ("Geometry", "Group.005", "Knot Support V"), )),
            "Combine XYZ": ("ShaderNodeCombineXYZ", (765.74, -238.66), "Frame", (("X", "Math", "Value"), ("Y", "Math.004", "Value"), )),
            "Combine XYZ.001": ("ShaderNodeCombineXYZ", (780.12, -80.43), "Frame", (("X", "Math.002", "Value"), ("Y", "Math.006", "Value"), )),
            "Frame": ("NodeFrame", (-428.82, -626.79), None, ()),
            "Frame.001": ("NodeFrame", (148.24, 54.0), None, ()),
            "Frame.002": ("NodeFrame", (632.65, -500.29), None, ()),
            "Group Input": ("NodeGroupInput", (-1729.5, -171.47), None, ()),
            "Group Output": ("NodeGroupOutput", (1931.7, -205.27), None, (("Geometry", "SP - Store Segment Knot.001", "Segment CP"), )),
            "Group.005": ("GeometryNodeGroup", (-1016.38, -18.09), None, (("Geom Info", "Group.009", "Geom Info"), )),
            "Group.009": ("GeometryNodeGroup", (-1342.21, 12.97), None, (("Clamped U", "Group Input", "Clamped U"), ("Clamped V", "Group Input", "Clamped V"), ("Control Geometry", "Group Input", "Geometry"), ("Cyclic U", "Group Input", "Cyclic U"), ("Cyclic V", "Group Input", "Cyclic V"), ("Degree U", "Group Input", "Degree U"), ("Degree V", "Group Input", "Degree V"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (1049.88, -419.38), None, (("Geometry", "Reroute.002", "Output"), ("Geometry", "Transform Geometry.002", "Geometry"), )),
            "Math": ("ShaderNodeMath", (398.0, -180.96), "Frame", (("Value#1", "Math.001", "Value"), )),
            "Math.001": ("ShaderNodeMath", (244.25, -204.12), "Frame", (("Value", "Attribute Statistic", "Max"), ("Value#1", "Attribute Statistic", "Min"), )),
            "Math.002": ("ShaderNodeMath", (248.47, -36.11), "Frame", (("Value#1", "Attribute Statistic", "Min"), )),
            "Math.003": ("ShaderNodeMath", (302.24, -30.09), "Frame.001", (("Value", "Math", "Value"), ("Value#1", "Math.008", "Value"), )),
            "Math.004": ("ShaderNodeMath", (421.1, -417.59), "Frame", (("Value#1", "Math.005", "Value"), )),
            "Math.005": ("ShaderNodeMath", (241.54, -562.85), "Frame", (("Value", "Attribute Statistic.001", "Max"), ("Value#1", "Attribute Statistic.001", "Min"), )),
            "Math.006": ("ShaderNodeMath", (245.76, -394.84), "Frame", (("Value#1", "Attribute Statistic.001", "Min"), )),
            "Math.007": ("ShaderNodeMath", (300.7, -216.42), "Frame.001", (("Value", "Math.004", "Value"), ("Value#1", "Math.009", "Value"), )),
            "Math.008": ("ShaderNodeMath", (39.86, -89.55), "Frame.001", (("Value", "Group.005", "Unique Knot U"), ("Value#1", "Attribute Statistic", "Min"), )),
            "Math.009": ("ShaderNodeMath", (30.09, -251.72), "Frame.001", (("Value", "Group.005", "Unique Knot V"), ("Value#1", "Attribute Statistic.001", "Min"), )),
            "Named Attribute": ("GeometryNodeInputNamedAttribute", (-1589.73, -588.46), None, ()),
            "Reroute": ("NodeReroute", (-1062.03, -464.28), None, (("Input", "Separate Geometry", "Selection"), )),
            "Reroute.001": ("NodeReroute", (1476.46, -572.57), None, ()),
            "Reroute.002": ("NodeReroute", (-1062.03, -442.36), None, (("Input", "Separate Geometry", "Inverted"), )),
            "SP - Store Segment Knot": ("GeometryNodeGroup", (1390.61, 147.87), None, (("Knot support", "Group.005", "Knot Support U"), ("Multiplicity", "Group.005", "Multiplicity U"), ("Segment CP", "Join Geometry", "Geometry"), ("Unique Knot", "Math.003", "Value"), )),
            "SP - Store Segment Knot.001": ("GeometryNodeGroup", (1388.67, -110.03), None, (("Knot support", "Group.005", "Knot Support V"), ("Multiplicity", "Group.005", "Multiplicity V"), ("Segment CP", "SP - Store Segment Knot", "Segment CP"), ("Unique Knot", "Math.007", "Value"), )),
            "Separate Geometry": ("GeometryNodeSeparateGeometry", (-1335.42, -418.33), None, (("Geometry", "Group Input", "Geometry"), ("Selection", "Named Attribute", "Attribute"), )),
            "Transform Geometry": ("GeometryNodeTransform", (29.99, -30.16), "Frame.002", (("Geometry", "Reroute", "Output"), ("Translation", "Combine XYZ.001", "Vector"), )),
            "Transform Geometry.002": ("GeometryNodeTransform", (190.03, -40.08), "Frame.002", (("Geometry", "Transform Geometry", "Geometry"), ("Scale", "Combine XYZ", "Vector"), )),
        }