# Test plan :
# - 1. Add one Bezier patch of degree 3, a 4x4 control grid of 16 vertices, and select
#      vertices in edit mode through bmesh.
# - 2. mesh.sp_set_segment_type writes the "Type" integer point attribute on the selected
#      vertices only. The five names map to 0 (spline), 3 (circle), 5 (ellipse),
#      2 (circle_arc) and 4 (ellipse_arc); going through them in one test pins the mapping.
# - 3. Two disjoint selections in a row: the second call must leave the values of the first
#      one and of the never selected vertices untouched.
# - 4. mesh.sp_toggle_endpoints creates the "Endpoints" boolean point attribute and flips it
#      on the selected vertices, decided by the first selected vertex. On a selection whose
#      vertices agree it is an involution; on a mixed selection it makes the whole selection
#      take one value, which is pinned as well.
# - 5. mesh.sp_select_endpoints selects the vertices the attribute marks, checked from an
#      empty selection. Without the attribute it leaves the selection alone.
# - 6. Both operators read context.objects_in_mode, which is empty outside edit mode, and
#      they end by switching the object to edit mode. Called from object mode,
#      mesh.sp_set_segment_type therefore writes nothing: it answers CANCELLED and leaves
#      the user in object mode. The attribute values can only be read back in object mode
#      (the mesh layers are held by bmesh in edit mode), so the helpers switch to object
#      mode before reading and back to edit mode before running an operator.
#
# Run with : python tests/segment_type_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

import bmesh  # must come after bpy

VERTEX_COUNT = 16


def add_patch(name):
    bpy.ops.object.sp_add_bezier_patch(degree_u=3, degree_v=3)
    patch = bpy.context.object
    patch.name = name
    return patch


def edit_mode():
    bpy.ops.object.mode_set(mode="EDIT")


def object_mode():
    bpy.ops.object.mode_set(mode="OBJECT")


def select_vertices(patch, indices):
    """Replace the vertex selection of patch, from edit mode."""
    edit_mode()
    bm = bmesh.from_edit_mesh(patch.data)
    for vertex in bm.verts:
        vertex.select = vertex.index in indices
    bm.select_flush(True)
    bmesh.update_edit_mesh(patch.data)


def selected_vertices(patch):
    """Indices of the selected vertices, read from object mode."""
    object_mode()
    return sorted(v.index for v in patch.data.vertices if v.select)


def int_values(patch, name):
    object_mode()
    values = [0] * len(patch.data.vertices)
    patch.data.attributes[name].data.foreach_get("value", values)
    return values


def bool_values(patch, name):
    object_mode()
    values = [False] * len(patch.data.vertices)
    patch.data.attributes[name].data.foreach_get("value", values)
    return values


def marked_vertices(values):
    return [index for index, marked in enumerate(values) if marked]


