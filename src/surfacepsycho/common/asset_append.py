import bpy

from .resources import get_assets_file
from .version_utils import is_current_version


def _get_latest_loaded_node_group(asset_name: str):
    ng = bpy.data.node_groups.get(asset_name)
    if (
        ng is not None
        and ng.type == "GEOMETRY"
        and is_current_version(ng)
        and ng.library is not None
    ):
        return ng
    return None


def append_node_group(asset_name, force=False):
    node_groups = append_multiple_node_groups([asset_name], force)
    return node_groups[0]


def append_multiple_node_groups(
    ng_names: list, force=False
) -> list[bpy.types.NodeGroup]:
    to_append = []
    ids = []
    node_groups: list = [None] * len(ng_names)

    if force:
        to_append = ng_names
        ids = list(range(len(to_append)))
    else:
        for i, asset_name in enumerate(ng_names):
            ng = _get_latest_loaded_node_group(asset_name)
            if ng is not None:
                node_groups[i] = ng
            else:
                to_append.append(asset_name)
                ids.append(i)

    if to_append:
        with bpy.data.libraries.load(
            str(get_assets_file()), link=True, assets_only=True, pack=True
        ) as (
            _,
            data_to,
        ):
            data_to.node_groups = list(to_append)

        for i, dt in enumerate(data_to.node_groups):
            node_groups[ids[i]] = dt

    return node_groups


def append_node_groups_by_name(
    ng_names: list, force=False
) -> dict[str, bpy.types.NodeGroup]:
    """Append the requested assets and return {asset name: node group}.

    For callers dealing with many node groups, which read better keyed by name
    than unpacked in the order they were requested.
    """
    names = list(dict.fromkeys(ng_names))
    return dict(zip(names, append_multiple_node_groups(names, force)))
