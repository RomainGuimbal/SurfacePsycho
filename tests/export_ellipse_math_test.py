# Test plan :
# - export_ellipse rebuilds a gp_Elips2d from a center and two points that lie on
#   the ellipse: it forms the Gram matrix of the two point vectors, takes the
#   eigen decomposition of that symmetric 2x2 matrix, and uses the square roots of
#   the eigenvalues as the semi axes and the eigenvectors as the axis directions.
# - 1. Pin a_transpose_mult_a_2x2 against the scalar products of the two vectors,
#      and eigen_val_2x2 against hand computed eigenvalues plus the trace and
#      determinant invariants.
# - 2. Pin eigen_vec_2x2 : each returned vector is an eigenvector of its
#      eigenvalue, the two are orthogonal, they are not normalized, and the
#      diagonal (b == c == 0) branch returns the coordinate axes.
# - 3. Pin ellipse_info : the semi axes agree with the eigenvalues of the Gram
#      matrix built by hand (sum = trace, product = |det|), and the directions are
#      the orthogonal eigenvectors.
# - 4. Pin that an ellipse built from a center and two points passes through both
#      points, checked with the implicit equation and with the exact parameter of
#      Geom2d_Ellipse (gp_Elips2d has no evaluator of its own).
# - 5. Swapping the two points must give exactly the same ellipse (the Gram matrix
#      is invariant under a permutation of the rows), and a nearly degenerate
#      input must still pass through its points.
# - 6. rotation_from_vectors on a generic, a parallel and an anti parallel pair.
#      The anti parallel one takes an axis perpendicular to the base vector, since
#      Z itself does not carry a Z vector onto its opposite.
#
# Run with : python tests/export_ellipse_math_test.py

import math
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
except ImportError:
    import sp_test_env  # noqa: F401

from OCP.Geom2d import Geom2d_Ellipse
from OCP.gp import gp_Pnt2d, gp_Vec

from surfacepsycho.exporter.export_ellipse import (
    a_transpose_mult_a_2x2,
    eigen_val_2x2,
    eigen_vec_2x2,
    ellipse_info,
    gp_Elips2d_from_3_points,
    rotation_from_vectors,
)


def dot(u, w):
    return sum(a * b for a, b in zip(u, w))


def ellipse_frame(ellipse):
    """((x, y) of the center, unit x axis, unit y axis, (major, minor) radius)."""
    x_direction = ellipse.XAxis().Direction()
    y_direction = ellipse.YAxis().Direction()
    return (
        (ellipse.Location().X(), ellipse.Location().Y()),
        (x_direction.X(), x_direction.Y()),
        (y_direction.X(), y_direction.Y()),
        (ellipse.MajorRadius(), ellipse.MinorRadius()),
    )


def implicit_value(ellipse, point):
    """(u / a)^2 + (v / b)^2 - 1 of point in the ellipse frame: 0 means on the curve."""
    (center_x, center_y), (x_x, x_y), (y_x, y_y), (a, b) = ellipse_frame(ellipse)
    dx, dy = point.X() - center_x, point.Y() - center_y
    u = dx * x_x + dy * x_y
    v = dx * y_x + dy * y_y
    return (u / a) ** 2 + (v / b) ** 2 - 1.0


def parameter_on_curve(ellipse, point):
    """Parameter t such that Geom2d_Ellipse(ellipse).Value(t) is point."""
    (center_x, center_y), (x_x, x_y), (y_x, y_y), (a, b) = ellipse_frame(ellipse)
    dx, dy = point.X() - center_x, point.Y() - center_y
    u = dx * x_x + dy * x_y
    v = dx * y_x + dy * y_y
    return math.atan2(v / b, u / a)


