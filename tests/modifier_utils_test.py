# Test plan :
# - 1. Build a real Bezier patch with bpy.ops.object.sp_add_bezier_patch, which is the
#      only source of the modifier stack common/modifier_utils.py works on: a reorder
#      modifier first, then the pinned mesher.
# - 2. Pin the lookups on that stack: get_mesher_modifier picks the pinned mesher and
#      ignores the reorder modifier, returns None when the mesher is hidden or missing;
#      get_modifier_by_name / by_names compare node group names, get_modifier_by_type
#      reads the modifier type, all of them return None instead of raising.
# - 3. Pin the socket accessors on the mesher interface: a value written with
#      set_modifier_values reads back through get_modifier_value / get_modifier_values and
#      is what has_socket_value compares, change_node_socket_value writes every socket of
#      an interface matching a name and a socket type identifier string.
# - 4. Pin how the accessors report a socket the interface does not hold: the getters
#      raise ValueError, set_modifier_values ignores the unknown name, has_socket_value
#      answers False, and a name that only the group output holds raises AttributeError.
# - 5. Pin remove_modifier (it also matches a modifier type, unlike modifier_exists) and
#      move_modifier_above_mesher (a modifier added under the mesher is moved back above
#      it, a second call is a no-op, an object without a mesher raises).
#
# Run with : python tests/modifier_utils_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

from surfacepsycho.common.enums import MESHERS, MesherName
from surfacepsycho.common.modifier_utils import (
    change_node_socket_value,
    get_mesher_modifier,
    get_modifier_by_name,
    get_modifier_by_names,
    get_modifier_by_type,
    get_modifier_value,
    get_modifier_values,
    has_socket_value,
    modifier_exists,
    move_modifier_above_mesher,
    remove_modifier,
    set_modifier_values,
)

MESHER = str(MesherName.BEZIER_SURFACE)
REORDER = "SP - Reorder Grid Index"


def add_bezier_patch():
    """The add operator writes the reorder + pinned mesher stack this module drives."""
    result = bpy.ops.object.sp_add_bezier_patch()
    assert result == {"FINISHED"}, result
    return bpy.context.object


def add_plain_object(name="Cube"):
    obj = bpy.data.objects.new(name, bpy.data.meshes.new(name))
    bpy.context.collection.objects.link(obj)
    return obj


def modifier_names(obj):
    return [modifier.name for modifier in obj.modifiers]


class ModifierUtilsTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        self.patch = add_bezier_patch()
        self.mesher = get_mesher_modifier(self.patch)

    def test_mesher_modifier_is_the_pinned_node_group_of_the_patch(self):
        self.assertEqual(modifier_names(self.patch), [REORDER, MESHER])
        self.assertEqual(self.mesher.name, MESHER)
        self.assertEqual(self.mesher.type, "NODES")
        self.assertEqual(self.mesher.node_group.name, MESHER)
        self.assertTrue(self.mesher.use_pin_to_last)

        # the reorder modifier is a SP - node group but no mesher, so the lookup skips it
        reorder = get_modifier_by_name(self.patch, REORDER)
        self.assertNotIn(reorder.node_group.name, MESHERS)

        # a hidden mesher is not the one that shapes the object
        self.mesher.show_viewport = False
        self.assertIsNone(get_mesher_modifier(self.patch))
        self.mesher.show_viewport = True
        self.assertEqual(get_mesher_modifier(self.patch), self.mesher)

        self.assertIsNone(get_mesher_modifier(add_plain_object()))

    def test_get_modifier_by_name_names_and_type_return_none_when_missing(self):
        # by_name and by_names match the node group name, and only on node modifiers
        self.assertEqual(get_modifier_by_name(self.patch, MESHER), self.mesher)
        self.assertIsNone(get_modifier_by_name(self.patch, "SP - Not Appended"))
        nearby = get_modifier_by_names(self.patch, ["SP - Not Appended", REORDER])
        self.assertEqual(nearby.name, REORDER)
        self.assertIsNone(get_modifier_by_names(self.patch, ["SP - Not Appended"]))

        # by_type reads the modifier type, so it starts at the top of the stack
        self.assertEqual(get_modifier_by_type(self.patch, "NODES").name, REORDER)
        self.assertIsNone(get_modifier_by_type(self.patch, "SUBSURF"))

        # the name of a plain modifier is not a node group name, and being added under the
        # pinned mesher it lands just above it
        plain = self.patch.modifiers.new(name="PlainSub", type="SUBSURF")
        self.assertEqual(modifier_names(self.patch), [REORDER, "PlainSub", MESHER])
        self.assertIsNone(get_modifier_by_name(self.patch, "PlainSub"))
        self.assertEqual(get_modifier_by_type(self.patch, "SUBSURF"), plain)

    def test_socket_value_round_trip(self):
        # the mesher interface defaults, read through the group interface
        self.assertEqual(get_modifier_value(self.mesher, "Resolution U"), 16)
        self.assertEqual(
            get_modifier_values(self.mesher, ["Resolution U", "Resolution V"]), [16, 16]
        )

        set_modifier_values(self.mesher, {"Resolution U": 7, "Resolution V": 9})
        self.assertEqual(get_modifier_value(self.mesher, "Resolution U"), 7)
        self.assertEqual(
            get_modifier_values(self.mesher, ["Resolution U", "Resolution V"]), [7, 9]
        )
        self.assertTrue(has_socket_value(self.patch, MESHER, "Resolution U", 7))
        self.assertTrue(has_socket_value(self.patch, MESHER, "Resolution V", 9))
        self.assertFalse(has_socket_value(self.patch, MESHER, "Resolution U", 16))

    def test_change_node_socket_value_filters_on_the_socket_type_identifier(self):
        # socket_type is the interface identifier string, as the operators pass it
        self.assertIs(get_modifier_value(self.mesher, "Control Polygon"), False)
        change_node_socket_value(
            self.patch, True, ["Control Polygon"], "NodeSocketBool", bpy.context
        )
        self.assertIs(get_modifier_value(self.mesher, "Control Polygon"), True)

        change_node_socket_value(
            self.patch,
            True,
            ["Exact Normals", "Exact Normal"],
            "NodeSocketBool",
            bpy.context,
        )
        self.assertIs(get_modifier_value(self.mesher, "Exact Normals"), True)
        change_node_socket_value(
            self.patch, 0.5, ["Scale"], "NodeSocketFloat", bpy.context
        )
        self.assertAlmostEqual(get_modifier_value(self.mesher, "Scale"), 0.5, places=6)

        # a name that exists but not with that socket type is left alone
        change_node_socket_value(
            self.patch, 5, ["Resolution U"], "NodeSocketBool", bpy.context
        )
        change_node_socket_value(
            self.patch, 5, ["Control Polygon"], "NodeSocketInt", bpy.context
        )
        self.assertEqual(get_modifier_value(self.mesher, "Resolution U"), 16)
        self.assertIs(get_modifier_value(self.mesher, "Control Polygon"), True)

        # the socket class is not the socket type the interface reports: nothing changes
        change_node_socket_value(
            self.patch, False, ["Control Polygon"], bpy.types.NodeSocketBool, bpy.context
        )
        self.assertIs(get_modifier_value(self.mesher, "Control Polygon"), True)

    def test_missing_socket(self):
        with self.assertRaises(ValueError) as raised:
            get_modifier_value(self.mesher, "Nope")
        self.assertEqual(
            str(raised.exception), f"Socket 'Nope' not found in modifier '{MESHER}'"
        )

        with self.assertRaises(ValueError) as raised:
            get_modifier_values(self.mesher, ["Resolution U", "Nope"])
        # the message prints the set of names still missing
        self.assertEqual(
            str(raised.exception),
            f"Socket '{{'Nope'}}' not found in modifier '{MESHER}'",
        )

        # set_modifier_values only skips what the interface does not hold
        set_modifier_values(self.mesher, {"Nope": 3, "Resolution U": 4})
        self.assertEqual(get_modifier_value(self.mesher, "Resolution U"), 4)

        self.assertFalse(
            has_socket_value(self.patch, "SP - Not Appended", "Resolution U", 4)
        )
        self.assertFalse(has_socket_value(self.patch, MESHER, "Nope", 4))

        # "Geometry" is held twice in the interface, the output socket first, and an
        # output socket has no stored value: the getter raises AttributeError
        self.assertEqual(
            [item.name for item in self.mesher.node_group.interface.items_tree][:2],
            ["Geometry", "Geometry"],
        )
        with self.assertRaises(AttributeError):
            get_modifier_value(self.mesher, "Geometry")

    def test_remove_modifier_and_modifier_exists(self):
        plain = self.patch.modifiers.new(name="PlainSub", type="SUBSURF")
        self.assertTrue(modifier_exists(self.patch, MESHER))
        self.assertTrue(modifier_exists(self.patch, REORDER))

        # modifier_exists only looks at node group names, so a type name is never there
        self.assertFalse(modifier_exists(self.patch, "SUBSURF"))
        self.assertFalse(modifier_exists(self.patch, "PlainSub"))
        self.assertFalse(modifier_exists(self.patch, "SP - Not Appended"))

        # remove_modifier also matches a modifier type, and removes only that one modifier
        self.assertTrue(remove_modifier(self.patch, "SUBSURF"))
        self.assertNotIn(plain, list(self.patch.modifiers))
        self.assertEqual(modifier_names(self.patch), [REORDER, MESHER])
        self.assertFalse(remove_modifier(self.patch, "SUBSURF"))
        self.assertFalse(remove_modifier(self.patch, "SP - Not Appended"))

        self.assertTrue(remove_modifier(self.patch, MESHER))
        self.assertEqual(modifier_names(self.patch), [REORDER])
        self.assertFalse(modifier_exists(self.patch, MESHER))
        self.assertIsNone(get_mesher_modifier(self.patch))

    def test_move_modifier_above_mesher(self):
        # a modifier added under the pinned mesher stays above it, so unpin the mesher
        # first to get a stack that the function has something to move
        self.mesher.use_pin_to_last = False
        modifier = self.patch.modifiers.new(name="PlainSub", type="SUBSURF")
        self.assertEqual(modifier_names(self.patch), [REORDER, MESHER, "PlainSub"])

        move_modifier_above_mesher(self.patch, modifier)
        self.assertEqual(modifier_names(self.patch), [REORDER, "PlainSub", MESHER])

        # already above its mesher, so a second call leaves the stack as it is
        move_modifier_above_mesher(self.patch, modifier)
        self.assertEqual(modifier_names(self.patch), [REORDER, "PlainSub", MESHER])

        # an object with no mesher modifier cannot answer where "above the mesher" is
        without_mesher = add_plain_object()
        plain = without_mesher.modifiers.new(name="PlainSub", type="SUBSURF")
        with self.assertRaises(Exception) as raised:
            move_modifier_above_mesher(without_mesher, plain)
        self.assertEqual(
            str(raised.exception), "Mesher modifier not found in object 'Cube'"
        )


if __name__ == "__main__":
    unittest.main()
