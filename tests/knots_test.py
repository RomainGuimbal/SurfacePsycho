# Test plan :
# - knot_tcol_from_att and get_patch_knot_and_mult read the "Knot U/V" and
#   "Multiplicity U/V" vertex attributes of a SurfacePsycho object and turn them
#   into the OCC knot and multiplicity arrays of a BSpline, which is what the
#   exporter hands to STEP.
# - 1. Pin a clamped set of knots: the trailing zeros the attribute is padded with
#   are cut, the multiplicities are kept, and nothing is appended.
# - 2. Pin the unclamped cyclic case, where `degree` extra knots and
#   multiplicities are appended: each appended knot is the last knot plus the
#   offset of the corresponding knot from the first one. Degree 1, 3 and 5.
# - 3. Pin that a cyclic and clamped set of knots is left untouched.
# - 4. Pin that get_patch_knot_and_mult reads the U and V attributes independently
#   (U cyclic here, V clamped) and returns them in the uknot, vknot, umult, vmult
#   order. The object it needs is only a holder for a mesh datablock, so it is
#   built directly in bpy.data with no scene object and no operator.
# - 5. Pin curve_range_from_type for line, circle and ellipse (the two circular
#   types are parameterized on a full turn) plus the spline types.
# - 6. is_natural_bounds accepts the four corners of the unit square in the eight
#   orders that walk the boundary (either direction, any starting corner) and
#   rejects anything else: distorted corners, a rectangle that is not the unit
#   square, a lifted boundary, an edge loop that is not 0-1-2-3-0 or is wound the
#   other way, and any vertex count other than four.
# - 7. rebound_UV is an affine remap of both coordinates, in place, with a zero
#   range axis left alone and None bounds defaulting to 0 (or to 1 for a new
#   maximum).
#
# Run with : python tests/knots_test.py

import math
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

from mathutils import Vector
from OCP.GeomAbs import (
    GeomAbs_BezierCurve,
    GeomAbs_BSplineCurve,
    GeomAbs_Circle,
    GeomAbs_Ellipse,
    GeomAbs_Line,
)
from OCP.TColStd import TColStd_HArray1OfInteger, TColStd_HArray1OfReal

from surfacepsycho.common.utils import (
    curve_range_from_type,
    get_patch_knot_and_mult,
    is_natural_bounds,
    knot_tcol_from_att,
    rebound_UV,
    tcolstd_array1_to_list,
)

SQUARE_CORNERS = {
    "bottom left": Vector((0.0, 0.0, 0.0)),
    "top left": Vector((0.0, 1.0, 0.0)),
    "top right": Vector((1.0, 1.0, 0.0)),
    "bottom right": Vector((1.0, 0.0, 0.0)),
}
SQUARE_EDGES = [(0, 1), (1, 2), (2, 3), (3, 0)]
UNIT_SQUARE = [
    SQUARE_CORNERS["bottom left"],
    SQUARE_CORNERS["top left"],
    SQUARE_CORNERS["top right"],
    SQUARE_CORNERS["bottom right"],
]


def set_attribute(mesh, name, data_type, values):
    attribute = mesh.attributes.new(name=name, type=data_type, domain="POINT")
    attribute.data.foreach_set("value", values)


class MeshHolder:
    """The only thing get_patch_knot_and_mult uses from its object is .data."""

    def __init__(self, mesh):
        self.data = mesh


