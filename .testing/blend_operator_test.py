# Test plan :
# - 1. Add two Bezier patches facing each other, the second one tilted so the blend has
#      to bend (two coplanar patches give G0 and G3 almost the same surface).
# - 2. Select the two facing boundary segments (same operator as the overlay tool).
# - 3. Run object.sp_blend_surfaces (defaults are G3 / G3), which creates a Blend Patch.
# - 4. Re-run the operator with continuity1="G0", which is what the Adjust Last Operation
#      panel is supposed to do when the property is edited: execute runs again with the
#      new value. The panel itself cannot be driven from a script (it goes through the
#      undo system, whose operators refuse to poll outside the UI event loop), so the
#      previous Blend Patch is deleted by hand instead. What this covers is the operator
#      logic: given the same scene and a continuity change, does it write the modifier
#      and does the surface follow.
# - 5. Check the result: one single Blend Patch, its modifier holding G0, G3 untouched,
#      and a non empty mesh in the viewport.
# - 6. Run it once with continuity1="G2" and tension1=2.5, then once more without any
#      argument, which is what a shortcut does: the last options must be reused.
# - 7. Save .testing/blend_operator_test.blend so the result can be inspected by hand.
#
# Run with : blender --background --python-exit-code 1 --python .testing/blend_operator_test.py

import importlib
import math
import os
import sys
import traceback

import bpy

# Never write anything back to the user preferences
bpy.context.preferences.use_preferences_save = False


def find_addon():
    """Name and module SurfacePsycho is loaded under.

    It is either an enabled dev extension (bl_ext.<repo>.surfacepsycho) or, when the
    extension is not enabled, the source tree registered on the fly.
    """
    for module_name, module in sys.modules.items():
        if module_name.split(".")[-1] == "surfacepsycho" and hasattr(module, "register"):
            return module_name, module

    addon_src = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"
    )
    if addon_src not in sys.path:
        sys.path.insert(0, addon_src)
    module = importlib.import_module("surfacepsycho")
    if not hasattr(bpy.types, "SP_OT_blend_surfaces"):
        module.register()
    return module.__name__, module


ADDON_NAME, addon = find_addon()
get_modifier_value = importlib.import_module(
    f"{ADDON_NAME}.common.modifier_utils"
).get_modifier_value
get_boundary_edge_data = importlib.import_module(
    f"{ADDON_NAME}.tools.overlay_segment_selection"
).get_boundary_edge_data

BLEND_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "blend_operator_test.blend"
)

failures = []


def check(condition, label):
    print(("OK   " if condition else "FAIL ") + label)
    if not condition:
        failures.append(label)


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for col in list(bpy.data.collections):
        bpy.data.collections.remove(col)


def add_patch(location, name):
    bpy.ops.object.sp_add_bezier_patch()
    patch = bpy.context.object
    patch.name = name
    patch.location = location
    return patch


def segment_medians(obj):
    """Average world position of each boundary segment of obj, by segment id."""
    _, midpoints = get_boundary_edge_data(obj, bpy.context.evaluated_depsgraph_get())
    points_by_segment = {}
    for mid, segment_id in midpoints:
        points_by_segment.setdefault(segment_id, []).append(mid)
    return {
        segment_id: tuple(sum(coords) / len(coords) for coords in zip(*points))
        for segment_id, points in points_by_segment.items()
    }


def blend_objects():
    return [o for o in bpy.data.objects if o.name.startswith("Blend Patch")]


def socket_value(blend, socket_name):
    for m in blend.modifiers:
        if (
            m.type == "NODES"
            and m.node_group
            and m.node_group.name == "SP - Blend Surfaces"
        ):
            return get_modifier_value(m, socket_name)
    return None


