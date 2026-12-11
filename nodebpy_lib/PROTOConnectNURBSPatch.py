from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPAutoSelectSideAndSegment import SPAutoSelectSideAndSegment
from nodebpy_lib.SPPrepareAndConnectBezierPatchIntern import SPPrepareAndConnectBezierPatchIntern
from nodebpy_lib.SPPrepareForConnectIntern import SPPrepareForConnectIntern
from nodebpy_lib.utils.MaterialPassThrough import MaterialPassThrough


class PROTOConnectNURBSPatch(CustomGeometryGroup):
    _name = "PROTO Connect NURBS Patch"
    _tree_properties = {"default_group_node_width": 190, "node_tool_idname": "geometry.sp_connect_nurbs_patch", "show_modifier_manage_panel": False, "is_modifier": True}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geometry = tree.inputs.geometry("Geometry")
        target = tree.inputs.object("Target")
        auto = tree.inputs.boolean("Auto", False, structure_type="SINGLE", force_non_field=True)
        target_segment = tree.inputs.integer("Target Segment", 2, min_value=0, max_value=100)
        self_side = tree.inputs.integer("Self Side", 0, min_value=0, max_value=3)
        invert = tree.inputs.boolean("Invert", False, structure_type="SINGLE", force_non_field=True)
        continuity = tree.inputs.menu("Continuity", "G3", description="Level of continuity", expanded=True, optional_label=True)
        tension = tree.inputs.float("Tension", 1.0, min_value=0.0, max_value=5.0, subtype="FACTOR")
        with tree.inputs.panel("Advanced", default_closed=True):
            ignore_trim_contour = tree.inputs.boolean("Ignore Trim Contour", False, structure_type="SINGLE", force_non_field=True)
            keep_free_row = tree.inputs.boolean("Keep Free Row", True)
            influence = tree.inputs.float("Influence", 1.0, description="Vertex group can be used to fade an edge", min_value=0.0, max_value=1.0, subtype="FACTOR")
            portion_end_1 = tree.inputs.float("Portion end 1", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
            portion_end_2 = tree.inputs.float("Portion end 2", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
            prolongate_if_straight = tree.inputs.boolean("Prolongate if Straight", False, structure_type="SINGLE", force_non_field=True)
            offset_parallel = tree.inputs.float("Offset parallel", 1.0, min_value=0.0, max_value=1.0, subtype="FACTOR")
            flip_tangent = tree.inputs.boolean("Flip Tangent", False, structure_type="SINGLE", force_non_field=True)
            angle = tree.inputs.float("Angle", 0.0, structure_type="SINGLE", subtype="ANGLE", force_non_field=True)
        geometry_1 = tree.outputs.geometry("Geometry")

        menu_switch = g.MenuSwitch.integer(continuity, {"G0": 0, "G1": 1, "G2": 2, "G3": 3, "G4": 4})
        object_info = g.ObjectInfo(object=target, transform_space="RELATIVE")
        with g.Frame("Skip if no target"):
            compare = g.Compare(a=object_info.o.scale, b=(0.0, 0.0, 0.0), epsilon=0.00001, operation="EQUAL", data_type="VECTOR", mode="ELEMENT")
        reroute = g.Reroute(input=geometry).props(width=19.0)
        reroute_1 = g.Reroute(input=reroute.o.output).props(width=19.0)
        separate_geometry = g.SeparateGeometry.point(reroute, g.NamedAttribute.float("Trim Contour").o.attribute)
        sp_auto_select_side_and_segment = SPAutoSelectSideAndSegment(Target=object_info.o.geometry, Self=separate_geometry.o.inverted, Auto=auto, **{"Taget Segment Manual": target_segment, "Side Manual": self_side}, Invert=invert).props(width=278.12)
        sp_prepare_for_connect_intern = SPPrepareForConnectIntern(Self=separate_geometry.o.inverted, **{"Target Transform": object_info.o.transform}, Target=object_info.o.geometry, **{"Target Segment": sp_auto_select_side_and_segment.o.target_segment, "Self Side": sp_auto_select_side_and_segment.o.self_segment}, Invert=sp_auto_select_side_and_segment.o.invert, **{"Continuity Level": menu_switch.o.output}, Tension=tension, **{"Ignore Trim Contour": ignore_trim_contour, "Keep a Free Row": keep_free_row}, Influence=influence, **{"Portion end 1": portion_end_1, "Portion end 2": portion_end_2}, Input=prolongate_if_straight, **{"Offset Parallel": offset_parallel, "Flip Tangent": flip_tangent}, Angle=angle, **{"Target Rotation": object_info.o.rotation}).props(width=220.0)
        _sp_prepare_and_connect_bezier_patch_intern = SPPrepareAndConnectBezierPatchIntern(Self=separate_geometry.o.inverted, **{"Self Side": sp_auto_select_side_and_segment.o.self_segment}, Invert=sp_auto_select_side_and_segment.o.invert, **{"Continuity Level": menu_switch.o.output}, Transform=object_info.o.transform, **{"Meshed Target": object_info.o.geometry, "Target Segment": sp_auto_select_side_and_segment.o.target_segment, "Angle Bias": angle}, Tension=tension, **{"Debug Tension": 0.0, "Perpendicular Offset": offset_parallel, "Ignore Trim Contour": ignore_trim_contour, "Keep a Free Row": keep_free_row, "Prolongate If Straight": prolongate_if_straight, "Flip Tangent": flip_tangent, "Continuity Influence": influence}).props(width=331.72)
        material_pass_through = MaterialPassThrough(**{"Geom To paint": g.JoinGeometry((sp_prepare_for_connect_intern, separate_geometry.o.selection)), "Painted Geom": reroute_1}).props(width=248.29)
        compare.o.result.switch.geometry(material_pass_through, reroute_1) >> geometry_1

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Compare": ("FunctionNodeCompare", (30.12, -35.79), "Frame.004", (("A", "Object Info", "Scale"), )),
            "Frame.004": ("NodeFrame", (7508.65, -707.26), None, ()),
            "Group": ("GeometryNodeGroup", (7721.16, 46.51), None, (("Geom To paint", "Join Geometry", "Geometry"), ("Painted Geom", "Reroute", "Output"), )),
            "Group Input.007": ("NodeGroupInput", (6023.18, -271.89), None, ()),
            "Group Output": ("NodeGroupOutput", (8305.64, -479.32), None, (("Geometry", "Switch.006", "Output"), )),
            "Group.001": ("GeometryNodeGroup", (7119.74, -249.36), None, (("Angle", "Group Input.007", "Angle"), ("Continuity Level", "Menu Switch", "Output"), ("Flip Tangent", "Group Input.007", "Flip Tangent"), ("Ignore Trim Contour", "Group Input.007", "Ignore Trim Contour"), ("Influence", "Group Input.007", "Influence"), ("Input", "Group Input.007", "Prolongate if Straight"), ("Invert", "Group.004", "Invert"), ("Keep a Free Row", "Group Input.007", "Keep Free Row"), ("Offset Parallel", "Group Input.007", "Offset parallel"), ("Portion end 1", "Group Input.007", "Portion end 1"), ("Portion end 2", "Group Input.007", "Portion end 2"), ("Self", "Separate Geometry.001", "Inverted"), ("Self Side", "Group.004", "Self Segment"), ("Target", "Object Info", "Geometry"), ("Target Rotation", "Object Info", "Rotation"), ("Target Segment", "Group.004", "Target Segment"), ("Target Transform", "Object Info", "Transform"), ("Tension", "Group Input.007", "Tension"), )),
            "Group.002": ("GeometryNodeGroup", (7115.74, -805.02), None, (("Angle Bias", "Group Input.007", "Angle"), ("Continuity Influence", "Group Input.007", "Influence"), ("Continuity Level", "Menu Switch", "Output"), ("Flip Tangent", "Group Input.007", "Flip Tangent"), ("Ignore Trim Contour", "Group Input.007", "Ignore Trim Contour"), ("Invert", "Group.004", "Invert"), ("Keep a Free Row", "Group Input.007", "Keep Free Row"), ("Meshed Target", "Object Info", "Geometry"), ("Perpendicular Offset", "Group Input.007", "Offset parallel"), ("Prolongate If Straight", "Group Input.007", "Prolongate if Straight"), ("Self", "Separate Geometry.001", "Inverted"), ("Self Side", "Group.004", "Self Segment"), ("Target Segment", "Group.004", "Target Segment"), ("Tension", "Group Input.007", "Tension"), ("Transform", "Object Info", "Transform"), )),
            "Group.004": ("GeometryNodeGroup", (6563.69, -178.43), None, (("Auto", "Group Input.007", "Auto"), ("Invert", "Group Input.007", "Invert"), ("Self", "Separate Geometry.001", "Inverted"), ("Side Manual", "Group Input.007", "Self Side"), ("Taget Segment Manual", "Group Input.007", "Target Segment"), ("Target", "Object Info", "Geometry"), )),
            "Join Geometry": ("GeometryNodeJoinGeometry", (7536.85, 99.09), None, (("Geometry", "Group.001", "Output"), ("Geometry", "Separate Geometry.001", "Selection"), )),
            "Menu Switch": ("GeometryNodeMenuSwitch", (6576.13, -684.69), None, (("Menu", "Group Input.007", "Continuity"), )),
            "Named Attribute.001": ("GeometryNodeInputNamedAttribute", (6187.99, 110.13), None, ()),
            "Object Info": ("GeometryNodeObjectInfo", (6316.88, -128.71), None, (("Object", "Group Input.007", "Target"), )),
            "Reroute": ("NodeReroute", (7649.55, -77.81), None, (("Input", "Reroute.009", "Output"), )),
            "Reroute.009": ("NodeReroute", (6317.87, -74.12), None, (("Input", "Group Input.007", "Geometry"), )),
            "Separate Geometry.001": ("GeometryNodeSeparateGeometry", (6360.02, 99.85), None, (("Geometry", "Reroute.009", "Output"), ("Selection", "Named Attribute.001", "Attribute"), )),
            "Switch.006": ("GeometryNodeSwitch", (8083.1, -484.8), None, (("False", "Group", "Output"), ("Switch", "Compare", "Result"), ("True", "Reroute", "Output"), )),
        }