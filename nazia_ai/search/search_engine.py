"""Search entry point for the CSE 3117 referee Minichess."""
from .iterative_deepening import iterative_search
from ..position import Position
from .time_manager import INTERNAL_SEARCH_LIMIT_MS, SAFETY_MARGIN_MS
from .search_stats import SearchStats

def choose_move(turn, budget_ms=1500, max_depth=7):
    position = Position.from_turn(turn)
    legal = position.legal_moves()
    if not legal:
        return None, SearchStats().to_dict()
    effective=min(INTERNAL_SEARCH_LIMIT_MS,max(0,int(budget_ms)-SAFETY_MARGIN_MS))
    return iterative_search(position, legal[0], effective, max_depth)
