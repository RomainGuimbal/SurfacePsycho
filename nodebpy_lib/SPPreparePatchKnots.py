from bpy.types import GeometryNodeTree
from nodebpy import geometry as g, TreeBuilder
from nodebpy.builder import CustomGeometryGroup
from nodebpy_lib.SPPrepareKnot import SPPrepareKnot


class SPPreparePatchKnots(CustomGeometryGroup):
    _name = "SP - Prepare Patch Knots"
    _color_tag = "CONVERTER"
    _tree_properties = {"default_group_node_width": 180, "node_tool_idname": "geometry.sp_prepare_patch_knots", "show_modifier_manage_panel": False}

    def _build_group(self, tree: TreeBuilder[GeometryNodeTree]) -> None:
        tree.disable_arrange()

        geom_info = tree.inputs.bundle("Geom Info")
        knot_support_u = tree.outputs.geometry("Knot Support U")
        knot_u = tree.outputs.float("Knot U")
        unique_knot_u = tree.outputs.float("Unique Knot U")
        multiplicity_u = tree.outputs.integer("Multiplicity U")
        knot_support_v = tree.outputs.geometry("Knot Support V")
        knot_v = tree.outputs.float("Knot V")
        unique_knot_v = tree.outputs.float("Unique Knot V")
        multiplicity_v = tree.outputs.integer("Multiplicity V")
        min_u = tree.outputs.float("Min U")
        max_u = tree.outputs.float("Max U")
        min_v = tree.outputs.float("Min V")
        max_v = tree.outputs.float("Max V")

        with g.Frame("Does NOT work"):
            menu_switch = g.MenuSwitch.integer(items={"Uniform": 0, "Chord-length": 1, "Centripetal": 2})
        separate_bundle = g.SeparateBundle(geom_info)
        grid = separate_bundle.items.geometry("Grid")
        degree_u = separate_bundle.items.integer("Degree U")
        degree_v = separate_bundle.items.integer("Degree V")
        u_count = separate_bundle.items.integer("U Count")
        v_count = separate_bundle.items.integer("V Count")
        clamped_u = separate_bundle.items.boolean("Clamped U")
        clamped_v = separate_bundle.items.boolean("Clamped V")
        cyclic_u = separate_bundle.items.boolean("Cyclic U")
        cyclic_v = separate_bundle.items.boolean("Cyclic V")
        sp_prepare_knot = SPPrepareKnot(**{"Segment CP": grid.output}, Count=u_count.output, Degree=degree_u.output, Clamped=clamped_u.output, Cyclic=cyclic_u.output, **{"Knot Name": "Knot U", "Multiplicity Name": "Multiplicity U", "Auto Knot Method": menu_switch.o.output}).props(width=275.85)
        sp_prepare_knot_1 = SPPrepareKnot(**{"Segment CP": grid.output}, Count=v_count.output, Degree=degree_v.output, Clamped=clamped_v.output, Cyclic=cyclic_v.output, **{"Knot Name": "Knot V", "Multiplicity Name": "Multiplicity V", "Auto Knot Method": menu_switch.o.output}).props(width=275.85)
        _viewer = g.Viewer()

        sp_prepare_knot >> knot_support_u
        sp_prepare_knot.o.knot >> knot_u
        sp_prepare_knot.o.unique_knot >> unique_knot_u
        sp_prepare_knot.o.multiplicity >> multiplicity_u
        sp_prepare_knot_1 >> knot_support_v
        sp_prepare_knot_1.o.knot >> knot_v
        sp_prepare_knot_1.o.unique_knot >> unique_knot_v
        sp_prepare_knot_1.o.multiplicity >> multiplicity_v
        sp_prepare_knot.o.min_parameter >> min_u
        sp_prepare_knot.o.max_parameter >> max_u
        sp_prepare_knot_1.o.min_parameter >> min_v
        sp_prepare_knot_1.o.max_parameter >> max_v

        # Restore authored node names and positions (matched by tree
        # structure — see TreeBuilder.layout_snapshot).
        tree.layout_snapshot = {
            "Frame.013": ("NodeFrame", (-178.94, 130.27), None, ()),
            "Group Input": ("NodeGroupInput", (-423.17, -434.44), None, ()),
            "Group Output": ("NodeGroupOutput", (780.36, -96.13), None, (("Knot Support U", "Group.006", "Support"), ("Knot Support V", "Group.008", "Support"), ("Knot U", "Group.006", "Knot"), ("Knot V", "Group.008", "Knot"), ("Max U", "Group.006", "Max Parameter"), ("Max V", "Group.008", "Max Parameter"), ("Min U", "Group.006", "Min Parameter"), ("Min V", "Group.008", "Min Parameter"), ("Multiplicity U", "Group.006", "Multiplicity"), ("Multiplicity V", "Group.008", "Multiplicity"), ("Unique Knot U", "Group.006", "Unique Knot"), ("Unique Knot V", "Group.008", "Unique Knot"), )),
            "Group.006": ("GeometryNodeGroup", (265.82, 155.79), None, (("Auto Knot Method", "Menu Switch.002", "Output"), ("Clamped", "Separate Bundle", "Clamped U"), ("Count", "Separate Bundle", "U Count"), ("Cyclic", "Separate Bundle", "Cyclic U"), ("Degree", "Separate Bundle", "Degree U"), ("Segment CP", "Separate Bundle", "Grid"), )),
            "Group.008": ("GeometryNodeGroup", (267.75, -265.35), None, (("Auto Knot Method", "Menu Switch.002", "Output"), ("Clamped", "Separate Bundle", "Clamped V"), ("Count", "Separate Bundle", "V Count"), ("Cyclic", "Separate Bundle", "Cyclic V"), ("Degree", "Separate Bundle", "Degree V"), ("Segment CP", "Separate Bundle", "Grid"), )),
            "Menu Switch.002": ("GeometryNodeMenuSwitch", (30.3, -35.95), "Frame.013", ()),
            "Separate Bundle": ("NodeSeparateBundle", (-244.73, -203.67), None, (("Bundle", "Group Input", "Geom Info"), )),
            "Viewer": ("GeometryNodeViewer", (718.22, -507.72), None, ()),
        }