def meshed_polygon_count(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return len(evaluated.data.polygons)


def meshed_vertices(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [tuple(round(c, 6) for c in v.co) for v in evaluated.data.vertices]


def bbox(vertices):
    return tuple(
        (round(min(v[i] for v in vertices), 3), round(max(v[i] for v in vertices), 3))
        for i in range(3)
    )


try:
    print(f"addon under test: {ADDON_NAME}")
    clear_scene()

    # Two patches 3 units apart in Y, the second one tilted so the blend has to bend
    patch_a = add_patch((0, 0, 0), "Blend Test A")
    patch_b = add_patch((0, 3, 1), "Blend Test B")
    patch_b.rotation_euler = (math.radians(60), 0, 0)
    bpy.context.view_layer.update()

    # The pair of segments facing each other
    medians_a = segment_medians(patch_a)
    medians_b = segment_medians(patch_b)
    segment_a, segment_b = min(
        (
            (sa, sb)
            for sa in medians_a
            for sb in medians_b
        ),
        key=lambda pair: math.dist(medians_a[pair[0]], medians_b[pair[1]]),
    )
    print(f"segments: {patch_a.name}={segment_a} {patch_b.name}={segment_b}")

    bpy.ops.view3d.sp_overwrite_segment_selection(
        select_string=repr(
            [
                (patch_a.name, segment_a, medians_a[segment_a]),
                (patch_b.name, segment_b, medians_b[segment_b]),
            ]
        )
    )

    # 1. First run, default continuity
    bpy.ops.object.sp_blend_surfaces()
    blends = blend_objects()
    check(len(blends) == 1, f"first run created a single Blend Patch ({len(blends)})")
    if not blends:
        raise RuntimeError("no Blend Patch, the rest of the test cannot run")
    blend = blends[0]

    check(socket_value(blend, "Continuity 1") == "G3", "first run used G3")
    polygons_before = meshed_polygon_count(blend)
    check(polygons_before > 0, f"first run meshed ({polygons_before} polygons)")
    vertices_before = meshed_vertices(blend)

    # 2. Erase the result, then run again with continuity1 = G0
    bpy.data.objects.remove(blend, do_unlink=True)

    bpy.ops.object.sp_blend_surfaces(continuity1="G0")

    blends = blend_objects()
    check(len(blends) == 1, f"second run left a single Blend Patch ({len(blends)})")
    if not blends:
        raise RuntimeError("no Blend Patch after the continuity change")
    blend = blends[0]

    check(socket_value(blend, "Continuity 1") == "G0", "continuity 1 is now G0")
    check(
        socket_value(blend, "Continuity 2") == "G3",
        "continuity 2 was left untouched",
    )
    polygons_after = meshed_polygon_count(blend)
    check(polygons_after > 0, f"still meshed ({polygons_after} polygons)")

    vertices_after = meshed_vertices(blend)
    check(
        len(vertices_after) == len(vertices_before),
        f"same vertex count ({len(vertices_after)})",
    )
    print(f"bbox G3: {bbox(vertices_before)}")
    print(f"bbox G0: {bbox(vertices_after)}")
    check(
        sorted(vertices_after) != sorted(vertices_before),
        "G0 gives a different surface shape than G3",
    )

    # 3. Distinctive options, then a shortcut-like run without any argument
    bpy.data.objects.remove(blend, do_unlink=True)
    bpy.ops.object.sp_blend_surfaces(continuity1="G2", tension1=2.5)
    blends = blend_objects()
    check(len(blends) == 1, f"third run created a single Blend Patch ({len(blends)})")
    if blends:
        bpy.data.objects.remove(blends[0], do_unlink=True)

    bpy.ops.object.sp_blend_surfaces()
    blends = blend_objects()
    check(len(blends) == 1, f"shortcut run created a single Blend Patch ({len(blends)})")
    if not blends:
        raise RuntimeError("no Blend Patch after the shortcut run")
    blend = blends[0]

    check(
        socket_value(blend, "Continuity 1") == "G2",
        "shortcut run reused the last continuity 1",
    )
    check(
        socket_value(blend, "Tension 1") == 2.5,
        f"shortcut run reused the last tension 1 ({socket_value(blend, 'Tension 1')})",
    )
    check(
        socket_value(blend, "Continuity 2") == "G3",
        "shortcut run left continuity 2 at its default",
    )

    names = sorted(o.name for o in bpy.data.objects)
    check(
        names == ["Blend Patch", "Blend Test A", "Blend Test B"],
        f"scene content: {names}",
    )

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_FILE)
    print(f"saved {BLEND_FILE}")

except Exception:
    traceback.print_exc()
    failures.append("exception")

if failures:
    print("FAILED: " + ", ".join(failures))
    sys.exit(1)
print("ALL CHECKS PASSED")
