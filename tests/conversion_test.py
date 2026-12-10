# Test plan :
# - 1. Add a Bezier patch, then ask object.sp_psychopatch_to_bl_nurbs to convert it.
#      The operator reads its control net through Mesh.ge, which this bpy build does
#      not provide, so the call raises and leaves the scene untouched. That is pinned
#      first because it is the state the forward direction is in.
# - 2. Build the internal NURBS surface with the operator's own recipe (same primitive,
#      same spline setup, same make_segment call, only the Mesh.ge reads replaced by
#      Mesh.attributes): the four NURBS splines holding the rows of the net merge into
#      one spline of point_count_u/v 4 with order 4 (degree 3), still holding the four
#      by four control net of the patch, positions and spacing unchanged.
# - 3. Deform the patch control net so the surface becomes asymmetric, convert it to the
#      internal NURBS surface, then run object.sp_bl_nurbs_to_psychopatch: the new patch
#      evaluates to the same surface as the original, vertex for vertex, both ways.
# - 4. The new patch inherits the world matrix of the surface it came from, is selected
#      and active, and carries one pinned mesher.
# - 5. A non Bezier spline converts to a "Nurbs Patch": the spline order and endpoint
#      flags become Degree U/V and Clamp U/V, and the control net of the surface is
#      copied verbatim into the patch mesh.
# - 6. A whole round trip leaves three objects, each linked to the scene and used once:
#      no orphan is left behind.
#
# Run with : python tests/conversion_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import math
import unittest

import numpy as np

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

from mathutils import Vector

from surfacepsycho.common.modifier_utils import get_modifier_value
from surfacepsycho.common.utils import read_attribute_by_name


def add_bezier_patch():
    bpy.ops.object.sp_add_bezier_patch(degree_u=3, degree_v=3)
    return bpy.context.object


def control_net(patch):
    """Counts and world space control points of a patch."""
    evaluated = patch.evaluated_get(bpy.context.evaluated_depsgraph_get())
    counts = read_attribute_by_name(evaluated, "CP_count", 2)
    u_count, v_count = (int(c) for c in counts)
    points = read_attribute_by_name(evaluated, "CP_any_order_surf", u_count * v_count)
    return u_count, v_count, points


def evaluated_points(obj):
    """World space vertices of the mesh obj evaluates to."""
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    matrix = obj.matrix_world
    return np.array([tuple(matrix @ vertex.co) for vertex in evaluated.data.vertices])


def largest_gap(points, others):
    """Largest gap between a point of one cloud and its nearest point in the other."""
    distances = np.linalg.norm(points[:, None, :] - others[None, :, :], axis=2)
    return float(distances.min(axis=1).max())


def new_nurbs_surface():
    """Add a NURBS surface primitive and drop the default control net it comes with."""
    bpy.ops.surface.primitive_nurbs_surface_surface_add(
        enter_editmode=True, align="WORLD", location=(0, 0, 0), scale=(1, 1, 1)
    )
    bpy.ops.curve.delete(type="VERT")
    return bpy.context.active_object


def add_spline_rows(surface, rows, use_bezier):
    """One NURBS spline per row of a control net, as the conversion operator does."""
    splines = surface.data.splines
    for row in rows:
        spline = splines.new("NURBS")
        spline.points.add(len(row) - 1)
        spline.use_endpoint_u = True
        spline.use_endpoint_v = True
        spline.use_bezier_u = use_bezier
        spline.use_bezier_v = use_bezier
        for point, coords in zip(spline.points, row):
            point.co = (coords[0], coords[1], coords[2], 1)
    for spline in splines:
        for point in spline.points:
            point.select = True


def merge_spline_rows(surface, order_u, order_v):
    """Fuse the spline rows of a NURBS surface into one surface spline."""
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.curve.make_segment()
    spline = surface.data.splines[0]
    spline.order_u = order_u
    spline.order_v = order_v
    bpy.ops.object.editmode_toggle()


