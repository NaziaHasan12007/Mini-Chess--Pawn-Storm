from dataclasses import fields

from anita_work.heuristic_evaluator import (
    MAX_PHASE, PIECE_SQUARE_TABLES, _blend_scores, _game_phase,
    evaluate, evaluate_detailed,
)
from nazia_ai.position import BLACK, WHITE, Position


def asymmetric_legal_position():
    position = Position.initial()
    for move in ("b2b3", "b5b4", "c2c3", "c5c4", "b1a3"):
        assert move in position.legal_moves()
        position.make_move(move)
    return position


def color_rank_mirror(position):
    board = [["." for _ in range(5)] for _ in range(6)]
    for row in range(6):
        for col in range(5):
            piece = position.board[row][col]
            board[5 - row][col] = piece.swapcase() if piece != "." else "."
    return Position(board, 3 - position.side_to_move, position.halfmove_clock)


def test_nontrivial_color_rank_mirror_has_exactly_symmetric_side_to_move_score():
    position = asymmetric_legal_position()
    mirrored = color_rank_mirror(position)

    assert position.side_to_move == BLACK
    # The side to move is color-swapped too, so both scores use equivalent
    # player perspectives and should be equal.
    assert evaluate(position) == evaluate(mirrored)


def test_endgame_pawn_support_is_color_mirror_symmetric():
    position = Position(
        [list(row) for row in ("k....", ".....", ".p...", "..P..", ".....", "....K")],
        WHITE,
    )
    mirrored = color_rank_mirror(position)

    assert position.legal_moves() and not position.in_check()
    assert mirrored.legal_moves() and not mirrored.in_check()
    assert evaluate(position) == evaluate(mirrored)


def test_all_evaluation_components_and_scores_are_integers():
    position = asymmetric_legal_position()
    breakdown = evaluate_detailed(position)

    for field in fields(breakdown):
        assert type(getattr(breakdown, field.name)) is int
    assert type(breakdown.total) is int
    assert type(evaluate(position)) is int


def test_same_board_scores_flip_with_side_to_move():
    position = asymmetric_legal_position()
    white_to_move = position.copy()
    black_to_move = position.copy()
    white_to_move.side_to_move = WHITE
    black_to_move.side_to_move = BLACK

    assert evaluate(white_to_move) == -evaluate(black_to_move)


def test_breakdown_components_sum_to_total_and_evaluator_score():
    position = asymmetric_legal_position()
    breakdown = evaluate_detailed(position)

    assert breakdown.total == sum(getattr(breakdown, field.name) for field in fields(breakdown))
    assert breakdown.total == evaluate(position)


def test_evaluation_does_not_mutate_position():
    position = asymmetric_legal_position()
    board_before = [row[:] for row in position.board]
    side_before = position.side_to_move
    clock_before = position.halfmove_clock

    evaluate_detailed(position)

    assert position.board == board_before
    assert position.side_to_move == side_before
    assert position.halfmove_clock == clock_before


def pos(rows, side=WHITE):
    return Position([list(row) for row in rows], side)


def test_material_and_piece_square_tables_have_expected_direction_and_mirroring():
    kings = pos(("k....", ".....", ".....", ".....", ".....", "....K"))
    with_knight = pos(("k....", ".....", ".....", ".....", "...N.", "....K"))
    assert evaluate_detailed(with_knight).material - evaluate_detailed(kings).material == 320
    assert evaluate_detailed(color_rank_mirror(with_knight)).material == 320

    white = PIECE_SQUARE_TABLES["P"][WHITE]
    black = PIECE_SQUARE_TABLES["P"][BLACK]
    assert all(white[r][c] == black[5-r][c] for r in range(6) for c in range(5))
    assert white[0][2] > white[5][2]  # row 0 is rank 6; White advances upward
    assert black[5][2] > black[0][2]
    assert all(black[r][c] == white[5-r][c] for r in range(6) for c in range(5))


def test_pawn_advancement_and_promotion_urgency_are_positive_for_both_colors():
    white_early = pos(("k....", ".....", ".....", "P....", ".....", "....K"))
    white_urgent = pos(("k....", "P....", ".....", ".....", ".....", "....K"))
    assert evaluate_detailed(white_urgent).pawns > evaluate_detailed(white_early).pawns
    assert evaluate_detailed(white_urgent).piece_square > evaluate_detailed(white_early).piece_square

    mirrored_early, mirrored_urgent = color_rank_mirror(white_early), color_rank_mirror(white_urgent)
    assert evaluate_detailed(mirrored_urgent).pawns > evaluate_detailed(mirrored_early).pawns
    assert evaluate(mirrored_urgent) == evaluate(white_urgent)


def test_passed_pawn_bonus_exceeds_same_pawn_challenged_by_enemy_pawn():
    passed = pos(("k....", ".....", ".....", ".....", "P....", "....K"))
    challenged = pos(("k....", ".....", ".....", "p....", "P....", "....K"))
    assert evaluate_detailed(passed).pawns > evaluate_detailed(challenged).pawns
    assert evaluate(color_rank_mirror(passed)) == evaluate(passed)


