from nazia_ai.position import Position, perft
from nazia_ai.search.zobrist_hash import zobrist_hash
from nazia_ai.search.transposition_table import TranspositionTable, EXACT
from nazia_ai.search.search_engine import choose_move
from nazia_ai.search.pruning import Searcher
from nazia_ai.search.quiescence import quiescence
from nazia_ai.integration.evaluator_adapter import evaluate
from nazia_ai.integration.ordering_adapter import order_moves

class Stub:
    def __init__(self): self.nodes=0; self.qnodes=0
    def check_time(self): pass
    def evaluator(self,p): return 0

def test_official_perft():
    p=Position.initial()
    assert [perft(p,d) for d in range(1,6)]==[7,49,450,4168,45513]

def test_zobrist_state_and_restoration():
    p=Position.initial();h=zobrist_hash(p);m=p.legal_moves()[0];u=p.make_move(m)
    assert h!=zobrist_hash(p);p.unmake_move(m,u);assert h==zobrist_hash(p)

def test_tt_valid_entries_and_intentional_collision(monkeypatch):
    p=Position.initial();q=p.copy();q.board[4][0]='.';q.board[3][0]='P'
    tt=TranspositionTable();k=tt.key(p);tt.put(k,3,10,EXACT,'a2a3',p)
    assert tt.get(k,p).score==10
    assert tt.get(tt.key(q),q) is None
    monkeypatch.setattr('nazia_ai.search.zobrist_hash.zobrist_hash',lambda _:k)
    assert tt.get(k,q) is None

def test_search_stats_public_result():
    p=Position.initial();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0}
    m,info=choose_move(turn,300,3)
    assert m in p.legal_moves() and info['completed_depth']==3 and info['nodes']>0
    assert info['elapsed_ms']>0 and info['tt_hits']>=0 and info['timed_out'] is False

def test_timeout_preserves_legal_fallback():
    p=Position.initial();turn={'board':[''.join(r) for r in p.board],'you':1,'ply':0}
    m,info=choose_move(turn,0,7)
    assert m in p.legal_moves() and info['completed_depth']==0 and info['timed_out']

def test_quiescence_checkmate():
    mate=Position([list(x) for x in ('kKR..','.....','.....','.....','.....','.....')],2)
    assert mate.in_check() and not mate.legal_moves()
    assert quiescence(Stub(),mate,-100000,100000,4)==-99996

def test_stalemate():
    stale=Position([list(x) for x in ('k.K..','.R...','.....','.....','.....','.....')],2)
    assert not stale.in_check()
    assert stale.legal_moves()==[]

def test_adapter_preserves_candidates():
    p=Position.initial();moves=p.legal_moves()
    assert order_moves(p,moves)==moves
    assert evaluate(p)==0