class GramMatrixAndEigenTest(unittest.TestCase):
    def test_a_transpose_mult_a_matches_the_scalar_products(self):
        for x1, y1, x2, y2 in [
            (3, 1, 2, 5),
            (1, 0, 0, 1),
            (1.3, 2.4, -1.6, 1.7),
            (-2, 0.5, 0.5, 3),
        ]:
            with self.subTest(point=(x1, y1, x2, y2)):
                m00, m01, m11 = a_transpose_mult_a_2x2(x1, y1, x2, y2)
                # A = [[x1, y1], [x2, y2]], so A^T A is the Gram matrix of its rows.
                self.assertAlmostEqual(m00, dot((x1, x2), (x1, x2)))
                self.assertAlmostEqual(m01, dot((x1, x2), (y1, y2)))
                self.assertAlmostEqual(m11, dot((y1, y2), (y1, y2)))

    def test_eigen_val_2x2_hand_values(self):
        self.assertEqual(eigen_val_2x2(2, 1, 2), (3.0, 1.0))
        self.assertEqual(eigen_val_2x2(4, 0, 1), (4.0, 1.0))

        a, bc, d = 4.25, 0.4, 8.65
        lambda1, lambda2 = eigen_val_2x2(a, bc, d)
        # The eigenvalues of [[a, bc], [bc, d]] sum to the trace and multiply to
        # the determinant.
        self.assertAlmostEqual(lambda1 + lambda2, a + d)
        self.assertAlmostEqual(lambda1 * lambda2, a * d - bc * bc)
        self.assertGreater(lambda1, lambda2)
        # Closed form, with det = 4.25 * 8.65 - 0.4^2 = 36.6025.
        half_trace = (a + d) / 2
        root = math.sqrt(half_trace**2 - (a * d - bc * bc))
        self.assertAlmostEqual(lambda1, half_trace + root)
        self.assertAlmostEqual(lambda2, half_trace - root)

    def test_eigen_vec_2x2_are_orthogonal_eigenvectors(self):
        a, bc, d = 4.25, 0.4, 8.65
        lambda1, lambda2 = eigen_val_2x2(a, bc, d)
        x1, y1, x2, y2 = eigen_vec_2x2(lambda1, lambda2, a, bc, bc, d)
        # [[a, bc], [bc, d]] . v == lambda . v
        self.assertAlmostEqual(a * x1 + bc * y1, lambda1 * x1)
        self.assertAlmostEqual(bc * x1 + d * y1, lambda1 * y1)
        self.assertAlmostEqual(a * x2 + bc * y2, lambda2 * x2)
        self.assertAlmostEqual(bc * x2 + d * y2, lambda2 * y2)
        self.assertAlmostEqual(x1 * x2 + y1 * y2, 0.0)
        # The vectors are not normalized: gp_Dir2d normalizes them on the way in.
        self.assertAlmostEqual(math.hypot(x1, y1), math.hypot(0.4, lambda1 - a))
        self.assertGreater(math.hypot(x1, y1), 1.0)

    def test_eigen_vec_2x2_diagonal_matrix_gives_the_axes(self):
        # a > d: the larger eigenvalue is a and its eigenvector is x.
        self.assertEqual(eigen_vec_2x2(4.0, 1.0, 4.0, 0.0, 0.0, 1.0), (1.0, 0.0, 0.0, 1.0))
        # a < d: the larger eigenvalue is d, so the first eigenvector is y.
        self.assertEqual(eigen_vec_2x2(4.0, 1.0, 1.0, 0.0, 0.0, 4.0), (0.0, 3.0, -3.0, 0.0))


class EllipseInfoTest(unittest.TestCase):
    def test_semi_axes_match_the_gram_matrix(self):
        x1, y1, x2, y2 = 1.3, 2.4, -1.6, 1.7
        radius_a, radius_b, _, _, _, _ = ellipse_info(x1, y1, x2, y2)
        m00 = dot((x1, x2), (x1, x2))  # 4.25
        m01 = dot((x1, x2), (y1, y2))  # 0.4
        m11 = dot((y1, y2), (y1, y2))  # 8.65
        trace = m00 + m11  # 12.9
        det = m00 * m11 - m01 * m01  # 36.6025
        self.assertAlmostEqual(radius_a**2 + radius_b**2, trace)
        self.assertAlmostEqual(radius_a * radius_b, math.sqrt(det))
        # The product of the semi axes is also |det A| = |x1 * y2 - x2 * y1| = 6.05.
        self.assertAlmostEqual(radius_a * radius_b, abs(x1 * y2 - x2 * y1))
        self.assertAlmostEqual(radius_a, 2.947213595499958)
        self.assertAlmostEqual(radius_b, 2.052786404500042)
        self.assertGreater(radius_a, radius_b)

    def test_directions_are_the_orthogonal_eigenvectors(self):
        x1, y1, x2, y2 = 1.3, 2.4, -1.6, 1.7
        radius_a, radius_b, dir_a_x, dir_a_y, dir_b_x, dir_b_y = ellipse_info(
            x1, y1, x2, y2
        )
        m00 = dot((x1, x2), (x1, x2))
        m01 = dot((x1, x2), (y1, y2))
        m11 = dot((y1, y2), (y1, y2))
        # v^T M v == lambda * v^T v, the scalar form of M v == lambda v.
        norm_a = dir_a_x**2 + dir_a_y**2
        self.assertAlmostEqual(
            m00 * dir_a_x**2 + 2 * m01 * dir_a_x * dir_a_y + m11 * dir_a_y**2,
            radius_a**2 * norm_a,
        )
        norm_b = dir_b_x**2 + dir_b_y**2
        self.assertAlmostEqual(
            m00 * dir_b_x**2 + 2 * m01 * dir_b_x * dir_b_y + m11 * dir_b_y**2,
            radius_b**2 * norm_b,
        )
        self.assertAlmostEqual(dir_a_x * dir_b_x + dir_a_y * dir_b_y, 0.0)

    def test_axis_aligned_vectors_keep_their_axes(self):
        # vec1 = (2, 0), vec2 = (0, 1): a 2 x 1 ellipse with the major axis on x.
        self.assertEqual(ellipse_info(2, 0, 0, 1), (2.0, 1.0, 1.0, 0.0, 0.0, 1.0))
        # Swapping the roles of the two axes keeps the semi axes, the major one
        # stays first and its direction becomes (0, 3), i.e. y.
        self.assertEqual(ellipse_info(0, 2, 1, 0), (2.0, 1.0, 0.0, 3.0, -3.0, 0.0))


