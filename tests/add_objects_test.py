# Test plan :
# - 1. Run each add operator of tools/add_objects.py in an empty scene and pin the
#      contract the rest of the add-on relies on: object type, default name, the mesh it
#      builds (name, vertex / edge / polygon count, control point positions), the mesher
#      and reorder modifiers it assigns and the socket values it writes into them.
# - 2. sp_add_bezier_patch builds a (degree_u + 1) x (degree_v + 1) control grid, so its
#      degree properties drive the vertex count, and a second call on an occupied name
#      gets a numeric suffix.
# - 3. sp_add_nurbs_patch builds a u_count x v_count grid and writes degree_u / degree_v
#      into the mesher interface, sp_add_flat_patch builds the unit square with an all
#      true "Endpoints" boolean attribute, sp_add_curve the four point control polygon of
#      the demo curve, sp_add_compound an empty mesh meant to be filled later.
# - 4. Whatever the operator, the new object is the only selected one, is active, sits at
#      the 3D cursor and is linked to the active collection (a nested one here), since
#      that is where it has to show up for the next operator to work on it.
#
# Run with : python tests/add_objects_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene, reset_last_used_options
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene, reset_last_used_options

from surfacepsycho.common.enums import MesherName
from surfacepsycho.common.modifier_utils import get_mesher_modifier, get_modifier_value

ADD_OPERATORS = [
    "sp_add_bezier_patch",
    "sp_add_nurbs_patch",
    "sp_add_flat_patch",
    "sp_add_curve",
    "sp_add_compound",
]
REORDER = "SP - Reorder Grid Index"


def add(operator_name, **properties):
    """Run an add operator and return the object it left active."""
    result = getattr(bpy.ops.object, operator_name)(**properties)
    assert result == {"FINISHED"}, (operator_name, result)
    return bpy.context.object


def base_name(datablock_name):
    """Blender suffixes a name already in use, the mesh data outlives clear_scene()."""
    return datablock_name.split(".")[0]


def coordinates(obj):
    return [
        tuple(round(component, 6) for component in vertex.co)
        for vertex in obj.data.vertices
    ]


def modifier_names(obj):
    return [modifier.name for modifier in obj.modifiers]


def add_decoy_object():
    """An unrelated object, selected and active, for the operators to deselect."""
    decoy = bpy.data.objects.new("Decoy", bpy.data.meshes.new("Decoy"))
    bpy.context.collection.objects.link(decoy)
    decoy.select_set(True)
    bpy.context.view_layer.objects.active = decoy
    return decoy


class AddObjectsTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        bpy.context.scene.cursor.location = (0.0, 0.0, 0.0)
        for operator_name in ADD_OPERATORS:
            reset_last_used_options("object." + operator_name)

    def tearDown(self):
        for operator_name in ADD_OPERATORS:
            reset_last_used_options("object." + operator_name)

    def test_add_bezier_patch(self):
        patch = add("sp_add_bezier_patch")
        self.assertEqual(patch.type, "MESH")
        self.assertEqual(patch.name, "Bezier Patch")
        self.assertEqual(base_name(patch.data.name), "Grid")
        # degree_u and degree_v default to 1, so a single quad of four control points
        self.assertEqual(len(patch.data.vertices), 4)
        self.assertEqual(
            coordinates(patch), [(-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, 1, 0)]
        )
        self.assertEqual(len(patch.data.polygons), 1)
        self.assertTrue(patch.data.polygons[0].use_smooth)

        self.assertEqual(
            modifier_names(patch), [REORDER, str(MesherName.BEZIER_SURFACE)]
        )
        mesher = get_mesher_modifier(patch)
        self.assertTrue(mesher.use_pin_to_last)
        # show_control_geom defaults to False
        self.assertIs(get_modifier_value(mesher, "Control Polygon"), False)

    def test_add_bezier_patch_degrees_and_name_suffix(self):
        degree_u, degree_v = 2, 3
        patch = add("sp_add_bezier_patch", degree_u=degree_u, degree_v=degree_v)
        # the control grid holds degree + 1 points per direction
        self.assertEqual(len(patch.data.vertices), (degree_u + 1) * (degree_v + 1))
        self.assertEqual(len(patch.data.polygons), degree_u * degree_v)
        locations = coordinates(patch)
        self.assertEqual(len(locations), 12)
        # the control grid keeps spanning the same unit square whatever its degree
        xs = {point[0] for point in locations}
        ys = {point[1] for point in locations}
        self.assertEqual(len(xs), degree_u + 1)
        self.assertEqual(len(ys), degree_v + 1)
        self.assertEqual((min(xs), max(xs)), (-1.0, 1.0))
        self.assertEqual((min(ys), max(ys)), (-1.0, 1.0))
        self.assertEqual({point[2] for point in locations}, {0.0})

        # show_control_geom lands in the mesher interface
        reset_last_used_options("object.sp_add_bezier_patch")
        second = add("sp_add_bezier_patch", show_control_geom=True)
        self.assertEqual(second.name, "Bezier Patch.001")
        self.assertEqual(
            len(second.data.vertices), 4, "the degree properties are back to 1"
        )
        control_polygon = get_modifier_value(
            get_mesher_modifier(second), "Control Polygon"
        )
        self.assertIs(control_polygon, True)

        third = add("sp_add_bezier_patch")
        self.assertEqual(third.name, "Bezier Patch.002")

    def test_add_nurbs_patch(self):
        patch = add("sp_add_nurbs_patch")
        self.assertEqual(patch.type, "MESH")
        self.assertEqual(patch.name, "Nurbs Patch")
        self.assertEqual(base_name(patch.data.name), "Grid")
        # u_count and v_count default to 2, the smallest grid the operator accepts
        self.assertEqual(len(patch.data.vertices), 4)
        self.assertEqual(len(patch.data.polygons), 1)
        self.assertEqual(
            modifier_names(patch), [REORDER, str(MesherName.BSPLINE_SURFACE)]
        )
        mesher = get_mesher_modifier(patch)
        self.assertTrue(mesher.use_pin_to_last)
        # degree_u and degree_v default to 3 and are written into the mesher, u_count and
        # v_count only size the control grid
        self.assertEqual(get_modifier_value(mesher, "Degree U"), 3)
        self.assertEqual(get_modifier_value(mesher, "Degree V"), 3)

        reset_last_used_options("object.sp_add_nurbs_patch")
        sized = add("sp_add_nurbs_patch", u_count=4, v_count=3, degree_u=2, degree_v=1)
        self.assertEqual(len(sized.data.vertices), 4 * 3)
        self.assertEqual(len(sized.data.polygons), 3 * 2)
        sized_mesher = get_mesher_modifier(sized)
        self.assertEqual(get_modifier_value(sized_mesher, "Degree U"), 2)
        self.assertEqual(get_modifier_value(sized_mesher, "Degree V"), 1)

    def test_add_flat_patch(self):
        patch = add("sp_add_flat_patch")
        self.assertEqual(patch.type, "MESH")
        self.assertEqual(patch.name, "FlatPatch")
        self.assertEqual(base_name(patch.data.name), "FlatPatch")
        # the unit square as a control cage: four points, four edges, no face
        self.assertEqual(
            coordinates(patch), [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)]
        )
        self.assertEqual(len(patch.data.edges), 4)
        self.assertEqual(len(patch.data.polygons), 0)

        endpoints = patch.data.attributes["Endpoints"]
        self.assertEqual(endpoints.data_type, "BOOLEAN")
        self.assertEqual(endpoints.domain, "POINT")
        self.assertEqual([value.value for value in endpoints.data], [True] * 4)

        self.assertEqual(modifier_names(patch), [str(MesherName.PLANE)])
        self.assertTrue(get_mesher_modifier(patch).use_pin_to_last)

    def test_add_curve(self):
        curve = add("sp_add_curve")
        self.assertEqual(curve.type, "MESH")
        self.assertEqual(curve.name, "PsychoCurve")
        self.assertEqual(base_name(curve.data.name), "PsychoCurve")
        self.assertEqual(
            coordinates(curve), [(-1, 0, 0), (-0.5, 0.5, 0), (0, 0, 0), (1, 0, 0)]
        )
        self.assertEqual(len(curve.data.edges), 3)
        self.assertEqual(len(curve.data.polygons), 0)
        # only the flat patch carries control points marked as surface end points
        self.assertNotIn("Endpoints", curve.data.attributes)

        self.assertEqual(modifier_names(curve), [str(MesherName.CURVE)])
        self.assertTrue(get_mesher_modifier(curve).use_pin_to_last)

    def test_add_compound(self):
        compound = add("sp_add_compound")
        self.assertEqual(compound.type, "MESH")
        self.assertEqual(compound.name, "Compound")
        self.assertEqual(base_name(compound.data.name), "Mesh")
        # a compound starts empty, its mesher collects the patches marked inside it
        self.assertEqual(len(compound.data.vertices), 0)
        self.assertEqual(len(compound.data.polygons), 0)
        self.assertEqual(modifier_names(compound), [str(MesherName.COMPOUND)])
        self.assertTrue(get_mesher_modifier(compound).use_pin_to_last)

    def test_new_object_is_the_active_selection_at_the_cursor(self):
        cursor = (1.5, -2.0, 3.25)
        bpy.context.scene.cursor.location = cursor
        for operator_name in ADD_OPERATORS:
            with self.subTest(operator=operator_name):
                clear_scene()
                bpy.context.scene.cursor.location = cursor
                decoy = add_decoy_object()
                new_object = add(operator_name)
                self.assertEqual(list(bpy.context.selected_objects), [new_object])
                self.assertTrue(new_object.select_get())
                self.assertFalse(decoy.select_get())
                self.assertEqual(bpy.context.view_layer.objects.active, new_object)
                location = tuple(
                    round(component, 6) for component in new_object.location
                )
                self.assertEqual(location, cursor)

    def test_new_object_lands_in_the_active_collection(self):
        top = bpy.data.collections.new("Top")
        bpy.context.scene.collection.children.link(top)
        sub = bpy.data.collections.new("Sub")
        top.children.link(sub)
        view_layer = bpy.context.view_layer
        view_layer.active_layer_collection = view_layer.layer_collection.children[
            "Top"
        ].children["Sub"]

        for operator_name in ADD_OPERATORS:
            with self.subTest(operator=operator_name):
                new_object = add(operator_name)
                self.assertIn(new_object, list(sub.objects))
                self.assertEqual(list(bpy.context.collection.objects)[-1], new_object)
                self.assertNotIn(new_object, list(bpy.context.scene.collection.objects))


if __name__ == "__main__":
    unittest.main()
