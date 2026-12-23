from pathlib import Path

import bpy
import numpy as np
from bpy.types import Operator  # type: ignore
from packaging.version import Version

from .asset_append import append_node_group, append_node_groups_by_name
from .asset_list import ASSET_NODE_GROUPS
from .enums import VERSION_STR, MesherName, SP_obj_type
from .modifier_utils import (
    add_modifier_asset,
    get_modifier_value,
    get_modifier_values,
    move_modifier_above_mesher,
    set_modifier_values,
)
from .resources import get_assets_file
from .utils import has_contour, remove_suffix, sp_type_of_object
from .version_utils import (
    get_node_version,
    is_current_version,
    replace_all_instances_of_node_group_by_name,
    replace_node_group,
    set_nodes_version,
)

#####################
## VERSIONING DATA ##
#####################

# Old nodes names
OLD_TO_NEW_NODE_MAPPING = {
    "SP - Trim 4 Sides": "SP - Crop or Extend Patch",
    "SP - AOP Trim 4 sides": "SP - Crop or Extend Patch",
    "SP - Any Order Patch Meshing": "SP - Bezier Patch Meshing",
    "SP - Continuities Curve": "SP - Connect Curve",
    "SP - Trim Range Any Order Curve": "SP - Crop or Extend Curve",
    "SP - AOP Continuities": "SP - Connect Bezier Patch",
    "SP - Fillet Flat Patch": "SP - Fillet Curve or FlatPatch",
    "SP - Raise or Lower Curve Order": "SP - Raise or Lower Curve Degree",
    "SP - Extrude FlatPatch": "SP - Extrude Compound",
    "SP - Plot Distance Between Curves": "SP - Distance Between Curves",
    "SP - Bezier Curve Any Order": "SP - Curve Meshing",
    "SP - AOP Continuities with Flat Patch": "SP - Connect Bezier Patch",
    "SP - Blend Flat Patches": "SP - Blend Surfaces",
    # TODO FILL
}

# Reversed mapping
NEW_TO_OLD_NODE_MAPPING: dict[str, list[str]] = {}
for k, v in OLD_TO_NEW_NODE_MAPPING.items():
    NEW_TO_OLD_NODE_MAPPING[v] = NEW_TO_OLD_NODE_MAPPING.get(v, []) + [k]

ALL_SP_ASSET_NODE_GROUPS_EVER = ASSET_NODE_GROUPS | set(OLD_TO_NEW_NODE_MAPPING.keys())

#####################
## VERSIONING CODE ##
#####################


def get_outdated_node_groups():
    # technically, if you are using an old version, this is not "outdated" but "unmatching current"
    outdated_node_groups = [
        ng for ng in bpy.data.node_groups if not is_current_version(ng)
    ]
    return outdated_node_groups


def classify_strings_by_prefix(strings):
    import re

    strings.sort()
    object_dict = {}
    for string in strings:
        # Use regex to extract the common prefix
        match = re.match(r"(\D+)(\d*)", string)
        if match:
            prefix = match.group(1)
            if prefix not in object_dict:
                object_dict[prefix] = [string]
            else:
                object_dict[prefix].append(string)
    return object_dict


def highest_suffix_of_each_object_name(names):
    classified_objects = classify_strings_by_prefix(names)
    last_string = []
    for value in classified_objects.values():
        if value:
            last_string += [value[-1]]
    return last_string


def update_node_group(name):
    """
    At bpy.data level. Replaces all instances
    """
    base_name = remove_suffix(name)

    # check if name is outdated
    new_name = OLD_TO_NEW_NODE_MAPPING.get(base_name, base_name)

    # Get latest version if it exists
    latest_node = None
    for ng in bpy.data.node_groups:
        # assumes latest version never has suffix
        if (
            ng.type == "GEOMETRY"
            and ng.name == new_name
            and ng.name in ASSET_NODE_GROUPS
            and is_current_version(ng)
            and Path(ng.library.filepath).resolve() == get_assets_file().resolve()
        ):
            latest_node = ng
            break

    # Make a unique id for each current node group
    snapshot = [
        (ng.name, ng.library)
        for ng in bpy.data.node_groups
        if ng.type == "GEOMETRY" and ng.name in ALL_SP_ASSET_NODE_GROUPS_EVER
    ]

    # update all non-latest versions
    replaced = 0
    for n, lib in snapshot:
        ng = bpy.data.node_groups.get(n, lib)
        ng_name = remove_suffix(ng.name)
        if (
            ng.type == "GEOMETRY"
            and ng_name == base_name
            and ng != latest_node
            and (ng_name in ASSET_NODE_GROUPS or ng_name in OLD_TO_NEW_NODE_MAPPING)
        ):
            if latest_node is None:
                latest_node = append_node_group(new_name)
            replace_node_group(ng, latest_node)
            bpy.data.node_groups.remove(ng)
            replaced += 1

    for ob in bpy.data.objects:
        for mod in ob.modifiers:
            if mod.type == "NODES" and mod.node_group == latest_node:
                mod.node_group.interface_update(bpy.context)

    return replaced