class EllipseFromThreePointsTest(unittest.TestCase):
    def test_axis_aligned_ellipse_passes_through_its_points(self):
        ellipse = gp_Elips2d_from_3_points(
            gp_Pnt2d(0.0, 0.0), gp_Pnt2d(2.0, 0.0), gp_Pnt2d(0.0, 1.0)
        )
        self.assertEqual(ellipse_frame(ellipse), ((0.0, 0.0), (1.0, 0.0), (-0.0, 1.0), (2.0, 1.0)))
        point_a = gp_Pnt2d(2.0, 0.0)
        point_b = gp_Pnt2d(0.0, 1.0)
        self.assertAlmostEqual(implicit_value(ellipse, point_a), 0.0, delta=1e-12)
        self.assertAlmostEqual(implicit_value(ellipse, point_b), 0.0, delta=1e-12)
        # Geom2d_Ellipse parameterizes 0 at center + major radius on the x axis.
        curve = Geom2d_Ellipse(ellipse)
        self.assertAlmostEqual(curve.Value(0.0).X(), 2.0, delta=1e-12)
        self.assertAlmostEqual(curve.Value(0.0).Y(), 0.0, delta=1e-12)
        self.assertAlmostEqual(curve.Value(math.pi / 2).X(), 0.0, delta=1e-12)
        self.assertAlmostEqual(curve.Value(math.pi / 2).Y(), 1.0, delta=1e-12)

    def test_generic_ellipse_passes_through_its_points(self):
        center = gp_Pnt2d(1.0, -2.0)
        point_a = gp_Pnt2d(2.3, 0.4)
        point_b = gp_Pnt2d(-0.6, -0.3)
        ellipse = gp_Elips2d_from_3_points(center, point_a, point_b)
        location, _, _, _ = ellipse_frame(ellipse)
        self.assertEqual(location, (1.0, -2.0))
        curve = Geom2d_Ellipse(ellipse)
        for point in (point_a, point_b):
            with self.subTest(point=(point.X(), point.Y())):
                self.assertAlmostEqual(implicit_value(ellipse, point), 0.0, delta=1e-12)
                on_curve = curve.Value(parameter_on_curve(ellipse, point))
                self.assertAlmostEqual(on_curve.X(), point.X(), delta=1e-12)
                self.assertAlmostEqual(on_curve.Y(), point.Y(), delta=1e-12)

    def test_swapping_the_two_points_gives_the_same_ellipse(self):
        center = gp_Pnt2d(1.0, -2.0)
        point_a = gp_Pnt2d(2.3, 0.4)
        point_b = gp_Pnt2d(-0.6, -0.3)
        self.assertEqual(
            ellipse_frame(gp_Elips2d_from_3_points(center, point_a, point_b)),
            ellipse_frame(gp_Elips2d_from_3_points(center, point_b, point_a)),
        )

    def test_nearly_degenerate_points_stay_on_the_ellipse(self):
        center = gp_Pnt2d(0.0, 0.0)
        point_a = gp_Pnt2d(3.0, 0.001)
        point_b = gp_Pnt2d(6.0, 0.0)
        ellipse = gp_Elips2d_from_3_points(center, point_a, point_b)
        # Almost collinear with the center: the minor axis collapses but stays
        # positive, at 0.000894427, which keeps gp_Elips2d constructible.
        self.assertAlmostEqual(ellipse.MinorRadius(), 0.0008944271902680156, delta=1e-15)
        self.assertGreater(ellipse.MinorRadius(), 0.0)
        curve = Geom2d_Ellipse(ellipse)
        for point in (point_a, point_b):
            with self.subTest(point=(point.X(), point.Y())):
                on_curve = curve.Value(parameter_on_curve(ellipse, point))
                self.assertAlmostEqual(on_curve.X(), point.X(), delta=1e-8)
                self.assertAlmostEqual(on_curve.Y(), point.Y(), delta=1e-8)

    def test_exactly_collinear_points_give_a_flat_ellipse(self):
        # A zero minor radius is accepted by gp_Elips2d, so this does not raise;
        # the major radius is the norm of the furthest point, hypot(1, 2).
        ellipse = gp_Elips2d_from_3_points(
            gp_Pnt2d(0.0, 0.0), gp_Pnt2d(1.0, 0.0), gp_Pnt2d(2.0, 0.0)
        )
        self.assertEqual(ellipse.MinorRadius(), 0.0)
        self.assertAlmostEqual(ellipse.MajorRadius(), math.hypot(1.0, 2.0))


