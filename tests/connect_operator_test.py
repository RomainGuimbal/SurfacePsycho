# Test plan :
# - 1. Add two Bezier patches facing each other, the second one tilted so the connection
#      has to bend (the same setup as blend_operator_test.py).
# - 2. Select the two facing boundary segments with the overlay selection operator.
# - 3. Run object.sp_connect. It creates no object: it puts a "SP - Connect Bezier Patch"
#      modifier on the first selected patch (the self side) and points it at the second
#      one, so the scene keeps the two patches and the first one bends towards the second.
# - 4. Check the modifier sockets: the two segment ids and the Target object come from the
#      selection, Continuity / Tension / Invert come from the operator properties, and the
#      patch still meshes once connected.
# - 5. Check that Continuity reaches the geometry: G0 and G3 give different vertices.
# - 6. Re-run the operator with another continuity, which is what a shortcut does. execute
#      adds a second modifier to the same object instead of updating the first one, so that
#      is what is pinned here: KNOWN DEFECT, a second Connect on the same object stacks.
# - 7. Run it with no segment selection, and with two patches selected as objects only:
#      both are the failure paths of execute and must return CANCELLED and add nothing.
# - 8. A run without arguments takes its options from the scene properties, never from the
#      operator defaults, so pin the two separately: the defaults of the scene properties,
#      and a no argument run copying those properties into the sockets.
#
# Run with : python tests/connect_operator_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import math
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene, reset_last_used_options
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene, reset_last_used_options

from surfacepsycho.common.modifier_utils import get_modifier_value, remove_modifier
from surfacepsycho.tools.overlay_segment_selection import (
    clear_selected_segments,
    get_boundary_edge_data,
)

OPERATOR = "object.sp_connect"
CONNECT_NODE_GROUP = "SP - Connect Bezier Patch"


def add_patch(location, name):
    bpy.ops.object.sp_add_bezier_patch(degree_u=3, degree_v=3)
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


def connect_modifiers(obj):
    return [
        m
        for m in obj.modifiers
        if m.type == "NODES" and m.node_group and m.node_group.name.startswith("SP - Connect")
    ]


def socket_value(modifier, socket_name):
    return get_modifier_value(modifier, socket_name)