def swap_modifier_node_group(modifier, new_nodes: dict[str, bpy.types.NodeGroup]):
    name = remove_suffix(modifier.node_group.name)
    if name in OLD_TO_NEW_NODE_MAPPING:
        name = OLD_TO_NEW_NODE_MAPPING[name]

    if name not in new_nodes or is_current_version(modifier.node_group):
        return

    modifier.node_group = new_nodes[name]
    modifier.node_group.interface_update(bpy.context)


def update_all_node_groups(force=False):
    # get latest version nodes if they exist
    latest_nodes = {}
    # assumes latest version never has suffix
    file_ng_names = {ng.name for ng in bpy.data.node_groups if ng.type == "GEOMETRY"}
    all_sp_ng_names = set(ASSET_NODE_GROUPS)
    to_treat_names = file_ng_names.intersection(all_sp_ng_names)

    for ng_name in to_treat_names:
        ng = bpy.data.node_groups[ng_name]
        if (
            is_current_version(ng)
            and ng.library
            and Path(ng.library.filepath).resolve() == get_assets_file().resolve()
        ):
            if force:
                bpy.data.node_groups[ng_name].make_local()
            else:
                latest_nodes[ng_name] = ng

    # Make a unique id for each current node group
    snapshot = [
        (ng.name, ng.library)
        for ng in bpy.data.node_groups
        if ng.type == "GEOMETRY" and ng.name in ALL_SP_ASSET_NODE_GROUPS_EVER
    ]

    # update all non-latest versions
    replaced = 0
    for n, lib in snapshot:
        ng = bpy.data.node_groups.get(n, lib)
        name = remove_suffix(ng.name)

        # Old with same name
        if name in ASSET_NODE_GROUPS and ng not in latest_nodes.values():
            if name not in latest_nodes:
                latest_nodes[name] = append_node_group(name, force=True)
            ng.make_local()
            replace_node_group(ng, latest_nodes[name])
            bpy.data.node_groups.remove(ng)
            replaced += 1

        # Old with different name
        elif name in OLD_TO_NEW_NODE_MAPPING:
            new_name = OLD_TO_NEW_NODE_MAPPING[name]
            if new_name not in latest_nodes:
                latest_nodes[new_name] = append_node_group(new_name, force=True)
            ng.make_local()
            replace_node_group(ng, latest_nodes[new_name])
            bpy.data.node_groups.remove(ng)
            replaced += 1

    # Interface update
    for ob in bpy.data.objects:
        for mod in ob.modifiers:
            if mod.type == "NODES" and mod.node_group in latest_nodes.values():
                mod.node_group.interface_update(bpy.context)

    return replaced


def get_node_names_all_versions(curr_name):
    list = [curr_name]
    list.extend(NEW_TO_OLD_NODE_MAPPING.get(curr_name, []))
    return list


def sp_type_of_outdated_objects(o):
    type = sp_type_of_object(o)
    if type is SP_obj_type.INVALID:
        for m in reversed(o.modifiers):
            if m.type == "NODES" and m.node_group and m.show_viewport:
                name = remove_suffix(m.node_group.name)
                # endswith is not very clean but ok
                if name.endswith("Meshing") and name in OLD_TO_NEW_NODE_MAPPING:
                    type = SP_obj_type[MesherName(OLD_TO_NEW_NODE_MAPPING[name]).name]
                    break
    return type


