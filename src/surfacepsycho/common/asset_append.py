from pathlib import Path

import bpy

from .resources import get_assets_file
from .version_utils import is_current_version


def is_node_to_date(ng : bpy.types.NodeGroup):
    return (
        ng.is_linked_packed
        and ng.library is not None
        and Path(ng.library.filepath).resolve() == get_assets_file().resolve()
        and is_current_version(ng)
    )


def _get_latest_loaded_node_group(asset_name: str):
    """Retrun None if the nodegroup with this name is neither of current version nor in the lib"""
    for ng in bpy.data.node_groups:
        if ng.name == asset_name and is_node_to_date(ng):
            return ng
    return None


def append_node_group(asset_name, force=False):
    node_groups = append_node_groups_by_name([asset_name], force)
    return node_groups[asset_name]


def append_node_groups_by_name(
    ng_names: list, force=False
) -> dict[str, bpy.types.NodeGroup]:
    """Append the requested assets and return {asset name: node group}."""

    node_groups: dict[str, bpy.types.NodeGroup] = {}
    to_append = []

    # List nodes to append
    for asset_name in ng_names:
        if asset_name in node_groups or asset_name in to_append:
            continue
        ng = None if force else _get_latest_loaded_node_group(asset_name)
        if ng is not None:
            node_groups[asset_name] = ng
        else:
            to_append.append(asset_name)

    # Append
    if to_append:
        with bpy.data.libraries.load(
            str(get_assets_file()), link=True, assets_only=True, pack=True
        ) as (
            _,
            data_to,
        ):
            data_to.node_groups = list(to_append)

        for asset_name, dt in zip(to_append, data_to.node_groups):
            node_groups[asset_name] = dt

    return node_groups


def append_handful_node_groups(
    ng_names: list, force=False
) -> list[bpy.types.NodeGroup]:
    """Append the requested assets and return them in the order requested."""
    node_groups = append_node_groups_by_name(ng_names, force)
    return [node_groups[asset_name] for asset_name in ng_names]
