# Test plan :
# - 1. sp_test_env.py registers SurfacePsycho before a test runs, so pin what that
#      registration has to provide: the add object operators of tools/add_objects.py, the
#      versioning operators of common/versioning.py and the import/export operators the
#      menus and panels of common/gui.py call.
# - 2. Read common/gui.py with tokenize and resolve every operator id it writes as a
#      string through bpy.ops: the UI can only call operators that exist. Comments are
#      skipped by tokenizing, which matters because the module keeps one commented out
#      operator that is not registered.
# - 3. Pin the five classes of gui.classes: registered under the bl_idname the module
#      declares, the sub panels parented to SP_PT_MainPanel and all of them in the same
#      VIEW_3D / UI / "Surface Psycho" category, plus the menu classes of the pie.
# - 4. unregister() then register() (what disabling and enabling the add-on does) takes
#      every operator and class away and puts them all back, and the operators still run
#      afterwards. The add-on is left registered so the next file starts from the same
#      state.
#
# Run with : python tests/register_test.py
# (Blender runs inside this interpreter through the bpy module, see sp_test_env.py)

import ast
import io
import re
import tokenize
import unittest
from pathlib import Path

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
    from .sp_test_env import bpy, clear_scene
except ImportError:
    import sp_test_env  # noqa: F401
    from sp_test_env import bpy, clear_scene

import surfacepsycho
from surfacepsycho.common import gui

ADD_OBJECT_OPERATORS = [
    "object.sp_add_bezier_patch",
    "object.sp_add_nurbs_patch",
    "object.sp_add_flat_patch",
    "object.sp_add_compound",
    "object.sp_add_curve",
]
VERSIONING_OPERATORS = [
    "node.sp_replace_node_group",
    "node.sp_update_all_node_groups",
    "node.sp_update_node_group",
    "object.sp_report_outdated_nodes",
    "object.sp_set_all_nodes_version",
    "object.sp_update_objects",
]
FILE_OPERATORS = [
    "wm.sp_cad_import",
    "wm.sp_iges_export",
    "wm.sp_quick_export",
    "wm.sp_step_export",
    "wm.sp_svg_export",
]
# the operator of tools/add_objects.py below is only called from a commented out line
# of the panel, so it is registered but never used
COMMENTED_OUT_OPERATOR = "object.sp_add_cylinder"

GUI_FILE = Path(surfacepsycho.__file__).parent / "common" / "gui.py"
OPERATOR_ID = re.compile(r"(?:object|mesh|node|wm|view3d|scene)\.[a-z0-9_]+")


def operator_is_registered(idname):
    """True when bpy.ops exposes idname, KeyError from get_rna_type means it does not."""
    category, name = idname.split(".")
    try:
        getattr(getattr(bpy.ops, category), name).get_rna_type()
    except KeyError:
        return False
    return True


def operator_ids_used_in_gui():
    """Operator ids written as strings in common/gui.py, commented out ones excluded."""
    source = GUI_FILE.read_text(encoding="utf-8")
    ids = set()
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type != tokenize.STRING:
            continue
        try:
            value = ast.literal_eval(token.string)
        except (SyntaxError, ValueError):
            continue
        if isinstance(value, str) and OPERATOR_ID.fullmatch(value):
            ids.add(value)
    return ids


def gui_class_idnames():
    return [c.bl_idname for c in gui.classes]


def ensure_registered():
    """Leave the add-on registered, whatever the test did."""
    for operator in ADD_OBJECT_OPERATORS:
        if not operator_is_registered(operator):
            surfacepsycho.register()
            return


