"""Move ordering for the shared Python search adapter."""

# Centipawns. Keep these aligned with the evaluator's material values.
PIECE_VALUES = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 20000}


def order_moves(position, candidates, side=None, ply=0, tt_move=None,
                pv_move=None, killers=None, history=None):
    """Return a stable ordering of the supplied legal coordinate moves.

    The search adapter supplies the position before any move is made.
    TT and PV moves are prioritized only when present in candidates.
    Promotions precede other captures, then quiet killers and history.
    The adapter supplies killers for the current ply and history keyed by
    (side, move). No search state is modified here.
    """
    board = position.board
    if side is None:
        side = position.side_to_move
    killer_rank = {}
    for index, move in enumerate(killers or ()):
        killer_rank.setdefault(move, index)
    history = history or {}

    def priority(move):
        source_row = 6 - int(move[1])
        source_col = ord(move[0]) - ord("a")
        target_row = 6 - int(move[3])
        target_col = ord(move[2]) - ord("a")
        attacker = board[source_row][source_col].upper()
        victim = board[target_row][target_col]
        promotion = (attacker == "P" and
                     ((side == 1 and target_row == 0) or
                      (side == 2 and target_row == 5)))
        capture = victim != "."
        if capture:
            victim_value = PIECE_VALUES[victim.upper()]
            attacker_value = PIECE_VALUES[attacker]
        else:
            victim_value = attacker_value = 0
        # Killer and history scores apply to quiet, non-promotion moves.
        quiet = not capture and not promotion
        is_killer = quiet and move in killer_rank
        killer_priority = -killer_rank[move] if is_killer else 0
        history_score = history.get((side, move), 0) if quiet else 0
        return (move == tt_move, move == pv_move, promotion, capture,
                victim_value, -attacker_value, is_killer, killer_priority,
                history_score)

    # Python's sort is stable, including with reverse=True.
    return sorted(candidates, key=priority, reverse=True)