#####################
#     SCENARIOS     #
#####################
def update_scenario_deprecate_contour_fit(m, object, version):
    set_modifier_values(m, {"Scaling Method": "UV"})
    if version < Version("0.10.0") and has_contour(object):
        conv_mod = add_modifier_asset(
            object,
            "SP - Convert Contour",
            {"Conversion": "Fit to UV"},
            pin=False,
            append=True,
        )
        move_modifier_above_mesher(object, conv_mod)


def update_scenario_replace_fillet_factor_2(mod):
    """
    Old fillets with fast method where 2 times 2 short with straight edges.
    """
    fillet_method = get_modifier_value(mod, "Method")
    if fillet_method == "Distance (Fast)" or fillet_method == "Distance":
        current_fillet, current_tension = get_modifier_values(
            mod, {"Fillet", "Tension Offset"}
        )
        set_modifier_values(
            mod, {"Fillet": current_fillet / 2, "Tension Offset": current_tension / 2}
        )


def update_scenario_curve_preserve_combs_display(mod, version, new_nodes):
    if version < Version("0.9.0") and get_modifier_value(mod, "Enable"):
        swap_modifier_node_group(mod, new_nodes)
        set_modifier_values(mod, {"Combs": True})


def upgrade_vertex_group_endpoints(obj):
    vg = obj.vertex_groups["Endpoints"]
    indices = [
        v.index
        for v in obj.data.vertices
        if any(g.group == vg.index and g.weight > 0.6 for g in v.groups)
    ]
    obj.vertex_groups.remove(vg)
    att = obj.data.attributes.new(name="Endpoints", type="BOOLEAN", domain="POINT")
    values = np.full(len(obj.data.vertices), False, dtype=bool)
    for i in indices:
        values[i] = True
    att.data.foreach_set("value", values)


def update_scenario_switch_resolutions(mod, version):
    if version < Version("0.9.0"):
        u = get_modifier_value(mod, "Resolution U")
        v = get_modifier_value(mod, "Resolution V")
        set_modifier_values(mod, {"Resolution U": v, "Resolution V": u})


def update_scenario_loft(mod, version, new_nodes):
    tree = mod.node_group.interface.items_tree

    # Fix typo "Choral" instead of "Chordal"
    if version > Version("0.9.0"):
        method = get_modifier_value(mod, "Method")

    # Because of a mistake, "Segment" is the name of 2 different sockets in 0.9 loft
    seg_sockets_count = sum([item.name.startswith("Segment") for item in tree])
    has_correct_sockets = seg_sockets_count > 1

    # Double check for forgotten reason
    if not has_correct_sockets:
        try:
            segment = get_modifier_value(mod, "Segment")
        except ValueError:
            has_correct_sockets = True

    swap_modifier_node_group(mod, new_nodes)
    if not has_correct_sockets:
        new_tree = mod.node_group.interface.items_tree
        for item in new_tree:
            if item.name.startswith("Segment") and isinstance(
                item, bpy.types.NodeTreeInterfaceSocketInt
            ):
                getattr(mod.properties.inputs, item.identifier).value = segment

    if version > Version("0.9.0") and method == "Choral":
        set_modifier_values(mod, {"Method": "Chordal"})


def update_scenario_connect_bezier_patch(mod, version, new_nodes):
    if version < Version("0.9.0"):  # cannot know :(
        param_dict = {}

        is_flat = mod.node_group.name.endswith("Flat Patch")

        # Side shift
        side_map = {0: 2, 1: 3, 2: 0, 3: 1}
        if not is_flat:
            try:
                param_dict["Target Segment"] = side_map[
                    get_modifier_value(mod, "Target Side") % 4
                ]
            except ValueError:
                param_dict["Target Segment"] = side_map[
                    get_modifier_value(mod, "Target Segment") % 4
                ]
        # param_dict["Self Side"] = side_map[get_modifier_value(mod, "Side")] # apparently not needed

        # Continuity checkboxes
        try:
            g1, g2, g3, g4 = get_modifier_values(mod, {"G1", "G2", "G3", "G4"})
            continuity = (
                "G4" if g4 else "G3" if g3 else "G2" if g2 else "G1" if g1 else "G0"
            )
            param_dict["Continuity"] = continuity
        except ValueError:
            pass

        # Target reasign
        if is_flat:
            param_dict["Target"] = get_modifier_value(mod, "Flat Patch Target")

        swap_modifier_node_group(mod, new_nodes)
        set_modifier_values(mod, param_dict)
        return
    swap_modifier_node_group(mod, new_nodes)


