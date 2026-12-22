"""Fixed-depth A/B comparison of legal generator order and Afroza's orderer."""

from time import monotonic, perf_counter

from nazia_ai.integration.evaluator_adapter import evaluate
from nazia_ai.position import Position
from nazia_ai.search.pruning import MATE, Searcher
from nazia_ai.search.transposition_table import TranspositionTable
from .move_orderer import order_moves


# A deterministic legal game provides positions at different stages.
OPENING_LINE = (
    "d2d3", "d5d4", "b2b3", "e5e4", "d3e4", "d6e4",
    "d1d3", "e6d6", "d3e4", "a5a4", "e4c6", "b6c6",
    "e1d2", "a4b3", "a2b3", "a6b6", "c1b2", "b5b4",
)


def fixtures():
    position = Position.initial()
    yield "opening", position.copy()
    for ply, move in enumerate(OPENING_LINE, 1):
        if move not in position.legal_moves():
            raise ValueError(f"Invalid benchmark line at ply {ply}: {move}")
        position.make_move(move)
        if ply in (6, 12, 18):
            yield f"after-{ply}-plies", position.copy()


def unordered(position, candidates, ply=0, tt_move=None, pv_move=None,
              killers=None, history=None):
    return list(candidates)


def ordered(position, candidates, ply=0, tt_move=None, pv_move=None,
            killers=None, history=None):
    return order_moves(position, candidates, position.side_to_move, ply,
                       tt_move, pv_move, (killers or {}).get(ply, ()), history)


def run_search(position, depth, ordering, seconds):
    """Run a fresh search with identical settings for each ordering."""
    board = position.copy()
    searcher = Searcher(monotonic() + seconds, evaluate, ordering,
                        TranspositionTable(), use_lmr=False, use_pvs=False)
    start = perf_counter()
    try:
        score = searcher.negamax(board, depth, -MATE, MATE)
        completed = True
    except TimeoutError:
        score = None
        completed = False
    elapsed = (perf_counter() - start) * 1000
    if board != position:
        raise RuntimeError("Search did not restore the position")
    return {
        "completed": completed,
        "score": score,
        "nodes": searcher.nodes,
        "qnodes": searcher.qnodes,
        "beta_cutoffs": searcher.cutoffs,
        "tt_hits": searcher.tt.hits,
        "elapsed_ms": round(elapsed, 3),
    }


def compare(position, depth=3, seconds=20):
    if depth < 1 or seconds <= 0:
        raise ValueError("depth and seconds must be positive")
    baseline = run_search(position, depth, unordered, seconds)
    ranked = run_search(position, depth, ordered, seconds)
    complete = baseline["completed"] and ranked["completed"]
    return {
        "depth": depth,
        "unordered": baseline,
        "ordered": ranked,
        "scores_match": baseline["score"] == ranked["score"] if complete else None,
        "node_reduction_pct": (
            round(100 * (baseline["nodes"] - ranked["nodes"]) / baseline["nodes"], 2)
            if complete and baseline["nodes"] else None
        ),
    }