class SegmentTypeTest(unittest.TestCase):
    def setUp(self):
        if bpy.context.mode != "OBJECT":
            object_mode()
        clear_scene()
        self.patch = add_patch("Segment Type Patch")

    def tearDown(self):
        if bpy.context.mode != "OBJECT":
            object_mode()

    def test_types_write_the_expected_spline_types(self):
        selected = {0, 5, 10}
        select_vertices(self.patch, selected)

        for type_name, expected_index in [
            ("spline", 0),
            ("circle", 3),
            ("ellipse", 5),
            ("circle_arc", 2),
            ("ellipse_arc", 4),
        ]:
            edit_mode()
            self.assertEqual(bpy.ops.mesh.sp_set_segment_type(type=type_name), {"FINISHED"})
            values = int_values(self.patch, "Type")
            self.assertEqual(len(values), VERTEX_COUNT)
            for index, value in enumerate(values):
                self.assertEqual(
                    value,
                    expected_index if index in selected else 0,
                    f"{type_name} on vertex {index}",
                )

    def test_only_the_selected_vertices_are_written(self):
        self.assertNotIn("Type", self.patch.data.attributes)

        select_vertices(self.patch, {0, 5, 10})
        bpy.ops.mesh.sp_set_segment_type(type="circle")

        object_mode()
        attribute = self.patch.data.attributes["Type"]
        self.assertEqual((attribute.data_type, attribute.domain), ("INT", "POINT"))
        self.assertEqual(len(attribute.data), VERTEX_COUNT)

        select_vertices(self.patch, {1, 2})
        bpy.ops.mesh.sp_set_segment_type(type="ellipse")

        values = int_values(self.patch, "Type")
        self.assertEqual([values[i] for i in (0, 5, 10)], [3, 3, 3])
        self.assertEqual([values[i] for i in (1, 2)], [5, 5])
        never_selected = [i for i in range(VERTEX_COUNT) if i not in {0, 1, 2, 5, 10}]
        self.assertEqual([values[i] for i in never_selected], [0] * len(never_selected))

    def test_from_object_mode_it_writes_nothing_and_stays_there(self):
        select_vertices(self.patch, {0, 1})
        object_mode()

        self.assertEqual(
            bpy.ops.mesh.sp_set_segment_type(type="circle"), {"CANCELLED"}
        )

        # The vertex selection only exists in edit mode, so there is nothing to write.
        # The operator says so instead of silently switching the user to edit mode.
        self.assertEqual(bpy.context.mode, "OBJECT")
        self.assertNotIn("Type", self.patch.data.attributes)
        self.assertEqual(selected_vertices(self.patch), [0, 1])

    def test_toggle_endpoints_is_an_involution(self):
        select_vertices(self.patch, {12})
        bpy.ops.mesh.sp_toggle_endpoints()

        object_mode()
        attribute = self.patch.data.attributes["Endpoints"]
        self.assertEqual((attribute.data_type, attribute.domain), ("BOOLEAN", "POINT"))

        select_vertices(self.patch, {2, 7})
        bpy.ops.mesh.sp_toggle_endpoints()
        self.assertEqual(marked_vertices(bool_values(self.patch, "Endpoints")), [2, 7, 12])

        edit_mode()
        bpy.ops.mesh.sp_toggle_endpoints()
        self.assertEqual(marked_vertices(bool_values(self.patch, "Endpoints")), [12])

        edit_mode()
        bpy.ops.mesh.sp_toggle_endpoints()
        self.assertEqual(marked_vertices(bool_values(self.patch, "Endpoints")), [2, 7, 12])

    def test_toggle_endpoints_makes_the_selection_take_one_value(self):
        select_vertices(self.patch, {2})
        bpy.ops.mesh.sp_toggle_endpoints()

        # Vertex 2 is marked, vertex 3 is not: the first selected vertex decides and its
        # opposite is written on the whole selection.
        select_vertices(self.patch, {2, 3})
        bpy.ops.mesh.sp_toggle_endpoints()
        self.assertEqual(marked_vertices(bool_values(self.patch, "Endpoints")), [])

        edit_mode()
        bpy.ops.mesh.sp_toggle_endpoints()
        self.assertEqual(marked_vertices(bool_values(self.patch, "Endpoints")), [2, 3])

    def test_select_endpoints_selects_the_marked_vertices(self):
        select_vertices(self.patch, {4, 5})
        bpy.ops.mesh.sp_toggle_endpoints()
        marks = marked_vertices(bool_values(self.patch, "Endpoints"))
        self.assertEqual(marks, [4, 5])

        # From an empty selection, the marked vertices are the ones selected afterwards.
        select_vertices(self.patch, set())
        self.assertEqual(bpy.ops.mesh.sp_select_endpoints(), {"FINISHED"})
        self.assertEqual(bpy.context.mode, "EDIT_MESH")
        self.assertEqual(selected_vertices(self.patch), marks)

    def test_select_endpoints_without_the_attribute_keeps_the_selection(self):
        select_vertices(self.patch, {1, 2})
        self.assertNotIn("Endpoints", self.patch.data.attributes)

        self.assertEqual(bpy.ops.mesh.sp_select_endpoints(), {"FINISHED"})
        self.assertEqual(selected_vertices(self.patch), [1, 2])


if __name__ == "__main__":
    unittest.main()