def internal_nurbs_from_patch(patch):
    """What object.sp_psychopatch_to_bl_nurbs builds out of a Bezier patch.

    Same calls as the operator, with its Mesh.ge reads replaced by Mesh.attributes
    (see the first test), and its order assignment kept as written: order_u gets
    the spline count, order_v the points per spline.
    """
    u_count, v_count, points = control_net(patch)
    rows = [points[v * u_count : (v + 1) * u_count] for v in range(v_count)]
    surface = new_nurbs_surface()
    add_spline_rows(surface, rows, use_bezier=True)
    merge_spline_rows(surface, min(v_count, 6), min(u_count, 6))
    return surface


def convert_to_patch(surface):
    """Run object.sp_bl_nurbs_to_psychopatch on surface and return the new object."""
    bpy.ops.object.select_all(action="DESELECT")
    surface.select_set(True)
    bpy.context.view_layer.objects.active = surface
    bpy.ops.object.sp_bl_nurbs_to_psychopatch()
    return bpy.context.view_layer.objects.active


def mesher_modifier(obj):
    """The single node group modifier obj carries, or None."""
    modifiers = [m for m in obj.modifiers if m.type == "NODES" and m.node_group]
    if len(modifiers) != 1:
        return None
    return modifiers[0]


def deform_control_net(patch):
    """Move three control points around so the patch is no longer symmetric."""
    offsets = {
        5: (0.0, 0.0, 0.6),
        6: (0.3, 0.0, 0.4),
        11: (0.0, -0.2, 0.5),
    }
    mesh = patch.data
    for index, offset in offsets.items():
        mesh.vertices[index].co += Vector(offset)
    mesh.update()


