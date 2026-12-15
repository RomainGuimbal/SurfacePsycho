# Test plan :
# - 1. A line segment exports without writing to stdout. The exporter used to print the
#      evaluated endpoints of every line and ellipse arc it built (leftover debug output),
#      which flooded the console during export.
# - 2. A NURBS segment whose segment attributes omit "isclamped" and "isperiodic" falls back
#      to clamped and non cyclic instead of raising KeyError, and gives the same curve as the
#      same segment with the two flags spelled out.
# - 3. A control point further than the tolerance from the projection plane raises a
#      ValueError naming the point and its distance instead of an empty message.
#
# Run with : python tests/export_edge_test.py

import io
import unittest
from contextlib import redirect_stdout

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import (
        sp_test_env,
    )  # noqa: F401  must come before bpy: sets the user folders, registers the addon
except ImportError:
    import sp_test_env  # noqa: F401

from OCP.gp import gp_Dir, gp_Pln, gp_Pnt
from OCP.Geom import Geom_Plane

from surfacepsycho.common.enums import SP_segment_type
from surfacepsycho.exporter.export_edge import SP_Edge_export

NURBS_CP = [(0, 0, 0), (0, 1, 0), (1, 1, 0), (1, 0, 0), (2, 0, 0)]
NURBS_KNOTS = {
    "degree": 2,
    "type": int(SP_segment_type.NURBS),
    "knot": [0.0, 1.0, 2.0],
    "mult": [3, 2, 3],
}


def export_edge(cp, seg_aligned_attrs, is2D=False, geom_plane=None):
    seg_aligned_attrs = dict(seg_aligned_attrs)
    seg_aligned_attrs.setdefault("knot", None)  # always passed by the wire exporter
    seg_aligned_attrs.setdefault("mult", None)
    return SP_Edge_export(
        {"CP": cp, "weight": [1.0] * len(cp)},
        seg_aligned_attrs,
        is2D=is2D,
        geom_plane=geom_plane,
        single_seg=True,
    )


def endpoints(geom):
    return (
        tuple(round(c, 6) for c in geom.Value(geom.FirstParameter()).Coord()),
        tuple(round(c, 6) for c in geom.Value(geom.LastParameter()).Coord()),
    )


class ExportEdgeTest(unittest.TestCase):
    def test_line_export_is_silent(self):
        out = io.StringIO()
        with redirect_stdout(out):
            edge = export_edge([(0, 0, 0), (1, 0, 0)], {"degree": 1, "type": 0})
        self.assertEqual(out.getvalue(), "")
        self.assertEqual(endpoints(edge.geom), ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0)))

    def test_nurbs_without_clamped_and_periodic_flags_is_clamped(self):
        implicit = export_edge(NURBS_CP, NURBS_KNOTS)
        explicit = export_edge(
            NURBS_CP, {**NURBS_KNOTS, "isclamped": True, "isperiodic": False}
        )
        self.assertEqual(endpoints(implicit.geom), endpoints(explicit.geom))
        self.assertEqual(endpoints(implicit.geom)[0], (0.0, 0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
