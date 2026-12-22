"""Generate and inspect the node group documentation under docs/.

What has to be documented is read from feature_table.yaml: every entry of the
types in DOC_TYPES needs a page, and its type tells where the page belongs.

Report the assets without a doc and the docs that are still empty:
    python .tooling/doc_generator_and_inspector.py

Then, to write:
    python .tooling/doc_generator_and_inspector.py --create-stubs --add-titles
"""

import argparse
import os
import re
import sys
from pathlib import Path
from urllib.parse import quote

# Paths ######################################################################

SCRIPT_PATH = Path(__file__).resolve()
REPO_ROOT = SCRIPT_PATH.parent.parent  # surfacepsycho/
DOCS_DIR = REPO_ROOT / "docs"
MODIFIERS_DIR = DOCS_DIR / "Modifiers"  # spelled without the second 'i' in the repo
NODE_GROUPS_DIR = DOCS_DIR / "Node Groups"
FEATURES_TABLE_PATH = REPO_ROOT / "feature_table.yaml"

MIN_LINES = 4

# Types of table entries that hold a node group asset, hence a page. Tools are
# documented next to the modifiers, in the folder of their catalog.
DOC_TYPES = ("modifier", "nodegroup", "tool")

ID_PREFIX = "- id: "
TYPE_PREFIX = "  type: "
CATALOG_PREFIX = "  catalog: "

# Tools end their id with a ' [Tool]' tag, which their page name drops.
TOOL_SUFFIX = " [Tool]"


# Inspection #################################################################


def markdown_files(root):
    """Return every markdown file of a folder, sub folders included."""
    return [path for path in sorted(root.rglob("*.md")) if path.is_file()]


def yaml_scalar(line, prefix):
    """Read the scalar of a 'key: value' line, quoted or not."""
    value = line[len(prefix) :].strip()
    if value in ("", "null", "~"):
        return None

    return value.strip('"')


def table_entries(table_path=FEATURES_TABLE_PATH):
    """Return (page name, type, catalog) for each entry that needs a doc."""
    entries = []
    entry = None
    for line in table_path.read_text(encoding="utf-8").splitlines():
        if line.startswith(ID_PREFIX):
            entry = [yaml_scalar(line, ID_PREFIX), None, None]
            entries.append(entry)
        elif entry is None:
            continue
        elif line.startswith(TYPE_PREFIX):
            entry[1] = yaml_scalar(line, TYPE_PREFIX)
        elif line.startswith(CATALOG_PREFIX):
            entry[2] = yaml_scalar(line, CATALOG_PREFIX)

    return [
        (asset_id.removesuffix(TOOL_SUFFIX), entry_type, catalog)
        for asset_id, entry_type, catalog in entries
        if entry_type in DOC_TYPES
    ]


def print_short_docs(root, min_lines=MIN_LINES):
    """Print the docs that hold fewer than min_lines lines.

    Each line is an OSC 8 hyperlink (Ctrl+click in the VS Code terminal)
    opening the file in the editor, followed by its line count.
    """
    # Enable ANSI/VT escape processing on Windows consoles so OSC 8 works.
    if os.name == "nt":
        os.system("")

    short = 0
    for path in markdown_files(root):
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as file:
                line_count = sum(1 for _ in file)
        except OSError as error:
            print(f"Error: could not read {path}: {error}")
            continue

        if line_count >= min_lines:
            continue

        short += 1
        abs_path = path.resolve()
        # vscode:// URI opens the file directly in VS Code (spaces are encoded).
        uri = "vscode://file/" + quote(str(abs_path).replace("\\", "/"), safe=":/")
        print(
            "\x1b]8;;"
            + uri
            + "\x1b\\"
            + str(path.relative_to(root))
            + "\x1b]8;;\x1b\\"
            + f" ({line_count} lines)"
        )

    print(f"{short} docs with fewer than {min_lines} lines")


# Generation #################################################################


def create_missing_docs(entries, documented):
    """Write a '# Title' stub for every entry that has no doc yet.

    A modifier or a tool lands in the folder of its catalog, a node group in
    docs/Node Groups.

    Returns (created paths, entries with no folder to write to).
    """
    folders = {path.name.lower(): path for path in MODIFIERS_DIR.iterdir() if path.is_dir()}
    created, unplaced = [], []

    for page, entry_type, catalog in entries:
        if page in documented:
            continue

        if entry_type == "nodegroup":
            folder = NODE_GROUPS_DIR
        else:
            folder = folders.get((catalog or "").lower())
        if folder is None:
            unplaced.append((page, entry_type, catalog))
            continue

        path = folder / f"{page}.md"
        path.write_text(f"# {page}\n", encoding="utf-8", newline="\n")
        created.append(path)

    if not created:
        print("Every asset already has a doc.")
    for path in created:
        print(f"Created {path.relative_to(DOCS_DIR)}")
    if unplaced:
        print(f"{len(unplaced)} entries have no folder to write to:")
        for page, entry_type, catalog in unplaced:
            print(f"- {page} ({entry_type}, catalog: {catalog})")

    return created, unplaced


def derive_title_from_filename(path):
    """Strip the extension and any leading numbering like '10-' or '80-'.

    '80-Compatibility and Upgrade.md' -> 'Compatibility and Upgrade'
    """
    stem = Path(path).stem
    return re.sub(r"^\d+[-_.\s]+", "", stem)


def add_missing_titles(root):
    """Add a '# Title' heading to the docs that do not start with one.

    A file is left untouched if its first non-empty line is already a level-1
    heading. Returns the list of modified paths.
    """
    modified = []

    for path in markdown_files(root):
        try:
            content = path.read_text(encoding="utf-8")
        except OSError as error:
            print(f"Error: could not read {path}: {error}")
            continue

        first_line = next((line.strip() for line in content.splitlines() if line.strip()), "")
        if first_line.startswith("# "):
            continue  # Already has a title.

        title = derive_title_from_filename(path)
        if not title:
            continue

        separator = "\n\n" if content and not content.startswith("\n") else "\n"
        try:
            path.write_text(f"# {title}{separator}{content}", encoding="utf-8", newline="\n")
        except OSError as error:
            print(f"Error: could not write {path}: {error}")
            continue

        modified.append(path)
        print(f"Added title '# {title}' to {path.relative_to(root)}")

    if not modified:
        print("No markdown file was missing a title.")

    return modified


################################
#                              #
#            MAIN              #
#                              #
################################

def main(argv=None):
    # Blender passes its own arguments, the script ones come after '--'.
    if argv is None:
        argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else sys.argv[1:]

    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--create-stubs",
        action="store_true",
        help="create a doc for every asset that has none",
    )
    parser.add_argument(
        "--add-titles",
        action="store_true",
        help="add a '# Title' heading to the docs that start without one",
    )
    parser.add_argument(
        "--min-lines",
        type=int,
        default=MIN_LINES,
        help=f"line count under which a doc is reported (default {MIN_LINES})",
    )
    args = parser.parse_args(argv)

    print(f"Docs: {DOCS_DIR}")
    documented = {path.stem for path in markdown_files(DOCS_DIR)}
    entries = table_entries()

    missing = [page for page, _, _ in entries if page not in documented]
    print(f"\n{len(missing)} of the {len(entries)} documented entries have no page:")
    for page in missing:
        print(f"- {page}")

    if args.create_stubs:
        create_missing_docs(entries, documented)

    print()
    print_short_docs(DOCS_DIR, args.min_lines)

    if args.add_titles:
        print()
        add_missing_titles(DOCS_DIR)


if __name__ == "__main__":
    main()
