# Test plan :
# - split_by_index, group_ids_cut_tail, split_by_index_dict and
#   dict_to_list_missing_index_filled turn a per vertex segment index attribute
#   (the "knot_segment" attribute of a contour) into one knot / multiplicity list
#   per segment.
# - 1. Pin the layouts that work : a single group, two and three groups laid out
#      contiguously, in any numeric order.
# - 2. Pin the "-1 tail" convention group_ids_cut_tail documents : the group
#      boundaries are the offsets it returns, and everything from the -1 onwards
#      (the tail and the mirrored copy that follows it) is dropped.
# - 3. Pin that a list starting with -1 means "no knot", and that
#      dict_to_list_missing_index_filled pads the segment ids missing from the
#      dict with empty lists.
# - 4. split_by_index carries a "KNOWN TO FAIL ON SEVERAL CASES" comment. The two
#      inputs below hit that comment: they assert the correct output and fail, so the
#      defect stays visible in the test report instead of being asserted as if it
#      were the expected behaviour.
#
# Run with : python tests/utils_split_test.py

import unittest

try:  # discovered as the tests package (VS Code), or run directly as a script
    from . import sp_test_env  # noqa: F401  must come before bpy: sets the user folders, registers the addon
except ImportError:
    import sp_test_env  # noqa: F401

from surfacepsycho.common.utils import (
    dict_to_list_missing_index_filled,
    group_ids_cut_tail,
    split_by_index,
    split_by_index_dict,
)

LETTERS = "abcdefghij"


class SplitByIndexTest(unittest.TestCase):
    def test_single_group_returns_the_whole_attribute(self):
        attribute = list(LETTERS[:5])
        self.assertEqual(split_by_index([0, 0, 0, 0, 0], attribute), [attribute])
        # The single group does not have to be group 0.
        self.assertEqual(split_by_index([2, 2, 2], list("abc")), [["a", "b", "c"]])

    def test_two_groups_in_order(self):
        attribute = list(LETTERS[:4])
        expected = [["a", "b"], ["c", "d"]]
        for index in ([0, 0, 1, 1], [1, 1, 0, 0], [1, 1, 2, 2], [2, 2, 1, 1]):
            with self.subTest(index=index):
                self.assertEqual(split_by_index(index, attribute), expected)

    def test_three_groups_in_order(self):
        index = [0, 0, 0, 1, 1, 1, 2, 2, 2, 2]
        attribute = list(LETTERS[: len(index)])
        groups = split_by_index(index, attribute)
        self.assertEqual(groups, [["a", "b", "c"], ["d", "e", "f"], ["g", "h", "i", "j"]])
        # Every vertex lands in exactly one group, in the original order.
        self.assertEqual([value for group in groups for value in group], attribute)
        self.assertEqual(sum(len(group) for group in groups), len(index))

    # @unittest.expectedFailure
    def test_zero_group_followed_by_another_group_then_group_one(self):
        """Defect: split_by_index closes group 0 at last_zero, which it computes
        as index.index(1), the position of the first vertex of group 1. Here the
        first 1 is at 4, so group 0 swallows groups 0 and 2 and group 1 ends up
        with an empty slice. Actual result: [['a', 'b', 'c', 'd'], ['e', 'f'], []]."""
        self.assertEqual(
            split_by_index([0, 0, 2, 2, 1, 1], list(LETTERS[:6])),
            [["a", "b"], ["c", "d"], ["e", "f"]],
        )

    def test_non_contiguous_groups(self):
        """Defect: the group ends are accumulated from index.count(), which
        assumes each group id forms one contiguous run. On an interleaved index
        the values of the last run are lost: actual result [['a'], ['b', 'c']]."""
        self.assertEqual(
            split_by_index([0, 1, 0, 1], list("abcd")), [["a"], ["b"], ["c"], ["d"]]
        )


class GroupIdsCutTailTest(unittest.TestCase):
    def test_documented_minus_one_tail_convention(self):
        values = [0, 0, 0, 2, 2, 3, 3, -1, -1, -1, 0, 0, 0, 1, 1]
        groups, offsets = group_ids_cut_tail(values)
        self.assertEqual(groups, [0, 2, 3])
        self.assertEqual(offsets, [0, 3, 5, 7])
        # offsets[i] .. offsets[i + 1] bounds group i.
        self.assertEqual(len(offsets), len(groups) + 1)
        # The last offset is the first -1: the tail itself is not part of a group.
        self.assertEqual(offsets[-1], values.index(-1))

    def test_split_by_index_dict_keeps_only_the_head(self):
        values = [0, 0, 0, 2, 2, 3, 3, -1, -1, -1, 0, 0, 0, 1, 1]
        knots = [0.0, 0.1, 0.2, 1.0, 1.1, 2.0, 2.1, 9.0, 9.1, 9.2, 3.0, 3.1, 3.2, 4.0, 4.1]
        segments = split_by_index_dict(values, knots)
        self.assertEqual(segments, {0: [0.0, 0.1, 0.2], 2: [1.0, 1.1], 3: [2.0, 2.1]})
        # Segment 1 only exists in the mirrored copy after the tail, so it is lost.
        self.assertNotIn(1, segments)

    def test_minus_one_first_means_no_knot(self):
        self.assertEqual(group_ids_cut_tail([-1, -1, 0]), ([], []))
        self.assertEqual(split_by_index_dict([-1, 0, 0], [1.0, 2.0, 3.0]), {})

    def test_dict_to_list_missing_index_filled_pads_with_empty_lists(self):
        segments = {0: ["a"], 2: ["c", "d"]}
        self.assertEqual(
            dict_to_list_missing_index_filled(segments, 4),
            [["a"], [], ["c", "d"], []],
        )
        self.assertEqual(dict_to_list_missing_index_filled({}, 2), [[], []])
        # Ids outside range(segment_count) are ignored, not appended.
        self.assertEqual(dict_to_list_missing_index_filled({5: ["x"]}, 2), [[], []])


if __name__ == "__main__":
    unittest.main()
