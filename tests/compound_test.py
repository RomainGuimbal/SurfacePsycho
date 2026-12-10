# Test plan :
# - 1. Two plain mesh objects, then object.sp_mesh_to_compound: nothing happens. The
#      operator only acts on objects whose SP type is None, and sp_type_of_object
#      reports SP_obj_type.INVALID for a plain mesh, so both are left without any
#      modifier and no collection is created.
# - 2. Apply the two modifiers that operator adds (Poly to Compound, then Compound
#      Meshing) by hand: each object becomes its own compound, and exploding it gives
#      one patch per polygon of its mesh. Two objects in the selection give two
#      compounds, not one compound holding both.
# - 3. object.sp_explode_compound on those compounds puts one patch per polygon in a
#      collection named after the compound. Each patch carries the world matrix of the
#      object it comes from and the same bounding box dimensions, so the explosion is
#      invisible: the geometry did not move.
# - 4. A compound of a single quad explodes to a single patch, a pinned flat patch
#      mesher with Orient on, and the compound is kept by default.
# - 5. With keep_original=False the compound itself is deleted and only the patch
#      remains.
# - 6. A plain mesh selected next to nothing else is ignored by explode_compound: no
#      object, no collection.
#
# Run with : python tests/compound_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import math
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene, reset_last_used_options
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene, reset_last_used_options

from surfacepsycho.common.enums import SP_obj_type
from surfacepsycho.common.modifier_utils import add_modifier_asset, get_modifier_value
from surfacepsycho.common.utils import sp_type_of_object

MESH_TO_COMPOUND = "object.sp_mesh_to_compound"
EXPLODE_COMPOUND = "object.sp_explode_compound"


