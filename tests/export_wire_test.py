# Test plan :
# - 1. Open the .blend given by the caller.
# - 2. Export every SurfacePsycho object it holds, one at a time, through the same
#      function the exporter uses (blender_object_simple_to_topods_shape).
# - 3. When OCC refuses to assemble a wire, report what the wire builder was given:
#      the endpoint positions of every edge, the gap between consecutive edges and
#      the error OCC returned. The exporter only raises a RuntimeError, which says
#      nothing about where the wire breaks.
#
# Set BLEND_FILE below to the .blend you want to export, then run
# : python tests/export_wire_test.py
#
# With BLEND_FILE left empty the export test is skipped: there is nothing to check
# without a scene. Nothing is written, the blend is only read.

import unittest
from unittest import mock

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy

from mathutils import Vector
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
from OCP.TopAbs import TopAbs_EDGE, TopAbs_VERTEX
from OCP.TopExp import TopExp
from OCP.TopTools import TopTools_IndexedMapOfShape
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt

from surfacepsycho.common.enums import SP_obj_type
from surfacepsycho.common.utils import sp_type_of_object
from surfacepsycho.exporter import export_wire
from surfacepsycho.exporter.export_final_shapes import (
    blender_object_simple_to_topods_shape,
)

# The .blend to export. Set it here.
BLEND_FILE = "tests/oriented_wire_precision_test.blend"

# Objects blender_object_simple_to_topods_shape accepts
EXPORTABLE_TYPES = {
    SP_obj_type.PLANE,
    SP_obj_type.CYLINDER,
    SP_obj_type.CONE,
    SP_obj_type.SPHERE,
    SP_obj_type.TORUS,
    SP_obj_type.BEZIER_SURFACE,
    SP_obj_type.BSPLINE_SURFACE,
    SP_obj_type.SURFACE_OF_REVOLUTION,
    SP_obj_type.SURFACE_OF_EXTRUSION,
    SP_obj_type.CURVE,
}


class RecordingMakeWire(BRepBuilderAPI_MakeWire):
    """MakeWire that keeps the shapes it was given, so a failure can be reported"""

    instances = []

    def __init__(self, *args):
        super().__init__(*args)
        self.added = []
        RecordingMakeWire.instances.append(self)

    def Add(self, shape, *args):
        self.added.append(shape)
        super().Add(shape, *args)


def edge_endpoints(topods_edge) -> list[Vector]:
    """Vertex positions of an edge. OCC does not promise their order."""
    vertices = TopTools_IndexedMapOfShape()
    TopExp.MapShapes_s(topods_edge, TopAbs_VERTEX, vertices)
    points = []
    for i in range(1, vertices.Extent() + 1):
        pnt = BRep_Tool.Pnt_s(TopoDS.Vertex_s(vertices.FindKey(i)))
        points.append(Vector((pnt.X(), pnt.Y(), pnt.Z())))
    return points


def format_points(points) -> str:
    return "[" + ", ".join(str(tuple(round(c, 6) for c in p)) for p in points) + "]"


def describe_wire(builder) -> str:
    """Endpoints of every edge of a failed wire, and the gap between consecutive ones"""
    edges = [s for s in builder.added if s.ShapeType() == TopAbs_EDGE]
    lines = [f"failed wire holds {len(edges)} edges:"]
    points_per_edge = [edge_endpoints(TopoDS.Edge_s(e)) for e in edges]
    for i, points in enumerate(points_per_edge):
        lines.append(f"  edge {i}: {format_points(points)}")
    for i in range(len(points_per_edge) - 1):
        start, end = points_per_edge[i], points_per_edge[i + 1]
        if not start or not end:
            continue
        gap = min((a - b).length for a in start for b in end)
        lines.append(f"  junction {i}-{i + 1}: gap {gap:.6g}")
    return "\n".join(lines)


class WireFailureReportTest(unittest.TestCase):
    """The report itself, on a wire that cannot be assembled (no blend needed)"""

    def test_reports_both_edges_and_the_gap(self):
        builder = RecordingMakeWire()
        builder.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(0, 0, 0), gp_Pnt(1, 0, 0)).Edge())
        builder.Add(BRepBuilderAPI_MakeEdge(gp_Pnt(4, 0, 0), gp_Pnt(5, 0, 0)).Edge())
        self.assertFalse(builder.IsDone())

        report = describe_wire(builder)
        self.assertIn("edge 0: [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0)]", report)
        self.assertIn("edge 1: [(4.0, 0.0, 0.0), (5.0, 0.0, 0.0)]", report)
        self.assertIn("junction 0-1: gap 3", report)


class ExportWireTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not BLEND_FILE:
            raise unittest.SkipTest("BLEND_FILE is empty: set it at the top of this file")
        bpy.ops.wm.open_mainfile(filepath=BLEND_FILE)

    def exportable_objects(self):
        objects = []
        for ob in bpy.data.objects:
            sp_type = sp_type_of_object(ob)
            if sp_type in EXPORTABLE_TYPES:
                objects.append((ob, sp_type))
        return objects

    def test_every_object_exports(self):
        objects = self.exportable_objects()
        self.assertTrue(objects, f"no SurfacePsycho object in {BLEND_FILE}")

        depsgraph = bpy.context.evaluated_depsgraph_get()
        wire_failures, other_failures = [], []
        for ob, sp_type in objects:
            RecordingMakeWire.instances.clear()
            with mock.patch.object(
                export_wire, "BRepBuilderAPI_MakeWire", RecordingMakeWire
            ):
                try:
                    blender_object_simple_to_topods_shape(depsgraph, ob, sp_type)
                except Exception as exc:
                    failure = f"{ob.name} ({sp_type.name}): {exc!r}"
                    # Only a wire failure has a builder left unfinished
                    wire = next(
                        (b for b in RecordingMakeWire.instances if not b.IsDone()),
                        None,
                    )
                    if wire is None:
                        other_failures.append(failure)
                    else:
                        wire_failures.append(failure + "\n" + describe_wire(wire))

        if other_failures:
            print(f"{len(other_failures)} object(s) failed before the wire stage:")
            for failure in other_failures:
                print("  " + failure)

        self.assertEqual(wire_failures, [], "\n\n".join(wire_failures))


if __name__ == "__main__":
    unittest.main()
