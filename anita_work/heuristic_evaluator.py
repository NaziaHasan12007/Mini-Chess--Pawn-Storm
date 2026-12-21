"""Position evaluation for the fixed 6x5 tournament MiniChess variant.

All component scores and ``evaluate`` results are side-to-move centipawns.
The evaluator is deliberately read-only: it never makes moves on the supplied
position, so it is safe to call from alpha-beta and quiescence nodes.
"""
from dataclasses import dataclass

from nazia_ai.position import BLACK, WHITE, side_of


PIECE_VALUES = {"P": 100, "N": 320, "B": 330, "R": 500, "Q": 900, "K": 0}
MATERIAL_PHASE = {"N": 3, "B": 3, "R": 5, "Q": 9}
# The 6x5 start position has one knight, bishop, rook, and queen per side.
MAX_PHASE = 2 * (3 + 3 + 5 + 9)  # 40 for the full MiniChess material set


@dataclass(frozen=True)
class EvaluationBreakdown:
    """Signed side-to-move centipawn contributions; total is their sum."""

    material: int = 0
    piece_square: int = 0
    pawns: int = 0
    king_safety: int = 0
    mobility: int = 0
    endgame: int = 0

    @property
    def total(self):
        return (self.material + self.piece_square + self.pawns +
                self.king_safety + self.mobility + self.endgame)

    def to_dict(self):
        return {
            "material": self.material,
            "piece_square": self.piece_square,
            "pawns": self.pawns,
            "king_safety": self.king_safety,
            "mobility": self.mobility,
            "endgame": self.endgame,
            "total": self.total,
        }


def _forward_progress(row, side):
    """Pawn progress measured from its own home rank, in [0, 5]."""
    return 5 - row if side == WHITE else row


def _center_score(row, col):
    # Central files matter most on a five-file board; middle ranks are useful
    # for pieces but less important than central files. Store twice the old
    # score so every table calculation can remain integer-only.
    return 12 - abs(2 - col) * 4 - abs(5 - 2 * row)


def _trunc_div(numerator, denominator):
    """Integer division rounded toward zero, matching int(a / b)."""
    quotient = abs(numerator) // denominator
    return -quotient if numerator < 0 else quotient


def _blend_scores(middlegame, endgame, phase):
    """Blend white-relative centipawns, rounding toward zero symmetrically."""
    return _trunc_div(
        middlegame * phase + endgame * (MAX_PHASE - phase), MAX_PHASE
    )


def _game_phase(board):
    """Remaining non-pawn material phase, clamped to the initial maximum."""
    phase = sum(
        MATERIAL_PHASE.get(piece.upper(), 0)
        for row in board for piece in row if piece != "."
    )
    return min(MAX_PHASE, phase)


def _piece_square(kind, row, col, side, phase):
    progress = _forward_progress(row, side)
    center = _center_score(row, col)
    if kind == "P":
        return progress * 7 + center
    if kind == "N":
        return _trunc_div(center * 7, 2)
    if kind == "B":
        return center * 2
    if kind == "R":
        return progress * 2 + (3 if col in (1, 2, 3) else 0)
    if kind == "Q":
        return center
    # Keep kings sheltered in the middlegame; centralize them as material
    # disappears. phase is in [0, MAX_PHASE].
    shelter = -_trunc_div(center * 5, 2) - max(0, progress - 2) * 3
    activity = _trunc_div(center * 7, 2) + progress * 2
    return _blend_scores(shelter, activity, phase)


