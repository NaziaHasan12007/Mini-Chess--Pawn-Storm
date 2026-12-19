import time
from nazia_ai.position import Position
from nazia_ai.search.search_engine import choose_move
from nazia_ai.search.iterative_deepening import iterative_search
from nazia_ai.search.pruning import Searcher
from nazia_ai.search.transposition_table import TranspositionTable
from nazia_ai.integration import evaluator_adapter, ordering_adapter

def test_public_path_calls_adapters_and_returns_legal_move(monkeypatch):
    seen={'eval':0,'order':0}
    def ev(p): seen['eval']+=1;return 0
    def order(p,moves,side,ply,tt,pv,killers,history): seen['order']+=1;return list(reversed(moves))
    monkeypatch.setattr(evaluator_adapter,'_external',(ev,'side_to_move'))
    monkeypatch.setattr(ordering_adapter,'_external',order)
    p=Position.initial();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0,'history':[]}
    move,stats=choose_move(turn,350,2)
    assert move in p.legal_moves() and stats['completed_depth']==2
    assert seen['eval'] and seen['order']

def test_zero_budget_path_preserves_position():
    p=Position.initial();before=p.copy();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0,'history':[]}
    m,stats=choose_move(turn,100,7)
    assert m in p.legal_moves() and stats['completed_depth']==0
    assert p==before

def test_recursive_timeout_restores_position():
    p=Position.initial();before=p.copy()
    class Boom:
        n=0
        def __call__(self,*args):
            self.n+=1
            if self.n>1: raise RuntimeError('injected ordering failure')
            return args[1]
    s=Searcher(time.monotonic()+10,lambda p:0,Boom(),TranspositionTable(),use_pvs=False)
    try:s.negamax(p,2,-100000,100000)
    except RuntimeError:pass
    assert p==before

def test_public_terminal_result_has_no_move():
    p=Position([list(x) for x in ('kKR..','.....','.....','.....','.....','.....')],2)
    turn={'board':[''.join(r) for r in p.board],'you':2,'ply':1,'history':[]}
    move,stats=choose_move(turn,1000)
    assert move is None and stats['completed_depth']==0