def add_mesh_object(name, vertices, faces, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (0.0, 0.0, rotation_z)
    bpy.context.view_layer.update()
    return obj


def add_quad(name, width, height, location=(0.0, 0.0, 0.0), rotation_z=0.0):
    """A flat quad centred on its origin."""
    half_width, half_height = width / 2, height / 2
    vertices = [
        (-half_width, -half_height, 0.0),
        (half_width, -half_height, 0.0),
        (half_width, half_height, 0.0),
        (-half_width, half_height, 0.0),
    ]
    return add_mesh_object(name, vertices, [(0, 1, 2, 3)], location, rotation_z)


def add_pair(name, location=(0.0, 0.0, 0.0)):
    """Two disjoint quads in one mesh, so the mesh has two polygons."""
    vertices = [
        (-1.0, -0.5, 0.0),
        (0.0, -0.5, 0.0),
        (0.0, 0.5, 0.0),
        (-1.0, 0.5, 0.0),
        (1.0, -0.5, 0.0),
        (2.0, -0.5, 0.0),
        (2.0, 0.5, 0.0),
        (1.0, 0.5, 0.0),
    ]
    return add_mesh_object(name, vertices, [(0, 1, 2, 3), (4, 5, 6, 7)], location)


def select_only(*objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def make_compound(obj):
    """The two modifiers object.sp_mesh_to_compound should add.

    Its type test never passes (see the first test), so every other test of this file
    builds the compound by hand and only explode_compound runs as the user would run it.
    """
    add_modifier_asset(obj, "SP - Poly to Compound", append=True)
    add_modifier_asset(obj, "SP - Compound Meshing", pin=True, append=True)
    bpy.context.view_layer.update()
    return obj


def exploded_patches(compound_name):
    """The objects object.sp_explode_compound put in the collection of a compound."""
    collection = bpy.data.collections[f"{compound_name} Exploded"]
    bpy.context.view_layer.update()
    return collection, list(collection.objects)


class CompoundTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        reset_last_used_options(MESH_TO_COMPOUND)
        reset_last_used_options(EXPLODE_COMPOUND)

    def test_mesh_to_compound_leaves_plain_meshes_untouched(self):
        quad = add_quad("Quad", 1.0, 1.0)
        pair = add_pair("Pair")
        select_only(quad, pair)
        # KNOWN DEFECT: the operator only acts on objects whose SP type is None and a plain
        # mesh reports INVALID, so it adds nothing and still answers FINISHED. Fixing it
        # makes this test fail, which is the point.
        self.assertEqual(sp_type_of_object(quad), SP_obj_type.INVALID)

        result = bpy.ops.object.sp_mesh_to_compound()

        self.assertEqual(result, {"FINISHED"})
        for obj in (quad, pair):
            self.assertEqual(list(obj.modifiers), [])
            self.assertEqual(sp_type_of_object(obj), SP_obj_type.INVALID)
        self.assertEqual(len(quad.data.polygons), 1)
        self.assertEqual(len(pair.data.polygons), 2)
        self.assertEqual(len(bpy.data.collections), 0)

    def test_each_polygon_of_a_mesh_becomes_its_own_patch(self):
        pair = add_pair("Pair")
        quad = add_quad("Quad", 1.0, 1.0)
        for obj in (pair, quad):
            make_compound(obj)
            self.assertEqual(sp_type_of_object(obj), SP_obj_type.COMPOUND)

        select_only(pair, quad)
        bpy.ops.object.sp_explode_compound(keep_original=True)

        # Two objects give two compounds, each holding only its own polygons, and the
        # compounds are kept next to their patches.
        self.assertEqual(
            sorted(o.name for o in bpy.data.objects),
            ["Pair", "Pair.000", "Pair.001", "Quad", "Quad.000"],
        )
        for name, polygon_count in (("Pair", 2), ("Quad", 1)):
            _, patches = exploded_patches(name)
            self.assertEqual(len(patches), polygon_count)
            self.assertEqual(
                [len(p.data.polygons) for p in patches], [1] * polygon_count
            )

    def test_explode_restores_world_position_and_dimensions(self):
        rect = add_quad(
            "Rect", 2.0, 1.0, location=(3.0, -2.0, 1.0), rotation_z=math.radians(30.0)
        )
        square = add_quad("Square", 1.0, 1.0, location=(5.0, 5.0, 0.0))
        placed = {
            obj.name: (obj.matrix_world.copy(), tuple(obj.dimensions))
            for obj in (rect, square)
        }
        for obj in (rect, square):
            make_compound(obj)
        select_only(rect, square)

        bpy.ops.object.sp_explode_compound(keep_original=True)

        self.assertEqual(
            sorted(c.name for c in bpy.data.collections),
            ["Rect Exploded", "Square Exploded"],
        )
        for name, (matrix_world, dimensions) in placed.items():
            collection, patches = exploded_patches(name)
            self.assertIn(collection.name, bpy.context.scene.collection.children)
            self.assertEqual(len(patches), 1)
            patch = patches[0]
            self.assertEqual(patch.name, f"{name}.000")
            self.assertEqual(patch.matrix_world, matrix_world)
            for got, expected in zip(patch.dimensions, dimensions):
                self.assertAlmostEqual(got, expected, places=5)
            self.assertIn(name, bpy.data.objects)

    def test_a_compound_of_one_quad_explodes_to_one_patch(self):
        quad = add_quad("Quad", 1.0, 1.0, location=(4.0, 1.0, 2.0))
        make_compound(quad)
        select_only(quad)

        bpy.ops.object.sp_explode_compound(keep_original=True)

        collection, patches = exploded_patches("Quad")
        self.assertEqual(len(bpy.data.collections), 1)
        self.assertEqual(len(patches), 1)
        patch = patches[0]
        self.assertEqual(patch.name, "Quad.000")
        translation = tuple(round(c, 5) for c in patch.matrix_world.translation)
        dimensions = tuple(round(c, 5) for c in patch.dimensions)
        self.assertEqual(translation, (4.0, 1.0, 2.0))
        self.assertEqual(dimensions, (1.0, 1.0, 0.0))
        self.assertEqual(len(patch.data.vertices), 4)
        self.assertEqual(len(patch.data.polygons), 1)
        self.assertEqual(len(patch.modifiers), 1)
        modifier = patch.modifiers[0]
        self.assertEqual(modifier.node_group.name, "SP - FlatPatch Meshing")
        self.assertTrue(modifier.use_pin_to_last)
        self.assertTrue(get_modifier_value(modifier, "Orient"))
        self.assertIn("Quad", bpy.data.objects)

    def test_explode_without_keeping_the_original_removes_the_compound(self):
        quad = add_quad("Quad", 1.0, 1.0)
        make_compound(quad)
        select_only(quad)

        bpy.ops.object.sp_explode_compound(keep_original=False)

        self.assertEqual([o.name for o in bpy.data.objects], ["Quad.000"])
        collection, patches = exploded_patches("Quad")
        self.assertEqual([o.name for o in patches], ["Quad.000"])
        self.assertEqual(len(collection.objects), 1)

    def test_explode_ignores_a_plain_mesh(self):
        quad = add_quad("Quad", 1.0, 1.0)
        select_only(quad)

        bpy.ops.object.sp_explode_compound(keep_original=True)

        self.assertEqual([o.name for o in bpy.data.objects], ["Quad"])
        self.assertEqual(len(bpy.data.collections), 0)


if __name__ == "__main__":
    unittest.main()