class ConversionTest(unittest.TestCase):
    def setUp(self):
        clear_scene()

    def test_forward_operator_fails_on_the_missing_mesh_geometry(self):
        # KNOWN DEFECT: the operator reads ob.data.ge.attributes and a Mesh has no .ge, so
        # the Psychopatch to NURBS conversion raises on every SurfacePsycho object. Fixing
        # it makes this test fail, which is the point; the round trip below then becomes a
        # test of the operator instead of a test of this file's copy of it.
        patch = add_bezier_patch()

        with self.assertRaises(RuntimeError) as caught:
            bpy.ops.object.sp_psychopatch_to_bl_nurbs()

        self.assertIn("has no attribute 'ge'", str(caught.exception))
        self.assertEqual([o.name for o in bpy.data.objects], [patch.name])
        self.assertEqual([o.type for o in bpy.data.objects], ["MESH"])

    def test_internal_nurbs_keeps_the_degree_and_the_control_net(self):
        patch = add_bezier_patch()
        u_count, v_count, points = control_net(patch)
        self.assertEqual((u_count, v_count), (4, 4))

        surface = internal_nurbs_from_patch(patch)

        self.assertEqual(len(surface.data.splines), 1)
        spline = surface.data.splines[0]
        self.assertEqual((spline.point_count_u, spline.point_count_v), (4, 4))
        self.assertEqual((spline.order_u, spline.order_v), (4, 4))
        self.assertEqual(spline.order_u - 1, 3)
        self.assertTrue(spline.use_bezier_u)
        self.assertTrue(spline.use_bezier_v)
        # Same control points, same spacing: the corners of the net and the points
        # in between are all there, only their order in the flat point list differs.
        nurbs_points = sorted(
            tuple(round(c, 5) for c in p.co[0:3]) for p in spline.points
        )
        net_points = sorted(tuple(round(float(c), 5) for c in p) for p in points)
        self.assertEqual(nurbs_points, net_points)
        self.assertEqual(nurbs_points[0], (-1.0, -1.0, 0.0))
        self.assertEqual(nurbs_points[-1], (1.0, 1.0, 0.0))

    def test_round_trip_reproduces_the_evaluated_surface(self):
        patch = add_bezier_patch()
        deform_control_net(patch)
        original = evaluated_points(patch)

        converted = convert_to_patch(internal_nurbs_from_patch(patch))
        round_tripped = evaluated_points(converted)

        self.assertEqual(converted.name, "Bezier Patch.001")
        self.assertEqual(len(round_tripped), len(original))
        self.assertLess(largest_gap(original, round_tripped), 1e-4)
        self.assertLess(largest_gap(round_tripped, original), 1e-4)

    def test_new_patch_inherits_the_transform_and_gets_a_mesher(self):
        surface = internal_nurbs_from_patch(add_bezier_patch())
        surface.location = (1.0, 2.0, 3.0)
        surface.rotation_euler = (0.0, 0.0, math.radians(25.0))
        bpy.context.view_layer.update()

        converted = convert_to_patch(surface)

        self.assertEqual(converted.matrix_world, surface.matrix_world)
        self.assertIs(bpy.context.view_layer.objects.active, converted)
        self.assertTrue(converted.select_get())
        self.assertFalse(surface.select_get())
        modifier = mesher_modifier(converted)
        self.assertIsNotNone(modifier)
        self.assertEqual(modifier.node_group.name, "SP - Bezier Patch Meshing")
        self.assertTrue(modifier.use_pin_to_last)
        self.assertFalse(get_modifier_value(modifier, "Control Polygon"))

    def test_a_nurbs_spline_becomes_a_nurbs_patch(self):
        rows = [
            [(0, 0, 0), (1, 0, 0), (2, 0, 0)],
            [(0, 1, 0), (1, 1, 0.5), (2, 1, 0)],
            [(0, 2, 0), (1, 2, 1), (2, 2, 0)],
            [(0, 3, 0), (1, 3, 0.5), (2, 3, 0)],
            [(0, 4, 0), (1, 4, 0), (2, 4, 0)],
        ]
        surface = new_nurbs_surface()
        add_spline_rows(surface, rows, use_bezier=False)
        merge_spline_rows(surface, order_u=3, order_v=2)
        spline = surface.data.splines[0]
        spline.use_endpoint_u = False
        spline.use_endpoint_v = True

        patch = convert_to_patch(surface)

        self.assertEqual(patch.name, "Nurbs Patch")
        self.assertEqual(len(patch.data.vertices), 15)
        self.assertEqual(len(patch.data.polygons), 8)
        modifier = mesher_modifier(patch)
        self.assertEqual(modifier.node_group.name, "SP - NURBS Patch Meshing")
        self.assertEqual(get_modifier_value(modifier, "Degree U"), 2)
        self.assertEqual(get_modifier_value(modifier, "Degree V"), 1)
        self.assertFalse(get_modifier_value(modifier, "Clamp U"))
        self.assertTrue(get_modifier_value(modifier, "Clamp V"))
        # The control net is copied verbatim, point for point and in surface order.
        spline_points = [tuple(round(c, 5) for c in p.co[0:3]) for p in spline.points]
        patch_points = [tuple(round(c, 5) for c in v.co) for v in patch.data.vertices]
        self.assertEqual(patch_points, spline_points)
        expected = sorted(tuple(float(c) for c in co) for row in rows for co in row)
        self.assertEqual(sorted(patch_points), expected)

    def test_round_trip_leaves_no_orphan_object(self):
        patch = add_bezier_patch()
        surface = internal_nurbs_from_patch(patch)
        converted = convert_to_patch(surface)

        self.assertEqual(
            sorted(o.name for o in bpy.data.objects),
            sorted([patch.name, surface.name, converted.name]),
        )
        for obj in bpy.data.objects:
            self.assertIn(obj.name, bpy.context.scene.objects)
            self.assertEqual(obj.users, 1)
            self.assertEqual(obj.data.users, 1)


if __name__ == "__main__":
    unittest.main()