def common_to_all_non_plane_surfaces(m, name, mesher_names, obj, version):
    if name in mesher_names:
        update_scenario_deprecate_contour_fit(m, obj, version)
        update_scenario_switch_resolutions(m, version)


# TODO ?
# - def update_scenario_patch_combs_to_isoparams(mod)(also do the operator for fast isoparam)
# - def update_scenario_remove_standalone_modifier_combs(["SP - Combs Any Order Curve", "SP - Combs"])
# - flip face if blend surface


def update_object(obj, new_nodes):
    """
    Apply every update scenario to the object
    """
    type = sp_type_of_outdated_objects(obj)
    if type is SP_obj_type.INVALID:
        print(f"{obj.name} is not a SurfacePsycho object")
        return

    if "Endpoints" in obj.vertex_groups:
        upgrade_vertex_group_endpoints(obj)

    mesher_names = get_node_names_all_versions(str(type.mesher_name))

    # Declare before loop for performances
    fillet_names = get_node_names_all_versions("SP - Fillet Curve or FlatPatch")
    loft_names = get_node_names_all_versions("SP - Loft")
    connect_bezier_names = get_node_names_all_versions("SP - Connect Bezier Patch")

    # To ckeck : what happen on non SP modifiers (but sp object)
    for m in obj.modifiers:
        if m.type == "NODES" and m.node_group:
            name = remove_suffix(m.node_group.name)
            version = get_node_version(m.node_group)
            match type:
                case SP_obj_type.PLANE:
                    if name in fillet_names:
                        update_scenario_replace_fillet_factor_2(m)
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.CYLINDER:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.CONE:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.SPHERE:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.TORUS:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.BEZIER_SURFACE:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    if name in connect_bezier_names:
                        update_scenario_connect_bezier_patch(m, version, new_nodes)
                    elif name in loft_names:
                        update_scenario_loft(m, version, new_nodes)
                    else:
                        swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.BSPLINE_SURFACE:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.SURFACE_OF_REVOLUTION:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.SURFACE_OF_EXTRUSION:
                    common_to_all_non_plane_surfaces(
                        m, name, mesher_names, obj, version
                    )
                    swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.CURVE:
                    if name in mesher_names:
                        update_scenario_curve_preserve_combs_display(
                            m, version, new_nodes
                        )
                    else:  # To skip update modifier which has to be inside the scenario
                        if name in fillet_names:
                            update_scenario_replace_fillet_factor_2(m)
                        swap_modifier_node_group(m, new_nodes)
                case SP_obj_type.COMPOUND:
                    swap_modifier_node_group(m, new_nodes)


#####################
#     OPERATORS     #
#####################


class SP_OT_report_outdated_nodes(Operator):
    bl_idname = "object.sp_report_outdated_nodes"
    bl_label = "SP - Report Outdated Nodes"
    bl_description = "Report outdated nodes in the console"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        outdated = get_outdated_node_groups()
        if len(outdated) > 0:
            self.report(
                {"INFO"},
                f"{len(outdated)} node groups outdated. Check the console to see which ones",
            )

            print("Outdated node groups found:")
            for out in outdated:
                print(f"- {out.name} (version: {get_node_version(out)})")
            print(f"Current version: {VERSION_STR}")
        else:
            self.report({"INFO"}, "All node groups are up to date")
        return {"FINISHED"}


class SP_OT_set_all_nodes_version(Operator):
    bl_idname = "object.sp_set_all_nodes_version"
    bl_label = "SP - Set All Nodes Version"
    bl_description = "Set non-versionned nodes to specified version"
    bl_options = {"REGISTER", "UNDO"}

    major: bpy.props.IntProperty(default=0)
    minor: bpy.props.IntProperty(default=0)
    patch: bpy.props.IntProperty(default=0)

    def execute(self, context):
        set_nodes_version(f"{self.major}.{self.minor}.{self.patch}")
        return {"FINISHED"}