def _mobility_and_attack_maps(board):
    """Build pseudo-mobility totals and attacked-square maps in one board scan."""
    attacks = {
        WHITE: [[False] * 5 for _ in range(6)],
        BLACK: [[False] * 5 for _ in range(6)],
    }
    mobility = {WHITE: 0, BLACK: 0}

    for row in range(6):
        for col in range(5):
            piece = board[row][col]
            if piece == ".":
                continue
            side = WHITE if piece.isupper() else BLACK
            kind = piece.upper()

            if kind == "P":
                dr = -1 if side == WHITE else 1
                next_row = row + dr
                promotes = next_row in (0, 5)
                if 0 <= next_row < 6:
                    if board[next_row][col] == ".":
                        mobility[side] += 1 + (2 if promotes else 0)
                    for dc in (-1, 1):
                        next_col = col + dc
                        if not 0 <= next_col < 5:
                            continue
                        attacks[side][next_row][next_col] = True
                        target = board[next_row][next_col]
                        if target != "." and target.isupper() != piece.isupper() and promotes:
                            mobility[side] += 2
                continue

            if kind == "N":
                directions = ((-2,-1),(-2,1),(-1,-2),(-1,2),
                              (1,-2),(1,2),(2,-1),(2,1))
                sliding = False
            elif kind == "K":
                directions = ((dr, dc) for dr in (-1, 0, 1)
                              for dc in (-1, 0, 1) if dr or dc)
                sliding = False
            elif kind == "R":
                directions = ((0,1),(0,-1),(1,0),(-1,0))
                sliding = True
            elif kind == "B":
                directions = ((1,1),(1,-1),(-1,1),(-1,-1))
                sliding = True
            else:  # Queen
                directions = ((0,1),(0,-1),(1,0),(-1,0),
                              (1,1),(1,-1),(-1,1),(-1,-1))
                sliding = True

            for dr, dc in directions:
                target_row, target_col = row + dr, col + dc
                while 0 <= target_row < 6 and 0 <= target_col < 5:
                    attacks[side][target_row][target_col] = True
                    target = board[target_row][target_col]
                    if target == ".":
                        mobility[side] += 1
                    else:
                        # Captures were generated but intentionally had zero
                        # mobility weight in the previous evaluator.
                        break
                    if not sliding:
                        break
                    target_row += dr
                    target_col += dc

    return mobility, attacks


# Fixed geometry tables are generated once for each color. Rows match the
# referee board (row 0 is rank 6); mirrored entries preserve color symmetry.
PIECE_SQUARE_TABLES = {
    kind: {
        side: tuple(tuple(_piece_square(kind, r, c, side, MAX_PHASE)
                          for c in range(5)) for r in range(6))
        for side in (WHITE, BLACK)
    }
    for kind in ("P", "N", "B", "R", "Q")
}


