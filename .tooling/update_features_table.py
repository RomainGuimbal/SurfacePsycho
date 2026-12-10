"""Fill the `file:` column of docs/features_table.yaml.
"""

from pathlib import Path

import bpy

# Paths ######################################################################

SCRIPT_PATH = Path(__file__).resolve()
REPO_ROOT = SCRIPT_PATH.parent.parent  # surfacepsycho/
TABLE_PATH = REPO_ROOT / "docs" / "features_table.yaml"
LIB_PATH = REPO_ROOT / "SP NodeLib.blend"

ID_PREFIX = "- id: "
FILE_KEY = "  file:"
TYPE_KEY = "  type:"

# Object and collection assets are appended by update_asset_blend_file.py from the file
# they record, so their `file:` is set by hand and left alone here.
UNSCANNED_TYPES = ("object", "collection")


def scan_lib():
    """Return the node group names owned by the lib, and those only seen linked."""
    owned = set()
    linked = set()

    try:
        bpy.ops.wm.open_mainfile(filepath=str(LIB_PATH), load_ui=False)
    except RuntimeError as error:
        print(f"  ! {LIB_PATH.name}: cannot open ({error})")
        return set(), set()

    for node_group in bpy.data.node_groups:
        if node_group.library is not None:  # linked from another file
            linked.add(node_group.name)
        else:
            owned.add(node_group.name)
    print(f"  {LIB_PATH.name}: {len(owned)} local node groups")

    return owned, linked


def split_entries(lines):
    """Return [asset id, first line index, last line index + 1] per entry."""
    entries = []
    for index, line in enumerate(lines):
        if line.startswith(ID_PREFIX):
            if entries:
                entries[-1][2] = index
            entries.append([line[len(ID_PREFIX) :].strip(), index, len(lines)])
    return entries


def yaml_value(text):
    if text is None:
        return "null"
    needs_quotes = any(char in text for char in '#:[]{},"\'') or text[0] in '-?!&*|>%@` '
    if needs_quotes:
        return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return text


def update_table(owned):
    text = TABLE_PATH.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(eol)

    found = 0
    missing = []

    # Bottom to top so the indices of the remaining entries stay valid.
    for asset_id, first, last in reversed(split_entries(lines)):
        feature_type = next(
            (
                lines[index][len(TYPE_KEY) :].strip()
                for index in range(first + 1, last)
                if lines[index].startswith(TYPE_KEY)
            ),
            None,
        )
        if feature_type in UNSCANNED_TYPES:
            continue

        key_index = next(
            (
                index
                for index in range(first + 1, last)
                if lines[index].startswith(FILE_KEY)
            ),
            None,
        )
        file_name = LIB_PATH.name if asset_id in owned else None
        if file_name is None:
            missing.append(asset_id)
        else:
            found += 1
        new_line = f"{FILE_KEY} {yaml_value(file_name)}"

        if key_index is not None:
            lines[key_index] = new_line
        else:
            insert_at = last
            while insert_at > first + 1 and lines[insert_at - 1].strip() == "":
                insert_at -= 1
            lines.insert(insert_at, new_line)

    TABLE_PATH.write_bytes(eol.join(lines).encode("utf-8"))
    return found, sorted(missing)


################################
#                              #
#            MAIN              #
#                              #
################################

if __name__ == "__main__":
    print(f"Scanning {REPO_ROOT}")
    owned, linked = scan_lib()

    found, missing = update_table(owned)

    print(f"\nWrote {TABLE_PATH}")
    print(f"{found} assets located")
    if missing:
        print(f"{len(missing)} assets without a file:")
        for asset_id in missing:
            reason = "only linked" if asset_id in linked else "in no file"
            print(f'- "{asset_id}" ({reason})')