class SP_OT_update_node_group(Operator):
    bl_idname = "node.sp_update_node_group"
    bl_label = "SP - Update Node Group"
    bl_description = (
        "Make sure specified node group is the same as in current addon version"
    )
    bl_options = {"REGISTER", "UNDO"}

    name: bpy.props.StringProperty(name="Node Group", description="", default="")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.prop_search(
            self,
            "name",
            bpy.data,
            "node_groups",
            text="Node Group",
            icon="NODETREE",
        )

    def execute(self, context):
        replaced = update_node_group(self.name)
        self.report({"INFO"}, "Replaced " + str(replaced) + " node groups")
        return {"FINISHED"}


class SP_OT_update_all_node_groups(Operator):
    bl_idname = "node.sp_update_all_node_groups"
    bl_label = "SP - Update All Node Groups"
    bl_description = "Replaces outdated node groups. Warning : this is not a complete versionning, some changes may occure."
    bl_options = {"REGISTER", "UNDO"}

    force: bpy.props.BoolProperty(
        name="Force",
        description="Force every node group to update disregarding its version",
        default=False,
    )

    # @classmethod # Cannot use force if there is poll
    # def poll(cls, context):
    #     for ng in bpy.data.node_groups:
    #         if not is_current_version(ng):
    #             return True
    #     return False

    def execute(self, context):
        replaced = update_all_node_groups(self.force)
        self.report({"INFO"}, "Replaced " + str(replaced) + " node groups")
        return {"FINISHED"}


class SP_OT_update_objects(Operator):
    """Update every modifier of selected SP objects with current version node groups. The slowest but most reliable way to update."""

    bl_idname = "object.sp_update_objects"
    bl_label = "SP - Update Objects"
    bl_options = {"REGISTER", "UNDO"}

    purge: bpy.props.BoolProperty(
        name="Cleanup old nodes",
        description="Remove no longer used node groups. Warning : unused non-SP groups are removed too.",
        default=True,
    )

    def execute(self, context):
        wm = context.window_manager
        wm.progress_begin(0, len(context.selected_objects))

        new_ng_names = []
        for o in context.selected_objects:
            for m in o.modifiers:
                if m.type == "NODES":
                    name = m.node_group.name
                    if name in ASSET_NODE_GROUPS:
                        new_ng_names.append(name)
                    if name in OLD_TO_NEW_NODE_MAPPING:
                        new_ng_names.append(OLD_TO_NEW_NODE_MAPPING[name])
        new_nodes = append_node_groups_by_name(new_ng_names)

        for i, o in enumerate(context.selected_objects):
            wm.progress_update(i)
            update_object(o, new_nodes)

        if self.purge:
            bpy.ops.outliner.orphans_purge()

        context.window_manager.progress_end()
        return {"FINISHED"}


class SP_OT_replace_node_group(Operator):
    bl_idname = "node.sp_replace_node_group"
    bl_label = "SP - Replace Node Group"
    bl_description = (
        "For updating old assets. Replaces all instance of a modifier with another"
    )
    bl_options = {"REGISTER", "UNDO"}

    target_name: bpy.props.StringProperty(name="Target", description="", default="")
    new_name: bpy.props.StringProperty(name="New", description="", default="")

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        layout = self.layout
        layout.prop_search(
            self, "target_name", bpy.data, "node_groups", text="Target", icon="NODETREE"
        )
        layout.prop_search(
            self, "new_name", bpy.data, "node_groups", text="New", icon="NODETREE"
        )

    def execute(self, context):
        target_node_group_name = self.target_name
        new_node_group_name = self.new_name

        r = replace_all_instances_of_node_group_by_name(
            target_node_group_name, new_node_group_name
        )
        if r >= 1:
            self.report({"INFO"}, f"{r} node groups successfully replaced")
        elif r == 0:
            self.report({"INFO"}, f"{new_node_group_name} does not exist")
        elif r == -1:
            self.report({"INFO"}, f"{target_node_group_name} does not exist")
        return {"FINISHED"}


classes = [
    SP_OT_report_outdated_nodes,
    SP_OT_update_all_node_groups,
    SP_OT_update_node_group,
    SP_OT_update_objects,
    SP_OT_set_all_nodes_version,
    SP_OT_replace_node_group,
]


def register():
    for c in classes:
        bpy.utils.register_class(c)


def unregister():
    for c in classes[::-1]:
        bpy.utils.unregister_class(c)
