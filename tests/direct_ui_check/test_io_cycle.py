# Test plan :
# - 1. import a step file (it converts to sp),
# - 2. export it (it cannot be lossless so it is different)
# - 3. import it (some features such as multi segment wires are imported differently so it still cannot be compared to the first import)
# - 4. export it
# - 5. import it
# - 6. compare meshes with 3.
# - 7. export it
# - 8. compare the step
#
# What this is about: one export/import round trip is allowed to change things,
# the second one must not. So nothing is compared between step 1 and step 3, the
# only two real checks are step 6 (same meshes as step 3) and step 8 (same data
# section as cycle2, apart from what the writer puts in it on its own: the
# header timestamp and the number it appends to the default product name).
#
# Step 6 cannot compare objects one by one: STEP reorders faces, so "temp.003"
# of one import is not the "temp.003" of the other. It compares the whole scene
# instead (patch, vertex and face counts, plus the sorted cloud of every vertex)
# which survives reordering, and only reports the per patch tessellations.
#
# The scene is cleared before each import and the .step files are written to
#   <project>/Testing/IO cycle/<sample>/cycle{1,2,3}.step
#
# Run from a Blender UI, the CAD importer is modal and a --background run has no
# event loop to drive it :
#   blender --python tests/direct_ui_check/test_io_cycle.py
# SP_IO_CYCLE_FILE=a_sample.stp picks another sample, SP_IO_CYCLE_QUIT=1 closes
# Blender when the test is over. The verdict is the last printed line.

import importlib
import os
import re
import sys
import time
import traceback
from collections import Counter

import bpy
import numpy as np

# Never write anything back to the user preferences
bpy.context.preferences.use_preferences_save = False

TESTING_DIR = os.path.dirname(os.path.abspath(__file__))  # tests/direct_ui_check
PROJECT_DIR = os.path.dirname(os.path.dirname(TESTING_DIR))  # the repository root
TESTING_OUTPUT_DIR = os.path.dirname(PROJECT_DIR)  # the work area, holds the samples
SAMPLES_DIR = os.path.join(TESTING_OUTPUT_DIR, "STEP samples")

TESTED_FILE = os.environ.get("SP_IO_CYCLE_FILE")
SAMPLE_NAME = os.path.splitext(TESTED_FILE)[0]
OUTPUT_DIR = os.path.join(TESTING_OUTPUT_DIR, "Testing", "IO cycle", SAMPLE_NAME)

POSITION_TOLERANCE = 1e-5  # meters, a STEP round trip is far tighter than this
TIMEOUT = 30 * 60  # a modal operator that never ends would hang the test

# The name Open CASCADE gives the product it writes, 'Open CASCADE STEP
# translator 7.9 2'. The trailing number counts the files the Blender session
# has exported, so it says nothing about the model but differs between cycle2
# and cycle3. It lives in the DATA section, hence this pattern rather than
# dropping the header alone.
OCC_PRODUCT_NAME = re.compile(r"Open CASCADE STEP translator [\d.]+ \d+")

failures = []


def check(condition, label):
    print(("OK   " if condition else "FAIL ") + label)
    if not condition:
        failures.append(label)


def find_addon():
    """Name and module SurfacePsycho is loaded under.

    It is either an enabled dev extension (bl_ext.<repo>.surfacepsycho) or, when
    the extension is not enabled, the source tree registered on the fly.
    """
    for module_name, module in sys.modules.items():
        if module_name.split(".")[-1] == "surfacepsycho" and hasattr(module, "register"):
            return module_name, module

    addon_src = os.path.join(PROJECT_DIR, "src")
    if addon_src not in sys.path:
        sys.path.insert(0, addon_src)
    module = importlib.import_module("surfacepsycho")
    if not hasattr(bpy.types, "SP_OT_ImportCAD"):
        module.register()
    return module.__name__, module


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)
    # Imported meshes and their node groups would otherwise pile up and suffix
    # the datablock names of the next import
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)


def run_operator(op_path, **args):
    """Call an operator and let Blender drive it until it is done.

    The CAD importer is modal: it returns RUNNING_MODAL and creates its objects
    from its own timer. Everything to do here is yield until it left the modal
    operator stack, then the next timer tick resumes the workflow.
    """
    module_name, op_name = op_path.split(".")
    operator = getattr(getattr(bpy.ops, module_name), op_name)

    result = operator("EXEC_DEFAULT", **args)
    if "CANCELLED" in result:
        raise RuntimeError(f"{op_path} returned {sorted(result)} for {args}")

    bl_idname = f"{module_name.upper()}_OT_{op_name}"
    while any(
        running.bl_idname == bl_idname
        for running in bpy.context.window.modal_operators
    ):
        yield 0.1


