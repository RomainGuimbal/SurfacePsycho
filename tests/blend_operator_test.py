# Test plan :
# - 1. Add two Bezier patches facing each other, the second one tilted so the blend has
#      to bend (two coplanar patches give G0 and G3 almost the same surface).
# - 2. Select the two facing boundary segments (same operator as the overlay tool).
# - 3. Run object.sp_blend_surfaces (defaults are G3 / G3), which creates a Blend Patch.
# - 4. Re-run the operator with continuity1="G0", which is what the Adjust Last Operation
#      panel does when the property is edited: execute runs again with the new value.
#      The panel itself cannot be driven from a script (it goes through the undo system,
#      whose operators refuse to poll outside the UI event loop), so the previous Blend
#      Patch is deleted by hand instead. What this covers is the operator logic: given the
#      same scene and a continuity change, does it write the modifier and does the surface
#      follow.
# - 5. Check the result: one single Blend Patch, its modifier holding G0, G3 untouched,
#      and a non empty mesh in the viewport.
# - 6. Run it once with continuity1="G2" and tension1=2.5, then once more without any
#      argument, which is what a shortcut does: the last options must be reused.
# - 7. Save tests/blend_operator_test.blend so the result can be inspected by hand.
#
# Run with : python tests/blend_operator_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import math
import os
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene, reset_last_used_options
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene, reset_last_used_options

from surfacepsycho.common.modifier_utils import get_modifier_value
from surfacepsycho.tools.overlay_segment_selection import get_boundary_edge_data

OPERATOR = "object.sp_blend_surfaces"
BLEND_FILE = os.path.join(sp_test_env.TESTS_DIR, "blend_operator_test.blend")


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


class BlendSurfacesTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        # Options are remembered between calls: a test asserting the defaults needs a
        # cold operator, and a test setting one must not leak into its neighbours.
        reset_last_used_options(OPERATOR)

        self.patch_a = add_patch((0, 0, 0), "Blend Test A")
        self.patch_b = add_patch((0, 3, 1), "Blend Test B")
        self.patch_b.rotation_euler = (math.radians(60), 0, 0)
        bpy.context.view_layer.update()
        self.select_facing_segments()

    def select_facing_segments(self):
        medians_a = segment_medians(self.patch_a)
        medians_b = segment_medians(self.patch_b)
        segment_a, segment_b = min(
            ((sa, sb) for sa in medians_a for sb in medians_b),
            key=lambda pair: math.dist(medians_a[pair[0]], medians_b[pair[1]]),
        )
        bpy.ops.view3d.sp_overwrite_segment_selection(
            select_string=repr(
                [
                    (self.patch_a.name, segment_a, medians_a[segment_a]),
                    (self.patch_b.name, segment_b, medians_b[segment_b]),
                ]
            )
        )

    def single_blend(self):
        blends = blend_objects()
        self.assertEqual(len(blends), 1, [b.name for b in blends])
        return blends[0]

    def delete_blends(self):
        for blend in blend_objects():
            bpy.data.objects.remove(blend, do_unlink=True)

    def test_cold_run_uses_g3_and_meshes(self):
        bpy.ops.object.sp_blend_surfaces()
        blend = self.single_blend()
        self.assertEqual(socket_value(blend, "Continuity 1"), "G3")
        self.assertEqual(socket_value(blend, "Continuity 2"), "G3")
        polygons = meshed_polygon_count(blend)
        self.assertGreater(polygons, 0, f"{polygons} polygons")

    def test_continuity_change_reaches_the_modifier_and_the_surface(self):
        bpy.ops.object.sp_blend_surfaces(continuity1="G3")
        g3_vertices = meshed_vertices(self.single_blend())
        self.delete_blends()

        bpy.ops.object.sp_blend_surfaces(continuity1="G0")
        blend = self.single_blend()
        self.assertEqual(socket_value(blend, "Continuity 1"), "G0")
        self.assertEqual(socket_value(blend, "Continuity 2"), "G3")
        polygons = meshed_polygon_count(blend)
        self.assertGreater(polygons, 0, f"{polygons} polygons")

        g0_vertices = meshed_vertices(blend)
        self.assertEqual(len(g0_vertices), len(g3_vertices))
        self.assertNotEqual(
            sorted(g0_vertices), sorted(g3_vertices), "G0 and G3 gave the same surface"
        )

    def test_shortcut_run_reuses_the_last_options(self):
        bpy.ops.object.sp_blend_surfaces(continuity1="G2", tension1=2.5)
        self.single_blend()
        self.delete_blends()

        bpy.ops.object.sp_blend_surfaces()
        blend = self.single_blend()
        self.assertEqual(socket_value(blend, "Continuity 1"), "G2")
        self.assertEqual(socket_value(blend, "Tension 1"), 2.5)
        self.assertEqual(socket_value(blend, "Continuity 2"), "G3")

    def test_scene_holds_the_two_patches_and_the_blend(self):
        bpy.ops.object.sp_blend_surfaces()
        self.assertEqual(
            sorted(o.name for o in bpy.data.objects),
            ["Blend Patch", "Blend Test A", "Blend Test B"],
        )

    def test_result_is_saved_for_manual_inspection(self):
        bpy.ops.object.sp_blend_surfaces()
        self.single_blend()
        bpy.ops.wm.save_as_mainfile(filepath=BLEND_FILE)
        self.assertTrue(os.path.exists(BLEND_FILE))


if __name__ == "__main__":
    unittest.main()