class RegisterTest(unittest.TestCase):
    def setUp(self):
        clear_scene()
        ensure_registered()

    def tearDown(self):
        ensure_registered()

    def test_add_object_operators_are_registered(self):
        for operator in ADD_OBJECT_OPERATORS:
            with self.subTest(operator=operator):
                self.assertTrue(operator_is_registered(operator))

    def test_versioning_and_file_operators_are_registered(self):
        for operator in VERSIONING_OPERATORS + FILE_OPERATORS:
            with self.subTest(operator=operator):
                self.assertTrue(operator_is_registered(operator))

    def test_gui_operator_ids_resolve_to_registered_operators(self):
        ids = operator_ids_used_in_gui()
        # the module hardcodes more than twenty ids, a count keeps the scan honest
        self.assertGreaterEqual(len(ids), 20)
        for operator in (
            "object.sp_add_bezier_patch",
            "mesh.sp_set_segment_type",
            "node.sp_update_all_node_groups",
            "object.sp_blend_surfaces",
        ):
            self.assertIn(operator, ids)

        self.assertEqual(sorted(i for i in ids if not operator_is_registered(i)), [])

        # the operator of the commented out line is not registered, so reading the source
        # with a plain search instead of tokenizing it would report a false failure
        self.assertNotIn(COMMENTED_OUT_OPERATOR, ids)
        self.assertFalse(operator_is_registered(COMMENTED_OUT_OPERATOR))

    def test_gui_classes_are_registered(self):
        self.assertEqual(len(gui.classes), 5)
        for cls in gui.classes:
            with self.subTest(cls=cls.__name__):
                self.assertTrue(hasattr(bpy.types, cls.bl_idname))
                # bpy.types exposes the registered class itself under its bl_idname
                self.assertIs(bpy.types.__getattribute__(cls.bl_idname), cls)

        panels = [c for c in gui.classes if issubclass(c, bpy.types.Panel)]
        self.assertEqual(len(panels), 4)
        for cls in panels:
            with self.subTest(panel=cls.__name__):
                self.assertEqual(cls.bl_space_type, "VIEW_3D")
                self.assertEqual(cls.bl_region_type, "UI")
                self.assertEqual(cls.bl_category, "Surface Psycho")
        main = [c for c in panels if not getattr(c, "bl_parent_id", "")]
        self.assertEqual(main, [gui.SP_PT_MainPanel], "exactly one top level panel")
        for cls in panels:
            if cls is gui.SP_PT_MainPanel:
                continue
            self.assertEqual(cls.bl_parent_id, gui.SP_PT_MainPanel.bl_idname)

        menus = [c for c in gui.classes if issubclass(c, bpy.types.Menu)]
        self.assertEqual(menus, [gui.SP_MT_PIE_SegmentEdit])
        self.assertEqual(gui.SP_MT_PIE_SegmentEdit.bl_label, "SP Segment Type")

    def test_unregister_removes_the_operators_and_the_classes(self):
        surfacepsycho.unregister()
        try:
            still_registered = [
                operator
                for operator in ADD_OBJECT_OPERATORS
                + VERSIONING_OPERATORS
                + FILE_OPERATORS
                if operator_is_registered(operator)
            ]
            self.assertEqual(still_registered, [])
            still_registered = [
                idname for idname in gui_class_idnames() if hasattr(bpy.types, idname)
            ]
            self.assertEqual(still_registered, [])
        finally:
            surfacepsycho.register()

        # register() puts the same set back in one go
        for operator in ADD_OBJECT_OPERATORS + VERSIONING_OPERATORS + FILE_OPERATORS:
            with self.subTest(operator=operator):
                self.assertTrue(operator_is_registered(operator))
        for idname in gui_class_idnames():
            with self.subTest(idname=idname):
                self.assertTrue(hasattr(bpy.types, idname))

    def test_two_round_trips_leave_a_working_addon(self):
        expected_operators = sorted(
            ADD_OBJECT_OPERATORS + VERSIONING_OPERATORS + FILE_OPERATORS
        )
        expected_classes = sorted(gui_class_idnames())
        for round_trip in range(2):
            surfacepsycho.unregister()
            self.assertEqual(
                [o for o in expected_operators if operator_is_registered(o)], []
            )
            surfacepsycho.register()
            self.assertEqual(
                [o for o in expected_operators if not operator_is_registered(o)],
                [],
                f"missing after round trip {round_trip + 1}",
            )
            self.assertEqual(
                [c for c in expected_classes if not hasattr(bpy.types, c)],
                [],
                f"missing after round trip {round_trip + 1}",
            )

        # the operators still run, not only exist
        isolated = bpy.ops.object.sp_add_bezier_patch()
        self.assertEqual(isolated, {"FINISHED"})
        self.assertEqual(bpy.context.object.type, "MESH")
        self.assertEqual(bpy.context.object.name, "Bezier Patch")


if __name__ == "__main__":
    unittest.main()
