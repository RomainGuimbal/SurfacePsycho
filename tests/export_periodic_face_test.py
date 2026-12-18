# Test plan :
# - 1. Export the cyclic NURBS patch stored in "tests/cyclic issue.blend" through the
#      regular STEP export, into a temporary file.
# - 2. That patch is periodic in u, so it is written as a surface closed on itself and
#      sewing merges the twin seam edges. The face wire then legitimately holds 3 edges,
#      one of them being traversed twice: the edge count alone is not a defect.
# - 3. What must not happen is a valid in-memory face turning into an invalid one when
#      the file is read back, which is what a closed surface written with the "closed"
#      flag at .F. produces.
# - 4. So: export, read the file back, and check the shape is valid, the wire is closed,
#      and the surface is still flagged periodic.
#
# Nothing is written outside a temporary folder, the blend is only read.
#
# Run : python tests/export_periodic_face_test.py

import os
import tempfile
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy

from OCP.BRep import BRep_Tool
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepTools import BRepTools
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_EDGE, TopAbs_FACE, TopAbs_WIRE
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopoDS import TopoDS

from surfacepsycho.exporter.export_final_shapes import gather_export_shapes
from surfacepsycho.exporter.export_process_cad import export_step

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_FILE = os.path.join(TESTS_DIR, "cyclic issue.blend")

# Parametric domain of the exported patch: exactly one period of u, v spans [0, 1]
EXPECTED_UV_BOUNDS = (3 / 11, 8 / 11, 0.0, 1.0)


def count(shape, shape_type) -> int:
    shapes = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape, shape_type, shapes)
    return shapes.Extent()


def single_face(shape):
    faces = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(shape, TopAbs_FACE, faces)
    return TopoDS.Face_s(faces.FindKey(1))


def single_wire(face):
    wires = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(face, TopAbs_WIRE, wires)
    return TopoDS.Wire_s(wires.FindKey(1))


def read_step(filepath):
    reader = STEPControl_Reader()
    result = reader.ReadFile(filepath)
    if result != IFSelect_RetDone:
        raise ValueError(f"Failed to read {filepath} ({result})")
    reader.TransferRoots()
    return reader.OneShape()


class PeriodicFaceExportTest(unittest.TestCase):
    """A patch closed on itself must not read back as a broken face"""

    @classmethod
    def setUpClass(cls):
        if not os.path.exists(BLEND_FILE):
            raise unittest.SkipTest(f"{BLEND_FILE} not found")
        bpy.ops.wm.open_mainfile(filepath=BLEND_FILE)

        cls.tmp_dir = tempfile.mkdtemp(prefix="sp_periodic_face_")
        cls.step_path = os.path.join(cls.tmp_dir, "periodic_face.step")
        cls.exported = export_step(
            bpy.context,
            cls.step_path,
            use_selection=False,
            scale=1000,
            sew=True,
            sew_tolerance=1e-4,
        )

        cls.memory_shape = gather_export_shapes(
            bpy.context, use_selection=False, scale=1000, sew=True, sew_tolerance=1e-4
        )

    def test_export_produces_a_file(self):
        self.assertTrue(self.exported, "export_step reported nothing to export")
        self.assertTrue(os.path.getsize(self.step_path) > 0)

    def test_in_memory_face_is_valid(self):
        self.assertTrue(
            BRepCheck_Analyzer(self.memory_shape).IsValid(),
            "the shape gathered in memory is already invalid, before any STEP writing",
        )

    def test_face_reads_back_valid(self):
        shape = read_step(self.step_path)
        analyzer = BRepCheck_Analyzer(shape)
        self.assertTrue(analyzer.IsValid(), "the face written to STEP reads back invalid")
        self.assertEqual(count(shape, TopAbs_FACE), 1)
        self.assertEqual(count(shape, TopAbs_WIRE), 1)

    def test_wire_reads_back_closed(self):
        # 3 edges, not 4: the seam edge is shared by the two sides of the loop
        face = single_face(read_step(self.step_path))
        self.assertEqual(count(face, TopAbs_EDGE), 3)
        self.assertTrue(
            BRep_Tool.IsClosed_s(single_wire(face)),
            "the wire does not close on itself",
        )

    def test_surface_stays_periodic_and_keeps_its_domain(self):
        face = single_face(read_step(self.step_path))
        surface = BRep_Tool.Surface_s(face)
        self.assertTrue(
            surface.IsUPeriodic(),
            "the surface lost its periodic flag: the writer emitted it as open",
        )
        bounds = BRepTools.UVBounds_s(face)
        for found, expected in zip(bounds, EXPECTED_UV_BOUNDS):
            self.assertAlmostEqual(found, expected, places=4)


if __name__ == "__main__":
    unittest.main()