def meshed_vertices(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [tuple(round(c, 6) for c in v.co) for v in evaluated.data.vertices]


def meshed_polygon_count(obj):
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return len(evaluated.data.polygons)


def object_names():
    return sorted(o.name for o in bpy.data.objects)


class ConnectTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        # The selection lives in the scene, so it outlives the objects it points at.
        clear_selected_segments(bpy.context)
        # The operator remembers its options twice (the window manager last used options
        # and the scene properties), so both are reset to get a cold operator. The scene
        # properties then get values that differ from the declared defaults, so the tests
        # can tell a value restored from the scene from a default reached some other way.
        reset_last_used_options(OPERATOR)
        remembered = bpy.context.scene.sp_properties
        remembered.last_connect_continuity = "G1"
        remembered.last_connect_tension = 2.5
        remembered.last_connect_invert = True

        self.patch_a = add_patch((0, 0, 0), "Connect Test A")
        self.patch_b = add_patch((0, 3, 1), "Connect Test B")
        self.patch_b.rotation_euler = (math.radians(60), 0, 0)
        bpy.context.view_layer.update()
        self.select_facing_segments()

    def select_facing_segments(self):
        medians_a = segment_medians(self.patch_a)
        medians_b = segment_medians(self.patch_b)
        self.segment_a, self.segment_b = min(
            ((sa, sb) for sa in medians_a for sb in medians_b),
            key=lambda pair: math.dist(medians_a[pair[0]], medians_b[pair[1]]),
        )
        bpy.ops.view3d.sp_overwrite_segment_selection(
            select_string=repr(
                [
                    (self.patch_a.name, self.segment_a, medians_a[self.segment_a]),
                    (self.patch_b.name, self.segment_b, medians_b[self.segment_b]),
                ]
            )
        )

    def single_connect_modifier(self):
        modifiers = connect_modifiers(self.patch_a)
        self.assertEqual(len(modifiers), 1, [m.name for m in modifiers])
        return modifiers[0]

    def test_connect_modifies_the_first_patch_and_creates_no_object(self):
        self.assertEqual(bpy.ops.object.sp_connect(), {"FINISHED"})

        self.assertEqual(object_names(), ["Connect Test A", "Connect Test B"])
        modifier = self.single_connect_modifier()
        self.assertEqual(modifier.node_group.name, CONNECT_NODE_GROUP)
        self.assertEqual(connect_modifiers(self.patch_b), [])
        self.assertGreater(meshed_polygon_count(self.patch_a), 0)

    def test_selection_and_options_reach_the_modifier_sockets(self):
        bpy.ops.object.sp_connect(continuity="G1", tension=2.5, invert=True)

        modifier = self.single_connect_modifier()
        self.assertEqual(socket_value(modifier, "Continuity"), "G1")
        self.assertEqual(socket_value(modifier, "Tension"), 2.5)
        self.assertTrue(socket_value(modifier, "Invert"))
        # The segments and the target come from the selection, not from the properties
        self.assertEqual(socket_value(modifier, "Self Side"), self.segment_a)
        self.assertEqual(socket_value(modifier, "Target Segment"), self.segment_b)
        self.assertFalse(socket_value(modifier, "Auto"))
        self.assertEqual(socket_value(modifier, "Target").name, "Connect Test B")

    def test_the_declared_defaults_are_the_documented_options(self):
        # A cold run restores the options from the scene properties, so those defaults are
        # what a fresh file gives an operator called without arguments.
        self.assertEqual(
            {
                prop.identifier: prop.default
                for prop in bpy.context.scene.sp_properties.bl_rna.properties
                if prop.identifier.startswith("last_connect_")
            },
            {
                "last_connect_continuity": "G3",
                "last_connect_tension": 1.0,
                "last_connect_invert": False,
            },
        )

    def test_no_argument_run_reuses_the_scene_options(self):
        bpy.ops.object.sp_connect()

        modifier = self.single_connect_modifier()
        self.assertEqual(socket_value(modifier, "Continuity"), "G1")
        self.assertEqual(socket_value(modifier, "Tension"), 2.5)
        self.assertTrue(socket_value(modifier, "Invert"))

    def test_continuity_reaches_the_connected_surface(self):
        unconnected = meshed_vertices(self.patch_a)

        bpy.ops.object.sp_connect(continuity="G0")
        g0_vertices = meshed_vertices(self.patch_a)
        self.assertEqual(len(g0_vertices), len(unconnected))
        self.assertNotEqual(sorted(g0_vertices), sorted(unconnected), "connect moved nothing")
        remove_modifier(self.patch_a, CONNECT_NODE_GROUP)
        bpy.context.view_layer.update()

        bpy.ops.object.sp_connect(continuity="G3")
        g3_vertices = meshed_vertices(self.patch_a)
        self.assertEqual(len(g3_vertices), len(g0_vertices))
        self.assertNotEqual(sorted(g3_vertices), sorted(g0_vertices), "G0 and G3 agree")

    def test_second_run_stacks_a_second_modifier_on_the_same_object(self):
        bpy.ops.object.sp_connect(continuity="G0")
        bpy.ops.object.sp_connect(continuity="G1")

        self.assertEqual(object_names(), ["Connect Test A", "Connect Test B"])
        modifiers = connect_modifiers(self.patch_a)
        self.assertEqual(
            [(m.name, socket_value(m, "Continuity")) for m in modifiers],
            [(CONNECT_NODE_GROUP, "G0"), (CONNECT_NODE_GROUP + ".001", "G1")],
        )
        self.assertGreater(meshed_polygon_count(self.patch_a), 0)

    def test_shortcut_run_reuses_the_last_options(self):
        bpy.ops.object.sp_connect(continuity="G2", tension=0.5)
        remove_modifier(self.patch_a, CONNECT_NODE_GROUP)
        bpy.context.view_layer.update()

        bpy.ops.object.sp_connect()

        modifier = self.single_connect_modifier()
        self.assertEqual(socket_value(modifier, "Continuity"), "G2")
        self.assertEqual(socket_value(modifier, "Tension"), 0.5)

    def test_without_a_segment_selection_it_reports_failure(self):
        clear_selected_segments(bpy.context)
        bpy.ops.object.select_all(action="DESELECT")
        self.assertEqual(bpy.ops.object.sp_connect(), {"CANCELLED"})
        self.assertEqual(connect_modifiers(self.patch_a), [])
        self.assertEqual(object_names(), ["Connect Test A", "Connect Test B"])

        # KNOWN DEFECT: two patches selected as objects are not enough, because execute
        # returns CANCELLED below one segment selection and its object-selection fallback
        # is unreachable. Fixing it makes this half of the test fail, which is the point.
        self.patch_a.select_set(True)
        self.patch_b.select_set(True)
        bpy.context.view_layer.objects.active = self.patch_a
        bpy.context.view_layer.update()
        self.assertEqual(bpy.ops.object.sp_connect(), {"CANCELLED"})
        self.assertEqual(connect_modifiers(self.patch_a), [])
        self.assertEqual(object_names(), ["Connect Test A", "Connect Test B"])


if __name__ == "__main__":
    unittest.main()
