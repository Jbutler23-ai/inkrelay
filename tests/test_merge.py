from itertools import permutations
import unittest

from inkrelay import MergeError, materialize, merge_logs


def operation(actor, clock, x=0, shape="box", deleted=False):
    return {"actor": actor, "clock": clock, "shape": shape,
            "value": None if deleted else {"x": x, "y": 0, "width": 10, "height": 10}}


class MergeTests(unittest.TestCase):
    def test_delivery_order_and_duplicates_do_not_change_state(self):
        writes = [operation("a", 1), operation("a", 2, 5), operation("b", 2, 9)]
        for order in permutations(writes):
            merged = merge_logs(list(order), list(order))
            self.assertEqual(len(merged), 3)
            self.assertEqual(materialize(merged)["box"]["x"], 9)

    def test_union_is_associative_commutative_and_idempotent(self):
        a, b, c = [operation("a", 1)], [operation("b", 2)], [operation("c", 3)]
        self.assertEqual(merge_logs(a, b), merge_logs(b, a))
        self.assertEqual(merge_logs(merge_logs(a, b), c), merge_logs(a, merge_logs(b, c)))
        self.assertEqual(merge_logs(a, a), merge_logs(a))

    def test_delete_survives_old_delivery_and_new_write_recreates(self):
        old = operation("a", 1, 3)
        deleted = operation("b", 2, deleted=True)
        merged = merge_logs([deleted], [old])
        self.assertEqual(materialize(merged), {})
        self.assertEqual(len(merged), 2)
        new = operation("a", 3, 7)
        self.assertEqual(materialize(merge_logs(merged, [new]))["box"]["x"], 7)

    def test_operation_ids_cannot_be_reused(self):
        with self.assertRaisesRegex(MergeError, "Conflicting operation ID"):
            merge_logs([operation("a", 1)], [operation("a", 1, shape="other")])

    def test_concurrent_write_can_win_over_deletion(self):
        deleted = operation("a", 2, deleted=True)
        concurrent = operation("b", 2, 8)
        self.assertEqual(materialize(merge_logs([deleted], [concurrent]))["box"]["x"], 8)

    def test_concurrent_coordinates_replace_the_whole_rectangle(self):
        horizontal = operation("a", 2, 5)
        vertical = operation("b", 2, 0)
        vertical["value"]["y"] = 7
        self.assertEqual(materialize(merge_logs([horizontal], [vertical]))["box"],
                         {"x": 0, "y": 7, "width": 10, "height": 10})

    def test_values_are_not_aliased_with_input_or_previous_reads(self):
        source = operation("a", 1, 4)
        merged = merge_logs([source])
        source["value"]["x"] = 99
        view = materialize(merged)
        view["box"]["x"] = 88
        self.assertEqual(materialize(merged)["box"]["x"], 4)

    def test_invalid_input(self):
        bad = [None, {}, operation("bad actor", 1), operation("a", True), operation("a", 0)]
        item = operation("a", 1)
        item["value"]["height"] = 0
        bad.append(item)
        item = operation("a", 1)
        item["value"]["x"] = float("nan")
        bad.append(item)
        for item in bad:
            with self.subTest(item=item), self.assertRaises(MergeError):
                merge_logs([item])
        with self.assertRaises(MergeError):
            merge_logs({})

    def test_distinct_operation_limit(self):
        with self.assertRaisesRegex(MergeError, "10000"):
            merge_logs([operation("a", clock) for clock in range(1, 10_002)])


if __name__ == "__main__":
    unittest.main()
