import unittest

from afroza_ai.ordering import order_moves
from nazia_ai.position import Position
from nazia_ai.integration import ordering_adapter


def capture_position():
    return Position([list(row) for row in (
        ".q.rk", "P....", ".R.R.", ".....", ".....", "....K"
    )])


class MoveOrderingTests(unittest.TestCase):
    def test_mvv_lva_and_input_unchanged(self):
        position = capture_position()
        moves = ["d4d6", "b4b6", "a5b6"]
        self.assertTrue(all(move in position.legal_moves() for move in moves))
        before = position.copy()
        self.assertEqual(order_moves(position, moves), ["a5b6", "b4b6", "d4d6"])
        self.assertEqual(moves, ["d4d6", "b4b6", "a5b6"])
        self.assertEqual(position, before)

    def test_tt_then_pv_only_if_present(self):
        position = capture_position()
        moves = ["d4d6", "b4b6", "a5b6"]
        self.assertEqual(
            order_moves(position, moves, tt_move="d4d6", pv_move="b4b6"),
            ["d4d6", "b4b6", "a5b6"],
        )
        self.assertEqual(
            order_moves(position, moves, tt_move="e1e2"),
            ["a5b6", "b4b6", "d4d6"],
        )

    def test_quiet_moves_keep_input_order_and_duplicates(self):
        position = Position.initial()
        moves = position.legal_moves()[:3]
        moves.append(moves[0])
        self.assertEqual(order_moves(position, moves), moves)
        self.assertEqual(order_moves(position, []), [])

    def test_search_adapter_uses_orderer_by_default(self):
        position = capture_position()
        moves = ["d4d6", "b4b6", "a5b6"]
        self.assertEqual(ordering_adapter.order_moves(position, moves),
                         ["a5b6", "b4b6", "d4d6"])

    def test_promotions_for_both_colors(self):
        cases = [
            (Position([list(r) for r in (
                ".r..k", "P....", ".....", ".....", ".....", "....K"
            )], 1), "a5a6", "a5b6", "e1e2"),
            (Position([list(r) for r in (
                "....k", ".....", ".....", ".....", "p....", ".R..K"
            )], 2), "a2a1", "a2b1", "e6e5"),
        ]
        for position, advance, capture, quiet in cases:
            with self.subTest(side=position.side_to_move):
                moves = [quiet, advance, capture]
                self.assertTrue(all(m in position.legal_moves() for m in moves))
                self.assertEqual(order_moves(position, moves),
                                 [capture, advance, quiet])
                self.assertEqual(order_moves(position, moves, tt_move=quiet)[0], quiet)

    def test_killers_and_history_use_search_contract(self):
        position = Position.initial()
        a, b, c, d = position.legal_moves()[:4]
        moves = [a, b, c, d]
        killers = {2: [c, b], 3: [a]}
        history = {(1, d): 100, (2, a): 999}
        self.assertEqual(
            ordering_adapter.order_moves(position, moves, ply=2,
                                         killers=killers, history=history),
            [c, b, d, a],
        )
        self.assertEqual(moves, [a, b, c, d])
        self.assertEqual(killers[2], [c, b])
        self.assertEqual(history, {(1, d): 100, (2, a): 999})

    def test_history_ties_and_duplicate_killers(self):
        position = Position.initial()
        a, b, c = position.legal_moves()[:3]
        self.assertEqual(
            order_moves(position, [a, b, c], killers=[c, c],
                        history={(1, b): 10}),
            [c, b, a],
        )


if __name__ == "__main__":
    unittest.main()