class KnotTcolFromAttTest(unittest.TestCase):
    def test_clamped_knots_keep_their_multiplicities(self):
        # The attributes are padded with zeros: only the knots carrying a positive
        # multiplicity belong to the spline.
        knot, mult = knot_tcol_from_att(
            [0.0, 0.5, 1.0, 0.0, 0.0, 0.0], [4, 2, 4, 0, 0, 0], 3, True, False
        )
        self.assertIsInstance(knot, TColStd_HArray1OfReal)
        self.assertIsInstance(mult, TColStd_HArray1OfInteger)
        self.assertEqual(tcolstd_array1_to_list(knot), [0.0, 0.5, 1.0])
        self.assertEqual(tcolstd_array1_to_list(mult), [4, 2, 4])

    def test_cyclic_unclamped_knots_are_extended_by_the_degree(self):
        knots = [0.0, 2.0, 4.0, 6.0]
        for degree, expected in [(1, [8.0]), (3, [8.0, 10.0, 12.0])]:
            with self.subTest(degree=degree):
                knot, mult = knot_tcol_from_att(knots, [1, 1, 1, 1], degree, False, True)
                # Each appended knot is the last knot plus the offset of the knots
                # at index 1..degree from the first knot.
                self.assertEqual(tcolstd_array1_to_list(knot), knots + expected)
                self.assertEqual(tcolstd_array1_to_list(mult), [1] * (4 + degree))

    def test_cyclic_and_clamped_knots_are_not_extended(self):
        knot, mult = knot_tcol_from_att([0.0, 2.0, 4.0, 6.0], [1, 1, 1, 1], 3, True, True)
        self.assertEqual(tcolstd_array1_to_list(knot), [0.0, 2.0, 4.0, 6.0])
        self.assertEqual(tcolstd_array1_to_list(mult), [1, 1, 1, 1])

    def test_degree_five_cyclic_extension(self):
        knots = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0]
        mults = [2, 1, 1, 1, 1, 3]
        knot, mult = knot_tcol_from_att(knots, mults, 5, False, True)
        self.assertEqual(
            tcolstd_array1_to_list(knot), [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
        )
        # The appended multiplicities are the first `degree` ones.
        self.assertEqual(tcolstd_array1_to_list(mult), mults + [2, 1, 1, 1, 1])


class GetPatchKnotAndMultTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        self.meshes = []

    def tearDown(self):
        for mesh in self.meshes:
            bpy.data.meshes.remove(mesh)

    def make_mesh(self, u_mults, u_knots, v_mults, v_knots):
        mesh = bpy.data.meshes.new("Knot Test Mesh")
        mesh.from_pydata([(0.0, 0.0, 0.0)] * 8, [], [])
        self.meshes.append(mesh)
        set_attribute(mesh, "Multiplicity U", "INT", u_mults + [0] * (8 - len(u_mults)))
        set_attribute(mesh, "Knot U", "FLOAT", u_knots + [0.0] * (8 - len(u_knots)))
        set_attribute(mesh, "Multiplicity V", "INT", v_mults + [0] * (8 - len(v_mults)))
        set_attribute(mesh, "Knot V", "FLOAT", v_knots + [0.0] * (8 - len(v_knots)))
        return mesh

    def test_u_and_v_are_read_independently(self):
        # U is cyclic and unclamped (extended), V is clamped (kept as is).
        mesh = self.make_mesh(
            u_mults=[1, 1, 1, 1],
            u_knots=[0.0, 2.0, 4.0, 6.0],
            v_mults=[4, 2, 4],
            v_knots=[0.0, 0.5, 1.0],
        )
        u_knot, v_knot, u_mult, v_mult = get_patch_knot_and_mult(
            MeshHolder(mesh), 3, 3, False, True, True, False
        )
        self.assertEqual(
            tcolstd_array1_to_list(u_knot), [0.0, 2.0, 4.0, 6.0, 8.0, 10.0, 12.0]
        )
        self.assertEqual(tcolstd_array1_to_list(u_mult), [1, 1, 1, 1, 1, 1, 1])
        self.assertEqual(tcolstd_array1_to_list(v_knot), [0.0, 0.5, 1.0])
        self.assertEqual(tcolstd_array1_to_list(v_mult), [4, 2, 4])


class CurveRangeFromTypeTest(unittest.TestCase):
    def test_range_per_curve_type(self):
        for curve_type, expected in [
            (GeomAbs_Line, (0.0, 1.0)),
            (GeomAbs_BezierCurve, (0.0, 1.0)),
            (GeomAbs_BSplineCurve, (0.0, 1.0)),
            (GeomAbs_Circle, (0.0, 2 * math.pi)),
            (GeomAbs_Ellipse, (0.0, 2 * math.pi)),
        ]:
            with self.subTest(curve_type=curve_type):
                self.assertEqual(curve_range_from_type(curve_type), expected)


class IsNaturalBoundsTest(unittest.TestCase):
    def test_accepts_the_eight_rotations_of_the_unit_square(self):
        # The four corners of a flat unit square, walked in either direction and
        # starting from any corner: eight orders in total.
        loops = [
            ["bottom left", "top left", "top right", "bottom right"],
            ["bottom left", "bottom right", "top right", "top left"],
        ]
        for loop in loops:
            for start in range(4):
                order = loop[start:] + loop[:start]
                with self.subTest(order=order):
                    corners = [SQUARE_CORNERS[name] for name in order]
                    self.assertTrue(is_natural_bounds(corners, SQUARE_EDGES))

    def test_edge_loop_is_compared_as_a_set(self):
        corners = UNIT_SQUARE
        self.assertTrue(is_natural_bounds(corners, set(SQUARE_EDGES)))
        self.assertTrue(is_natural_bounds(corners, [(3, 0), (2, 3), (1, 2), (0, 1)]))

    def test_rejects_anything_that_is_not_the_unit_square(self):
        corners = UNIT_SQUARE
        # One corner stretched.
        stretched = list(corners)
        stretched[1] = Vector((0.0, 1.2, 0.0))
        self.assertFalse(is_natural_bounds(stretched, SQUARE_EDGES))
        # A 1 x 0.5 rectangle: the four corners are right but the unit square it is
        # not.
        squashed = [
            Vector((0.0, 0.0, 0.0)),
            Vector((0.0, 0.5, 0.0)),
            Vector((1.0, 0.5, 0.0)),
            Vector((1.0, 0.0, 0.0)),
        ]
        self.assertFalse(is_natural_bounds(squashed, SQUARE_EDGES))
        # Not flat.
        lifted = list(corners)
        lifted[0] = Vector((0.0, 0.0, 0.1))
        self.assertFalse(is_natural_bounds(lifted, SQUARE_EDGES))
        # The boundary loop misses the 2-3 edge.
        self.assertFalse(is_natural_bounds(corners, [(0, 1), (1, 2), (2, 0), (3, 0)]))
        # The loop is right but wound the other way, so the pairs are not the ones
        # the boundaries must have.
        self.assertFalse(is_natural_bounds(corners, [(1, 0), (0, 3), (3, 2), (2, 1)]))
        # Only four vertices are ever accepted.
        self.assertFalse(is_natural_bounds(corners[:3], SQUARE_EDGES))
        self.assertFalse(is_natural_bounds(corners + [Vector((0.5, 0.5, 0.0))], SQUARE_EDGES))


class ReboundUVTest(unittest.TestCase):
    def test_is_an_affine_remap_of_both_coordinates(self):
        verts = [[1.0, 0.0], [2.0, 1.0], [3.0, 2.0]]
        result = rebound_UV(verts, (1.0, 3.0, 0.0, 2.0), (0.0, 10.0, 5.0, 6.0))
        # The current range is mapped onto the new one, in place.
        self.assertIs(result, verts)
        self.assertEqual(result, [[0.0, 5.0], [5.0, 5.5], [10.0, 6.0]])
        # Equally spaced inputs stay equally spaced on both axes.
        self.assertEqual(
            [(b[0] - a[0], b[1] - a[1]) for a, b in zip(result, result[1:])],
            [(5.0, 0.5), (5.0, 0.5)],
        )

    def test_two_remaps_compose_like_a_single_one(self):
        first = rebound_UV([[0.0, 0.25], [0.5, 1.0]], (0.0, 1.0, 0.0, 1.0), (0.0, 2.0, 0.0, 2.0))
        twice = rebound_UV(first, (0.0, 2.0, 0.0, 2.0), (0.0, 10.0, 0.0, 10.0))
        once = rebound_UV([[0.0, 0.25], [0.5, 1.0]], (0.0, 1.0, 0.0, 1.0), (0.0, 10.0, 0.0, 10.0))
        self.assertEqual(twice, once)

    def test_a_zero_range_axis_is_left_alone(self):
        # A zero range is ignored on purpose, so u is not touched.
        verts = [[2.0, 5.0], [7.0, 6.0]]
        result = rebound_UV(verts, (2.0, 2.0, 5.0, 6.0), (0.0, 4.0, 0.0, 8.0))
        self.assertEqual(result, [[2.0, 0.0], [7.0, 8.0]])
        # All None current bounds are read as a zero range on both axes.
        result = rebound_UV([[2.0, 5.0]], (None, None, None, None), (0.0, 4.0, 0.0, 8.0))
        self.assertEqual(result, [[2.0, 5.0]])

    def test_none_bounds_default_to_zero_and_one(self):
        # A None current minimum is a 0.0 minimum, so the range is 4 - 0.
        result = rebound_UV([[0.0, 0.0], [4.0, 1.0]], (None, 4.0, 0.0, 1.0), (0.0, 1.0, 0.0, 1.0))
        self.assertEqual(result, [[0.0, 0.0], [1.0, 1.0]])
        # A None new bound is 0.0 for a minimum and 1.0 for a maximum.
        result = rebound_UV([[1.0, 0.5]], (0.0, 2.0, 0.0, 1.0), (None, None, None, None))
        self.assertEqual(result, [[0.5, 0.5]])


if __name__ == "__main__":
    unittest.main()
