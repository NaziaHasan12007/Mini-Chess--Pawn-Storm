import time
from nazia_ai.position import Position, WHITE
from nazia_ai.search.pruning import Searcher, MATE
from nazia_ai.search.transposition_table import TranspositionTable
from nazia_ai.integration.evaluator_adapter import evaluate
from nazia_ai.integration.ordering_adapter import order_moves

VALUES={'P':100,'N':320,'B':330,'R':500,'Q':900,'K':0}
def white_eval(p):
    return sum(VALUES[x.upper()]*(1 if x.isupper() else -1) for row in p.board for x in row if x!='.')

def reference_minimax_white(p,depth,ply=0):
    if p.is_draw():return 0
    moves=p.legal_moves()
    if not moves:return (-MATE+ply) if p.in_check() and p.side_to_move==2 else (MATE-ply) if p.in_check() else 0
    if depth==0:return white_eval(p)
    vals=[]
    for m in moves:
        u=p.make_move(m)
        try: vals.append(reference_minimax_white(p,depth-1,ply+1))
        finally:p.unmake_move(m,u)
    return max(vals) if p.side_to_move==WHITE else min(vals)

def reference_negamax(p,depth):
    score=reference_minimax_white(p,depth)
    return score if p.side_to_move==WHITE else -score

def test_independent_minimax_and_alpha_beta_match_negamax_both_sides():
    starts=[Position.initial()]
    black=Position.initial(); black.side_to_move=2; starts.append(black)
    for p in starts:
        for d in (1,):
            expected=reference_negamax(p,d)
            s=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable())
            got=s.negamax(p,d,-MATE,MATE)
            assert got==expected

def test_pvs_matches_full_window_alpha_beta():
    for p in (Position.initial(),):
        base=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_pvs=False)
        pvs=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_pvs=True)
        assert base.negamax(p,2,-MATE,MATE)==pvs.negamax(p,2,-MATE,MATE)

def test_lmr_disabled_default_and_enabled_safe_on_opening():
    p=Position.initial()
    baseline=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_lmr=False)
    reduced=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_lmr=True)
    assert baseline.negamax(p,3,-MATE,MATE)==reduced.negamax(p,3,-MATE,MATE)
