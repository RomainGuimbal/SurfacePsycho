"""Add the assets of SP NodeLib.blend to feature_table.yaml, and report the entries
the lib does not hold.
"""

from collections import Counter
from pathlib import Path

import bpy

# Paths ######################################################################

SCRIPT_PATH = Path(__file__).resolve()
REPO_ROOT = SCRIPT_PATH.parent.parent  # surfacepsycho/
TABLE_PATH = REPO_ROOT / "feature_table.yaml"
LIB_PATH = REPO_ROOT / "SP NodeLib.blend"

ID_PREFIX = "- id: "
TYPE_KEY = "  type:"

# Node group assets all live in the lib, like the entries of those types.
NODE_GROUP_TYPES = ("modifier", "nodegroup", "tool")

# A new entry records what the lib tells, the rest is left for a human to fill.
NEW_ENTRY = (
    "  type: modifier",
    "  author: null",
    "  catalog: null",
    "  testing: none",
    "  doc: none",
)


def scan_lib():
    """Return the name of every node group of the lib marked as an asset."""
    try:
        bpy.ops.wm.open_mainfile(filepath=str(LIB_PATH), load_ui=False)
    except RuntimeError as error:
        print(f"  ! {LIB_PATH.name}: cannot open ({error})")
        return set()

    assets = {
        node_group.name
        for node_group in bpy.data.node_groups
        if node_group.library is None and node_group.asset_data is not None
    }
    print(f"  {LIB_PATH.name}: {len(assets)} assets")

    return assets


def split_entries(lines):
    """Return [asset id, first line index, last line index + 1] per entry."""
    entries = []
    for index, line in enumerate(lines):
        if line.startswith(ID_PREFIX):
            if entries:
                entries[-1][2] = index
            entries.append([yaml_key(line[len(ID_PREFIX) :]), index, len(lines)])
    return entries


def yaml_key(text):
    """Read back a value yaml_value wrote, quoted or not."""
    text = text.strip()
    if text.startswith('"') and text.endswith('"') and len(text) > 1:
        return text[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return text


def yaml_value(text):
    if text is None:
        return "null"
    needs_quotes = any(char in text for char in '#:,"\'') or text[0] in '-?!&*|>%@` '
    if needs_quotes:
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return text


def update_table(assets):
    """Add an entry per asset the table lacks, and report the table's own defects.

    Returns the ids added, the entries whose asset the lib does not hold, and the
    ids the table repeats: two entries for one asset make the second silently
    shadow the first, so nothing else catches them.
    """
    text = TABLE_PATH.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(eol)

    entries = split_entries(lines)

    counts = Counter(asset_id for asset_id, _, _ in entries)
    duplicated = sorted(asset_id for asset_id, count in counts.items() if count > 1)

    missing = [
        asset_id
        for asset_id, first, last in entries
        if next(
            (
                lines[index][len(TYPE_KEY) :].strip()
                for index in range(first + 1, last)
                if lines[index].startswith(TYPE_KEY)
            ),
            None,
        )
        in NODE_GROUP_TYPES
        and asset_id not in assets
    ]
    added = sorted(assets - {asset_id for asset_id, _, _ in entries})

    if added:
        while lines and lines[-1] == "":
            lines.pop()
        for asset_id in added:
            lines.append(f"{ID_PREFIX}{yaml_value(asset_id)}")
            lines.extend(NEW_ENTRY)
        lines.append("")

    TABLE_PATH.write_bytes(eol.join(lines).encode("utf-8"))
    return added, sorted(missing), duplicated


################################
#                              #
#            MAIN              #
#                              #
################################

if __name__ == "__main__":
    print(f"Scanning {REPO_ROOT}")
    assets = scan_lib()

    added, missing, duplicated = update_table(assets)

    print(f"\nWrote {TABLE_PATH}")
    print(f"{len(added)} assets added")
    for asset_id in added:
        print(f'- "{asset_id}"')
    if missing:
        print(f"\n{len(missing)} entries with no asset in {LIB_PATH.name}:")
        for asset_id in missing:
            print(f'- "{asset_id}"')
    if duplicated:
        print(f"\n{len(duplicated)} entries duplicated in {TABLE_PATH.name}:")
        for asset_id in duplicated:
            print(f'- "{asset_id}"')