def import_cad(filepath):
    t0 = time.time()
    yield from run_operator("wm.sp_cad_import", filepath=filepath)
    objects = [ob for ob in bpy.data.objects if ob.type == "MESH"]
    check(len(objects) > 0, f"imported {os.path.basename(filepath)}: {len(objects)} objects")
    print(f"      {time.time() - t0:.1f} s")


def export_step(filepath):
    """Export the scene, returning whether the file was written."""
    t0 = time.time()
    try:
        yield from run_operator("wm.sp_step_export", filepath=filepath, use_selection=False)
    except RuntimeError as error:
        # Blender wraps the traceback of the operator, whose last line is the
        # only readable part, followed by a "Location:" line of its own
        lines = [line.strip() for line in str(error).splitlines() if line.strip()]
        reason = next(
            (line for line in reversed(lines) if not line.startswith("Location:")),
            "unknown error",
        )
        check(False, f"exported {os.path.basename(filepath)}: {reason}")
        return False

    written = os.path.isfile(filepath)
    check(written, f"exported {os.path.basename(filepath)}")
    if written:
        size = os.path.getsize(filepath) / 1024
        print(f"      {size:.0f} kB in {time.time() - t0:.1f} s")
    return written


def snapshot():
    """Every vertex of the scene, in an order that survives a round trip.

    STEP reorders faces, so objects cannot be paired between two imports, and
    neither can their vertices. What can be compared is the whole scene: its
    vertex count, the coordinates of all its vertices sorted lexicographically
    and its face count.
    """
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()

    names, sizes, clouds, owners, polygons = [], Counter(), [], [], 0
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        mesh = ob.evaluated_get(depsgraph).data
        vertex_count = len(mesh.vertices)
        coords = np.empty(vertex_count * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", coords)
        names.append(ob.name)
        sizes[(vertex_count, len(mesh.polygons))] += 1
        clouds.append(coords.reshape(-1, 3))
        owners.append(np.full(vertex_count, len(names) - 1, dtype=np.int32))
        polygons += len(mesh.polygons)

    coordinates = np.concatenate(clouds) if clouds else np.empty((0, 3), np.float32)
    owner = np.concatenate(owners) if owners else np.empty(0, np.int32)
    order = np.lexsort((coordinates[:, 2], coordinates[:, 1], coordinates[:, 0]))
    return {
        "names": names,
        "sizes": sizes,
        "polygons": polygons,
        "coordinates": coordinates[order],
        "owners": owner[order],
    }


def compare_snapshots(before, after, label):
    """Compare the scene of two imports of the same model, one cycle apart."""
    issues = []
    coordinates_before, coordinates_after = before["coordinates"], after["coordinates"]

    if len(coordinates_before) != len(coordinates_after):
        issues.append(
            f"{len(coordinates_before)} vertices before,"
            f" {len(coordinates_after)} after"
        )
    if before["polygons"] != after["polygons"]:
        issues.append(f"{before['polygons']} faces before, {after['polygons']} after")

    deviation, worst = 0.0, None
    measured = len(coordinates_before) == len(coordinates_after) and len(coordinates_before)
    if measured:
        per_vertex = np.max(np.abs(coordinates_before - coordinates_after), axis=1)
        index = int(np.argmax(per_vertex))
        deviation = float(per_vertex[index])
        worst = after["names"][after["owners"][index]]
        if deviation > POSITION_TOLERANCE:
            issues.append(f"{worst}: vertices moved by {deviation:.3e} m")

    check(
        bool(before["names"]) and not issues,
        f"{label}: {len(before['names'])} patches, {len(coordinates_before)} vertices,"
        f" {before['polygons']} faces, "
        + (
            f"worst vertex deviation {deviation:.3e} m"
            + (f" ({worst})" if worst and deviation > POSITION_TOLERANCE else "")
            if measured
            else "deviation not measured, the vertex counts differ"
        ),
    )
    for issue in issues[:10]:
        print("      " + issue)

    # Not a failure: patches are tessellated one by one, so a border can hand a
    # coincident vertex to its neighbour and both keep the same geometry.
    unmatched = [
        (f"{vertex_count} vertices / {polygon_count} faces: {count} patch(es) {side}")
        for side, sizes in (
            ("before only", before["sizes"] - after["sizes"]),
            ("after only", after["sizes"] - before["sizes"]),
        )
        for (vertex_count, polygon_count), count in sizes.items()
    ]
    if unmatched:
        print(f"      {len(unmatched)} tessellations differ between the cycles:")
        for line in unmatched[:3]:
            print("        " + line)
        if len(unmatched) > 3:
            print(f"        ... and {len(unmatched) - 3} more")


def step_data_section(path):
    """The DATA section of a STEP file, normalised so two exports can be compared.

    The header is dropped whole: it holds the timestamp. The product name
    Open CASCADE fills in is normalised, since its trailing number is a counter
    of the exports of the session.
    """
    with open(path, "r", errors="replace") as f:
        text = f.read()
    # ISO-10303-21; HEADER; ... ENDSEC; DATA; ... ENDSEC; END-ISO-10303-21;
    data = text.partition("DATA;")[2]
    return OCC_PRODUCT_NAME.sub("Open CASCADE STEP translator", data)


def compare_step_files(path_a, path_b, label):
    data_a, data_b = step_data_section(path_a), step_data_section(path_b)
    lines_a, lines_b = data_a.splitlines(), data_b.splitlines()
    if data_a == data_b:
        check(True, f"{label}: identical data sections ({len(lines_a)} lines)")
        return

    first = next(
        (i for i, (a, b) in enumerate(zip(lines_a, lines_b)) if a != b),
        min(len(lines_a), len(lines_b)),
    )
    check(False, f"{label}: data sections differ at line {first + 1}")
    for path, lines in ((path_a, lines_a), (path_b, lines_b)):
        line = lines[first] if first < len(lines) else "<end of file>"
        print(f"      {os.path.basename(path)}: {line.strip()[:110]}")


def workflow():
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    cycle1 = os.path.join(OUTPUT_DIR, "cycle1.step")
    cycle2 = os.path.join(OUTPUT_DIR, "cycle2.step")
    cycle3 = os.path.join(OUTPUT_DIR, "cycle3.step")

    print(f"tested file: {os.path.join(SAMPLES_DIR, TESTED_FILE)}")
    print(f"outputs: {OUTPUT_DIR}")

    print("1. import the sample")
    clear_scene()
    yield from import_cad(os.path.join(SAMPLES_DIR, TESTED_FILE))

    print("2. export cycle1")
    yield from export_step(cycle1)

    print("3. import cycle1")
    clear_scene()
    yield from import_cad(cycle1)
    state3 = snapshot()

    print("4. export cycle2")
    yield from export_step(cycle2)

    print("5. import cycle2")
    clear_scene()
    yield from import_cad(cycle2)
    state5 = snapshot()

    print("6. compare the meshes of 3 and 5")
    compare_snapshots(state3, state5, "mesh round trip")

    print("7. export cycle3")
    if (yield from export_step(cycle3)):
        print("8. compare cycle2 and cycle3")
        compare_step_files(cycle2, cycle3, "step round trip")
    else:
        check(False, "step round trip: cycle3 was never written")


def report():
    print("")
    if failures:
        print("FAILED: " + "; ".join(failures))
    else:
        print("ALL CHECKS PASSED")
    if os.environ.get("SP_IO_CYCLE_QUIT"):
        bpy.ops.wm.quit_blender()


def tick():
    """Timer callback: run the workflow up to its next yield."""
    try:
        interval = next(WORKFLOW)
    except StopIteration:
        report()
        return None
    except Exception:
        traceback.print_exc()
        failures.append("exception")
        report()
        return None

    if time.time() - START_TIME > TIMEOUT:
        check(False, f"workflow reached its end within {TIMEOUT // 60} minutes")
        report()
        return None
    return interval


if bpy.app.background:
    print("This test needs a Blender UI: the CAD importer is a modal operator")
    print("and a --background run has no event loop to drive it.")
    print("Run: blender --python tests/direct_ui_check/test_io_cycle.py")
    sys.exit(1)

ADDON_NAME, addon = find_addon()
print(f"addon under test: {ADDON_NAME}")

START_TIME = time.time()
WORKFLOW = workflow()
bpy.app.timers.register(tick, first_interval=0.1)
