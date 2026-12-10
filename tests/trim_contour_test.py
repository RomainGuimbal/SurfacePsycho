# Test plan :
# - 1. Add a Bezier patch, select it and run mesh.sp_add_trim_contour from object mode:
#      four vertices at the corners of the unit square and the four edges closing them
#      are added, no face is created, and the patch ends up back in object mode.
# - 2. The same call flags exactly those four new vertices in the "Trim Contour" and
#      "Endpoints" boolean point attributes, the sixteen control points stay unflagged.
# - 3. With two of the four corners selected, mesh.sp_toggle_trim_contour_belonging
#      flips their belonging and leaves the other two alone (they are False afterwards),
#      and a second call flips the selected pair back to True.
# - 4. Toggling a single corner off touches nothing else: the other three stay flagged
#      in "Trim Contour" and all four keep their "Endpoints" flag.
# - 5. With only two corners still flagged, mesh.sp_select_trim_contour selects exactly
#      those two vertices out of a fully deselected edit session.
# - 6. A mesh without any SP modifier in the same selection gets nothing: the operator
#      only adds a contour to objects carrying an "SP - " node group modifier.
#
# Run with : python tests/trim_contour_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

import bmesh  # noqa: E402  provided by the bpy module

CONTOUR_CORNERS = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0)]


def add_patch():
    bpy.ops.object.sp_add_bezier_patch(degree_u=3, degree_v=3)
    return bpy.context.object


def add_quad_mesh(name="Quad"):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(
        [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)],
        [(0, 1), (1, 2), (2, 3), (3, 0)],
        [(0, 1, 2, 3)],
    )
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def select_only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def add_contour(patch):
    select_only(patch)
    bpy.ops.mesh.sp_add_trim_contour()


def start_edit_session(obj):
    """Enter edit mode on obj with no vertex, edge or face selected."""
    select_only(obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT")


def select_vertices(obj, indices):
    """Select vertices by index inside the running edit session."""
    mesh = bmesh.from_edit_mesh(obj.data)
    mesh.verts.ensure_lookup_table()
    for index in indices:
        mesh.verts[index].select = True
    bmesh.update_edit_mesh(obj.data)


def leave_edit_mode():
    bpy.ops.object.mode_set(mode="OBJECT")


def selected_vertices(obj):
    return [v.index for v in obj.data.vertices if v.select]


def flagged_vertices(obj, attribute_name):
    attribute = obj.data.attributes[attribute_name]
    return [i for i in range(len(obj.data.vertices)) if attribute.data[i].value]


def new_edges(obj, first_new_vertex):
    """Edges touching a vertex of index first_new_vertex or above, as index pairs."""
    return sorted(
        tuple(sorted(e.vertices))
        for e in obj.data.edges
        if max(e.vertices) >= first_new_vertex
    )


class TrimContourTest(unittest.TestCase):
    def setUp(self):
        clear_scene()

    def test_add_contour_adds_a_unit_square_loop(self):
        patch = add_patch()
        edge_count = len(patch.data.edges)
        face_count = len(patch.data.polygons)

        add_contour(patch)

        self.assertEqual(bpy.context.mode, "OBJECT")
        self.assertEqual(len(patch.data.vertices), 20)
        corners = [
            tuple(round(c, 5) for c in v.co) for v in patch.data.vertices[16:20]
        ]
        self.assertEqual(corners, CONTOUR_CORNERS)
        self.assertEqual(len(patch.data.polygons), face_count)
        self.assertEqual(len(patch.data.edges), edge_count + 4)
        self.assertEqual(new_edges(patch, 16), [(16, 17), (16, 19), (17, 18), (18, 19)])
        for index in range(16, 20):
            self.assertTrue(patch.data.vertices[index].select)

    def test_the_new_vertices_are_flagged_as_contour_and_endpoints(self):
        patch = add_patch()

        add_contour(patch)

        for name in ("Trim Contour", "Endpoints"):
            attribute = patch.data.attributes[name]
            self.assertEqual(attribute.data_type, "BOOLEAN")
            self.assertEqual(attribute.domain, "POINT")
            self.assertEqual(flagged_vertices(patch, name), [16, 17, 18, 19])

    def test_toggle_flips_the_belonging_both_ways(self):
        patch = add_patch()
        add_contour(patch)
        start_edit_session(patch)
        select_vertices(patch, [16, 17])

        bpy.ops.mesh.sp_toggle_trim_contour_belonging()

        self.assertEqual(bpy.context.mode, "EDIT_MESH")
        leave_edit_mode()
        self.assertEqual(flagged_vertices(patch, "Trim Contour"), [18, 19])

        start_edit_session(patch)
        select_vertices(patch, [16, 17])
        bpy.ops.mesh.sp_toggle_trim_contour_belonging()
        leave_edit_mode()

        self.assertEqual(flagged_vertices(patch, "Trim Contour"), [16, 17, 18, 19])

    def test_toggle_leaves_the_unselected_vertices_alone(self):
        patch = add_patch()
        add_contour(patch)
        start_edit_session(patch)
        select_vertices(patch, [16])

        bpy.ops.mesh.sp_toggle_trim_contour_belonging()
        leave_edit_mode()

        self.assertEqual(flagged_vertices(patch, "Trim Contour"), [17, 18, 19])
        self.assertEqual(flagged_vertices(patch, "Endpoints"), [16, 17, 18, 19])

    def test_select_trim_contour_selects_exactly_the_flagged_vertices(self):
        patch = add_patch()
        add_contour(patch)
        start_edit_session(patch)
        select_vertices(patch, [18, 19])
        bpy.ops.mesh.sp_toggle_trim_contour_belonging()
        bpy.ops.mesh.select_all(action="DESELECT")
        leave_edit_mode()
        self.assertEqual(selected_vertices(patch), [])

        start_edit_session(patch)
        bpy.ops.mesh.sp_select_trim_contour()
        leave_edit_mode()

        self.assertEqual(flagged_vertices(patch, "Trim Contour"), [16, 17])
        self.assertEqual(selected_vertices(patch), [16, 17])

    def test_a_mesh_without_a_mesher_is_left_alone(self):
        patch = add_patch()
        quad = add_quad_mesh()
        select_only(quad, patch)

        bpy.ops.mesh.sp_add_trim_contour()

        self.assertEqual(len(quad.data.vertices), 4)
        self.assertEqual(len(quad.data.edges), 4)
        self.assertNotIn("Trim Contour", quad.data.attributes)
        self.assertEqual(len(patch.data.vertices), 20)
        self.assertEqual(flagged_vertices(patch, "Trim Contour"), [16, 17, 18, 19])


if __name__ == "__main__":
    unittest.main()
