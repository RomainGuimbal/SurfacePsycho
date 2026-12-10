# Test plan :
# - When the add-on upgrades a file, it has to recognise that "Patch", "Patch.001"
#   and "Patch.002" are successive versions of the same node group, so it can keep
#   the highest one. That grouping is done by classify_strings_by_prefix, and
#   highest_suffix_of_each_object_name picks the last name of each group.
# - 1. Pin the grouping itself: the digits of the Blender suffix belong to the
#   prefix, so a bare "Patch" is its own group while "Patch.001" and "Patch.002"
#   are grouped under "Patch.". Keys follow sorted order.
# - 2. Pin that classify_strings_by_prefix sorts the caller's list in place, and
#   that highest_suffix_of_each_object_name does too.
# - 3. Pin digit-only names: the prefix regex needs a non-digit at the start, so
#   such names are silently dropped from the result.
# - 4. Pin names without any digit, which are grouped by their whole name, and
#   duplicates of one name, which stay together in one group.
# - 5. Pin the selection of the last name of each group, and that suffixes are
#   compared as text: "SP - X.9" sorts after "SP - X.10".
#
# Run with : python tests/versioning_names_test.py

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
except ImportError:
    import sp_test_env  # noqa: F401

from surfacepsycho.common.versioning import (
    classify_strings_by_prefix,
    highest_suffix_of_each_object_name,
)


class ClassifyStringsByPrefixTest(unittest.TestCase):
    def test_groups_a_name_and_its_numbered_copies(self):
        classified = classify_strings_by_prefix(
            ["Patch", "Patch.001", "Patch.002", "Sphere.003"]
        )
        self.assertEqual(
            classified,
            {
                "Patch": ["Patch"],
                "Patch.": ["Patch.001", "Patch.002"],
                "Sphere.": ["Sphere.003"],
            },
        )
        # The dictionary is filled in sorted order.
        self.assertEqual(list(classified), ["Patch", "Patch.", "Sphere."])

    def test_sorts_the_callers_list_in_place(self):
        names = ["Sphere.003", "Patch", "Patch.002", "Patch.001"]
        classify_strings_by_prefix(names)
        self.assertEqual(names, ["Patch", "Patch.001", "Patch.002", "Sphere.003"])

    def test_names_starting_with_a_digit_are_dropped(self):
        self.assertEqual(
            classify_strings_by_prefix(["001", "002", "Patch"]),
            {"Patch": ["Patch"]},
        )
        self.assertEqual(classify_strings_by_prefix(["001"]), {})

    def test_names_without_a_digit_are_grouped_by_their_whole_name(self):
        self.assertEqual(
            classify_strings_by_prefix(["Sphere", "Torus"]),
            {"Sphere": ["Sphere"], "Torus": ["Torus"]},
        )
        # Two objects sharing a name are one group, both of them kept.
        self.assertEqual(classify_strings_by_prefix(["A", "A"]), {"A": ["A", "A"]})

    def test_empty_input(self):
        names = []
        self.assertEqual(classify_strings_by_prefix(names), {})
        self.assertEqual(names, [])


class HighestSuffixOfEachObjectNameTest(unittest.TestCase):
    def test_takes_the_last_name_of_each_group(self):
        names = ["Sphere.003", "Patch.002", "Patch", "Patch.001"]
        self.assertEqual(
            highest_suffix_of_each_object_name(names),
            ["Patch", "Patch.002", "Sphere.003"],
        )
        # The input list is sorted in place here as well.
        self.assertEqual(names, ["Patch", "Patch.001", "Patch.002", "Sphere.003"])

    def test_a_group_without_a_number_is_never_paired_with_its_suffixed_copies(self):
        # "Patch" and "Patch.001" have different prefixes, so both are returned.
        self.assertEqual(
            highest_suffix_of_each_object_name(["Patch", "Patch.001"]),
            ["Patch", "Patch.001"],
        )

    def test_suffixes_are_compared_as_text_not_as_numbers(self):
        # Blender pads its suffixes to three digits, so this only shows up for
        # names that already end with a number of their own.
        self.assertEqual(
            highest_suffix_of_each_object_name(["SP - X.9", "SP - X.10"]),
            ["SP - X.9"],
        )


if __name__ == "__main__":
    unittest.main()
