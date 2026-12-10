# Test plan :
# - The enums of common/enums.py are what ties the three names of a surface type
#   together: the integer type used in the mesh attributes (SP_obj_type), the
#   short string key used in the "edges_types" style dictionaries
#   (SP_segment_type) and the geometry node group that actually meshes it
#   (MesherName).
# - 1. Pin the six SP_segment_type values, member by member, and that the
#   EDGES_TYPES dictionary agrees with them both ways: each of its keys names a
#   member and its value is that member's value.
# - 2. Pin MesherName.keys(): the twelve meshers, in definition order.
# - 3. Pin that every mesher name is a node group name of the form
#   "SP - ... Meshing" and that it exists in ASSET_NODE_GROUPS, which is what the
#   add-on appends when it builds a node tree.
# - 4. Pin the current state of the two empty placeholders: OFFSET_SURFACE and
#   INVALID are both "" so INVALID is an alias of OFFSET_SURFACE.
# - 5. Pin MESHERS: one entry per SP_obj_type member, in member order, so that
#   MESHERS[int(obj_type)] is obj_type.mesher_name.
#
# Run with : python tests/enums_test.py

import re
import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
except ImportError:
    import sp_test_env  # noqa: F401

from surfacepsycho.common.asset_list import ASSET_NODE_GROUPS
from surfacepsycho.common.enums import (
    EDGES_TYPES,
    MESHERS,
    MesherName,
    SP_obj_type,
    SP_segment_type,
)

MESHER_NAME_PATTERN = re.compile(r"^SP - .+ Meshing$")


class SegmentTypeTest(unittest.TestCase):
    def test_values(self):
        self.assertEqual(
            {member.name: member.value for member in SP_segment_type},
            {
                "BEZIER": 0,
                "NURBS": 1,
                "CIRCLE_ARC": 2,
                "CIRCLE": 3,
                "ELLIPSE_ARC": 4,
                "ELLIPSE": 5,
            },
        )

    def test_edges_types_mapping_names_segment_types_and_holds_their_values(self):
        self.assertEqual(
            EDGES_TYPES,
            {
                "line": 0,
                "bezier": 0,
                "nurbs": 1,
                "circle_arc": 2,
                "circle": 3,
                "ellipse_arc": 4,
                "ellipse": 5,
            },
        )
        # "line" is an extra alias of the BEZIER value, not a member name.
        self.assertEqual(EDGES_TYPES["line"], SP_segment_type.BEZIER.value)
        for key, value in EDGES_TYPES.items():
            if key == "line":
                continue
            with self.subTest(key=key):
                # Each key is a member name, lowercase.
                self.assertEqual(SP_segment_type[key.upper()].value, value)
        # Conversely every member is named by a key of the mapping.
        self.assertEqual(
            sorted({key.upper() for key in EDGES_TYPES} - {"LINE"}),
            sorted(member.name for member in SP_segment_type),
        )


class MesherNameTest(unittest.TestCase):
    def test_keys_lists_the_meshers_in_definition_order(self):
        self.assertEqual(
            MesherName.keys(),
            [
                "PLANE",
                "CYLINDER",
                "CONE",
                "SPHERE",
                "TORUS",
                "BEZIER_SURFACE",
                "BSPLINE_SURFACE",
                "SURFACE_OF_REVOLUTION",
                "SURFACE_OF_EXTRUSION",
                "OFFSET_SURFACE",
                "CURVE",
                "COMPOUND",
            ],
        )

    def test_every_non_empty_name_is_an_asset_node_group(self):
        names = [member.value for member in MesherName if member.value != ""]
        self.assertEqual(len(names), 11)
        for name in names:
            with self.subTest(name=name):
                self.assertRegex(name, MESHER_NAME_PATTERN)
                self.assertIn(name, ASSET_NODE_GROUPS)
        # OFFSET_SURFACE is the only empty value yielded by iteration: INVALID
        # holds the same value, so it is an alias and is not iterated over.
        self.assertEqual(
            [member.name for member in MesherName if member.value == ""],
            ["OFFSET_SURFACE"],
        )

    def test_offset_surface_and_invalid_share_the_empty_value(self):
        # KNOWN DEFECT: an empty value makes the latter member an alias of the former,
        # so INVALID disappears from iteration and from keys().
        self.assertEqual(MesherName.OFFSET_SURFACE.value, "")
        self.assertEqual(MesherName.INVALID.value, "")
        self.assertIs(MesherName.INVALID, MesherName.OFFSET_SURFACE)
        self.assertEqual(MesherName["INVALID"].name, "OFFSET_SURFACE")
        self.assertIn("INVALID", MesherName.__members__)
        self.assertNotIn("INVALID", MesherName.keys())
        self.assertEqual(len(MesherName.__members__), 13)
        self.assertEqual(len(MesherName.keys()), 12)


class MeshersTest(unittest.TestCase):
    def test_one_mesher_per_object_type_in_member_order(self):
        self.assertEqual(len(SP_obj_type), 16)
        self.assertEqual(len(MESHERS), 16)
        for obj_type in SP_obj_type:
            with self.subTest(obj_type=obj_type.name):
                self.assertIs(MESHERS[int(obj_type)], obj_type.mesher_name)

    def test_types_without_a_mesher_all_fall_back_to_the_empty_member(self):
        # These five object types have no mesher of their own: the four that are
        # not in MesherName.keys() fall back to MesherName.INVALID, which is the
        # same member as MesherName.OFFSET_SURFACE.
        for obj_type in [
            SP_obj_type.OFFSET_SURFACE,
            SP_obj_type.INSTANCE,
            SP_obj_type.EMPTY,
            SP_obj_type.OTHER_SURFACE,
            SP_obj_type.INVALID,
        ]:
            with self.subTest(obj_type=obj_type.name):
                self.assertIs(MESHERS[int(obj_type)], MesherName.OFFSET_SURFACE)
                self.assertEqual(MESHERS[int(obj_type)].value, "")
        # The meshers that do exist are mapped from the member of the same name.
        for name in ["PLANE", "CYLINDER", "CURVE", "COMPOUND"]:
            with self.subTest(name=name):
                self.assertIs(MESHERS[SP_obj_type[name]], MesherName[name])


if __name__ == "__main__":
    unittest.main()