class HeuristicEvaluator:
    """Fast tapered evaluator with a detailed, additive score breakdown."""

    def evaluate_detailed(self, position, config=None):
        if position.is_draw():
            return EvaluationBreakdown()

        board = position.board
        phase = _game_phase(board)

        # Each visible breakdown bucket has separate middlegame and endgame
        # values. Phase-invariant terms are copied to both accumulators so
        # their established values and weights are preserved by blending.
        middlegame = {
            "material": 0, "piece_square": 0, "pawns": 0,
            "king_safety": 0, "mobility": 0, "endgame": 0,
        }
        endgame = dict(middlegame)
        pawns = {WHITE: [], BLACK: []}
        pawn_files = {WHITE: [0] * 5, BLACK: [0] * 5}
        kings = {WHITE: None, BLACK: None}
        for r in range(6):
            for c in range(5):
                piece = board[r][c]
                if piece == ".":
                    continue
                side = side_of(piece)
                kind = piece.upper()
                sign = 1 if side == WHITE else -1
                material_value = sign * PIECE_VALUES[kind]
                middlegame["material"] += material_value
                endgame["material"] += material_value
                if kind == "K":
                    center = _center_score(r, c)
                    progress = _forward_progress(r, side)
                    shelter = -_trunc_div(center * 5, 2) - max(0, progress - 2) * 3
                    activity = _trunc_div(center * 7, 2) + progress * 2
                    middlegame["piece_square"] += sign * shelter
                    endgame["piece_square"] += sign * activity
                else:
                    pst_value = sign * PIECE_SQUARE_TABLES[kind][side][r][c]
                    middlegame["piece_square"] += pst_value
                    endgame["piece_square"] += pst_value
                if kind == "P":
                    pawns[side].append((r, c))
                    pawn_files[side][c] += 1
                elif kind == "K" and kings[side] is None:
                    kings[side] = (r, c)

        mobility_counts, attacks = _mobility_and_attack_maps(board)

        # Pawn structure and passed-pawn bonuses. A pawn is passed when no
        # enemy pawn can occupy its file or an adjacent file ahead of it.
        for side in (WHITE, BLACK):
            sign = 1 if side == WHITE else -1
            enemies = pawns[3 - side]
            for r, c in pawns[side]:
                progress = _forward_progress(r, side)
                if pawn_files[side][c] > 1:
                    middlegame["pawns"] -= sign * 12  # doubled pawn
                if not any(pawn_files[side][f] for f in (c - 1, c + 1) if 0 <= f < 5):
                    middlegame["pawns"] -= sign * 10  # isolated pawn
                # Enemy pawns in front of this pawn on adjacent files can
                # stop it; enemy pawns behind it cannot.
                challenged = any(
                    abs(ec - c) <= 1 and
                    ((er < r) if side == WHITE else (er > r))
                    for er, ec in enemies
                )
                if not challenged:
                    # Passed pawns become especially dangerous near promotion.
                    middlegame["pawns"] += sign * (12 + progress * progress * 5)
                if progress >= 4:
                    middlegame["pawns"] += sign * (12 + progress * 5)  # promotion threat

        # These pawn terms do not depend on phase, so retain their existing
        # score in the endgame accumulator as well.
        endgame["pawns"] = middlegame["pawns"]

        # King safety combines current check, attacked adjacent escape squares,
        # and nearby friendly pawn shelter. The cap avoids extreme static scores.
        for side in (WHITE, BLACK):
            sign = 1 if side == WHITE else -1
            king = kings[side]
            if king is None:
                continue
            kr, kc = king
            danger = 50 if attacks[3 - side][kr][kc] else 0
            unsafe = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if not (dr or dc):
                        continue
                    r, c = kr + dr, kc + dc
                    if 0 <= r < 6 and 0 <= c < 5 and attacks[3 - side][r][c]:
                        unsafe += 1
            danger += min(unsafe, 5) * 7
            shelter = 0
            pawn = "P" if side == WHITE else "p"
            for dc in (-1, 0, 1):
                c = kc + dc
                r = kr + (1 if side == WHITE else -1)
                if 0 <= r < 6 and 0 <= c < 5 and board[r][c] == pawn:
                    shelter += 4
            king_penalty = max(-20, min(90, danger - shelter))
            middlegame["king_safety"] -= sign * king_penalty

        # Use the shared pseudo-mobility scan above; captures remain discounted
        # exactly as before and no legal move generation is needed here.
        for side in (WHITE, BLACK):
            sign = 1 if side == WHITE else -1
            mobility_value = sign * min(mobility_counts[side], 24) * 2
            middlegame["mobility"] += mobility_value
            endgame["mobility"] += mobility_value

        # Endgame king activity is always scored into the endgame accumulator;
        # the overall phase blend controls how much it affects the result.
        for side in (WHITE, BLACK):
            sign = 1 if side == WHITE else -1
            king = kings[side]
            if king is None:
                continue
            kr, kc = king
            endgame["endgame"] += sign * _trunc_div(_center_score(kr, kc) * 14, 6)
            for pr, pc in pawns[side]:
                distance = abs(kr - pr) + abs(kc - pc)
                pawn_support = max(0, 5 - distance) * 14 // 4
                endgame["endgame"] += sign * pawn_support

        blended = {
            component: _blend_scores(middlegame[component], endgame[component], phase)
            for component in middlegame
        }

        sign = 1 if position.side_to_move == WHITE else -1
        return EvaluationBreakdown(
            material=sign * blended["material"],
            piece_square=sign * blended["piece_square"],
            pawns=sign * blended["pawns"],
            king_safety=sign * blended["king_safety"],
            mobility=sign * blended["mobility"],
            endgame=sign * blended["endgame"],
        )

    def evaluate(self, position, config=None):
        return self.evaluate_detailed(position, config).total


_DEFAULT_EVALUATOR = HeuristicEvaluator()


def evaluate(position):
    """Drop-in side-to-move evaluator used by the existing Python search."""
    return _DEFAULT_EVALUATOR.evaluate(position)


def evaluate_detailed(position, config=None):
    """Return component scores; all fields are side-to-move centipawns."""
    return _DEFAULT_EVALUATOR.evaluate_detailed(position, config)