class RotationFromVectorsTest(unittest.TestCase):
    def test_maps_the_from_vector_onto_the_to_vector(self):
        from_vector = gp_Vec(1.0, 0.0, 0.0)
        to_vector = gp_Vec(0.0, 1.0, 0.0)
        axis, angle = rotation_from_vectors(from_vector, to_vector)
        direction = axis.Direction()
        # The axis is the cross product, perpendicular to both vectors.
        self.assertAlmostEqual(direction.X(), 0.0, delta=1e-12)
        self.assertAlmostEqual(direction.Y(), 0.0, delta=1e-12)
        self.assertAlmostEqual(direction.Z(), 1.0, delta=1e-12)
        self.assertAlmostEqual(angle, math.pi / 2, delta=1e-12)
        rotated = from_vector.Rotated(axis, angle)
        self.assertAlmostEqual(rotated.X(), to_vector.X(), delta=1e-12)
        self.assertAlmostEqual(rotated.Y(), to_vector.Y(), delta=1e-12)
        self.assertAlmostEqual(rotated.Z(), to_vector.Z(), delta=1e-12)

    def test_parallel_vectors_fall_back_to_the_z_axis_with_a_zero_angle(self):
        axis, angle = rotation_from_vectors(gp_Vec(1.0, 2.0, 3.0), gp_Vec(2.0, 4.0, 6.0))
        self.assertEqual(angle, 0.0)
        direction = axis.Direction()
        self.assertEqual((direction.X(), direction.Y(), direction.Z()), (0.0, 0.0, 1.0))
        rotated = gp_Vec(1.0, 2.0, 3.0).Rotated(axis, angle)
        self.assertAlmostEqual(rotated.X(), 1.0, delta=1e-12)
        self.assertAlmostEqual(rotated.Y(), 2.0, delta=1e-12)
        self.assertAlmostEqual(rotated.Z(), 3.0, delta=1e-12)

    def test_anti_parallel_z_vectors_use_a_perpendicular_axis(self):
        """(0, 0, 1) -> (0, 0, -1) has no cross product, and Z is not perpendicular
        to the base vector here, so the fallback axis has to be Y to carry the
        vector onto its opposite."""
        axis, angle = rotation_from_vectors(gp_Vec(0.0, 0.0, 1.0), gp_Vec(0.0, 0.0, -1.0))
        direction = axis.Direction()
        self.assertAlmostEqual(direction.X(), 0.0, delta=1e-12)
        self.assertAlmostEqual(abs(direction.Y()), 1.0, delta=1e-12)
        self.assertAlmostEqual(direction.Z(), 0.0, delta=1e-12)
        rotated = gp_Vec(0.0, 0.0, 1.0).Rotated(axis, angle)
        self.assertAlmostEqual(rotated.Z(), -1.0, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
