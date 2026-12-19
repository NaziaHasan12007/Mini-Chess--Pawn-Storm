import time
from nazia_ai.position import Position
from nazia_ai.search.search_engine import choose_move
from nazia_ai.search.iterative_deepening import iterative_search
from nazia_ai.search.pruning import Searcher
from nazia_ai.search.transposition_table import TranspositionTable
from nazia_ai.integration.evaluator_adapter import evaluate
from nazia_ai.integration.ordering_adapter import order_moves

def test_public_pv_is_legal_and_starts_with_move():
    p=Position.initial();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0,'history':[]}
    move,info=choose_move(turn,500,3)
    assert info['principal_variation'][0]==move
    q=p.copy()
    for m in info['principal_variation']:
        assert m in q.legal_moves()
        q.make_move(m)

def test_pvs_and_full_window_match_middlegame_and_black():
    positions=[Position.initial()]
    p=Position.initial()
    for m in ('b2b3','b5b4','c2c3','c5c4'):p.make_move(m)
    positions.append(p)
    black=Position.initial();black.side_to_move=2;positions.append(black)
    for pos in positions:
        a=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_pvs=False)
        b=Searcher(time.monotonic()+10,evaluate,order_moves,TranspositionTable(),use_pvs=True)
        assert a.negamax(pos,2,-100000,100000)==b.negamax(pos,2,-100000,100000)

def test_root_timeout_keeps_fallback_and_pv():
    p=Position.initial();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0,'history':[]}
    m,info=choose_move(turn,100,7)
    assert m in p.legal_moves()
    assert info['principal_variation'] and info['principal_variation'][0]==m

def test_aspiration_matches_full_window():
    p=Position.initial()
    a,sa=iterative_search(p.copy(),p.legal_moves()[0],300,3,use_aspiration=True)
    b,sb=iterative_search(p.copy(),p.legal_moves()[0],300,3,use_aspiration=False)
    assert sa['completed_depth']==sb['completed_depth']==3
    assert sa['score']==sb['score'] and a in p.legal_moves() and b in p.legal_moves()