def test_king_safety_penalizes_attacked_king_and_is_color_symmetric():
    exposed = pos(("k...r", ".....", ".....", ".....", ".....", "....K"))
    mirrored = color_rank_mirror(exposed)
    assert evaluate_detailed(exposed).king_safety < 0
    assert evaluate_detailed(mirrored).king_safety < 0
    assert evaluate(exposed) == evaluate(mirrored)


def test_mobility_rewards_more_available_piece_moves_for_both_colors():
    quiet = pos(("k....", ".....", ".....", ".....", ".....", "....K"))
    white_mobile = pos(("k....", ".....", ".....", ".....", "...N.", "....K"))
    assert evaluate_detailed(white_mobile).mobility > evaluate_detailed(quiet).mobility
    black_mobile = color_rank_mirror(white_mobile)
    assert evaluate_detailed(black_mobile).mobility > evaluate_detailed(color_rank_mirror(quiet)).mobility


def test_doubled_and_isolated_pawns_are_penalized():
    supported = pos(("k....", ".....", ".P...", ".....", "P....", "....K"))
    isolated = pos(("k....", ".....", ".....", ".....", "P....", "....K"))
    doubled = pos(("k....", ".....", "P....", ".....", "P....", "....K"))
    assert evaluate_detailed(isolated).pawns < evaluate_detailed(supported).pawns
    # Two doubled pawns still earn two advancement bonuses, but their score
    # is lower than two equally advanced pawns on separate files.
    separated = pos(("k....", ".....", ".P...", ".....", "P....", "....K"))
    assert evaluate_detailed(doubled).pawns < evaluate_detailed(separated).pawns
    assert evaluate_detailed(color_rank_mirror(doubled)).pawns == evaluate_detailed(doubled).pawns


def test_tapered_king_table_and_endgame_activity_favor_central_king():
    # With only kings phase is zero, so the king's centralization term is active.
    edge = pos(("k....", ".....", ".....", ".....", "P....", "....K"))
    center = pos(("k....", ".....", ".....", "..K..", "P....", "....."))
    assert evaluate_detailed(center).endgame > evaluate_detailed(edge).endgame
    assert evaluate(center) == evaluate(color_rank_mirror(center))

    # In a middlegame the same king centralization is discouraged; in an
    # ending its piece-square score switches toward activity.
    from anita_work.heuristic_evaluator import _piece_square, MAX_PHASE
    assert _piece_square("K", 3, 2, WHITE, MAX_PHASE) < _piece_square("K", 5, 4, WHITE, MAX_PHASE)
    assert _piece_square("K", 3, 2, WHITE, 0) > _piece_square("K", 5, 4, WHITE, 0)


def test_breakdown_exposes_every_scoring_bucket_and_adds_exactly():
    detail = evaluate_detailed(asymmetric_legal_position())
    assert set(detail.to_dict()) == {
        "material", "piece_square", "pawns", "king_safety", "mobility", "endgame", "total"
    }
    assert detail.total == sum((detail.material, detail.piece_square, detail.pawns,
                                detail.king_safety, detail.mobility, detail.endgame))


def test_overall_taper_is_exact_at_full_middlegame_and_endgame_phase():
    opening = Position.initial()
    ending = pos(("k....", ".....", ".....", ".....", "P....", "....K"))
    assert _game_phase(opening.board) == MAX_PHASE
    assert _game_phase(ending.board) == 0
    assert _blend_scores(123, -47, MAX_PHASE) == 123
    assert _blend_scores(123, -47, 0) == -47


def test_overall_taper_interpolates_components_at_intermediate_phase():
    phase = MAX_PHASE // 2
    blended = _blend_scores(123, -47, phase)
    assert blended == 38  # trunc_toward_zero((123*20 + -47*20) / 40)
    assert _blend_scores(-123, 47, phase) == -blended


def test_overall_taper_is_color_symmetric_at_each_phase():
    opening = Position.initial()
    ending = pos(("k....", ".....", ".....", ".....", "P....", "....K"))
    intermediate = Position.initial()
    intermediate.board[0][1] = "."  # remove Black's queen: phase 31
    assert _game_phase(intermediate.board) == 31

    for position in (opening, ending, intermediate):
        assert evaluate(position) == evaluate(color_rank_mirror(position))
        detail = evaluate_detailed(position)
        mirror_detail = evaluate_detailed(color_rank_mirror(position))
        assert detail.total == mirror_detail.total


def test_tapered_scores_remain_integer_and_breakdown_matches_total():
    positions = [Position.initial(),
                 pos(("k....", ".....", ".....", ".....", "P....", "....K")),
                 Position.initial()]
    positions[-1].board[0][1] = "."
    for position in positions:
        for side in (WHITE, BLACK):
            position.side_to_move = side
            detail = evaluate_detailed(position)
            assert all(type(value) is int for value in detail.to_dict().values())
            assert detail.total == sum((detail.material, detail.piece_square, detail.pawns,
                                        detail.king_safety, detail.mobility, detail.endgame))
            assert detail.total == evaluate(position)
