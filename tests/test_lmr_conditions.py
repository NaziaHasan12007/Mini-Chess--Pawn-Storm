import time
from nazia_ai.position import Position
from nazia_ai.search.pruning import Searcher
from nazia_ai.search.transposition_table import TranspositionTable
from nazia_ai.integration.evaluator_adapter import evaluate
from nazia_ai.integration.ordering_adapter import order_moves

def run(p,depth,lmr):
    before=p.copy();s=Searcher(time.monotonic()+15,evaluate,order_moves,TranspositionTable(),use_lmr=lmr)
    score=s.negamax(p,depth,-100000,100000)
    assert p==before
    return score,s

def test_lmr_only_applies_to_later_eligible_quiet_moves():
    p=Position.initial()
    _,shallow=run(p,3,True)
    assert shallow.lmr_reductions==0
    _,deep=run(p,4,True)
    assert deep.lmr_reductions>0

def test_lmr_matches_baseline_on_opening_and_tactical_fixture():
    boards=[Position.initial(),Position([list(x) for x in ('k...r','p....','..q..','..R..','....P','...QK')],2)]
    for p in boards:
        for d in (3,4):
            score0,s0=run(p,d,False);score1,s1=run(p,d,True)
            assert score0==score1
            assert s0.lmr_researches==0

def test_lmr_check_evasion_moves_are_not_reduced():
    p=Position([list(x) for x in ('k....','..r..','..K..','.....','.....','....R')],1)
    assert p.in_check()
    _,s=run(p,4,True)
    # Root has fewer than four legal evasions; no root move can be reduced.
    assert s.lmr_reductions==0

def test_lmr_full_depth_research_is_triggered_both_colors():
    cases=[
      (Position([list(x) for x in ('k....','....p','.....','..K..','.....','.....')],1),1,(3,3),'c3d3'),
      (Position([list(x) for x in ('.....','.....','..k..','.....','....P','....K')],2),2,(2,3),'c4d4'),
    ]
    for p,side,target,wanted in cases:
        def ordering(pos,moves,ply,ttmove,pv,killers,history):
            return [m for m in moves if m!=wanted]+([wanted] if wanted in moves else [])
        class ControlledLeafSearcher(Searcher):
            def negamax(self,pos,depth,alpha,beta,ply=0,pv=True):
                if ply==1:
                    # Deterministic child score: the target quiet move improves
                    # root alpha by ten points and forces the real LMR re-search.
                    return -10 if pos.king_square(side)==target else 0
                return super().negamax(pos,depth,alpha,beta,ply,pv)
        results=[]
        for enabled in (False,True):
            before=p.copy()
            s=ControlledLeafSearcher(time.monotonic()+10,lambda pos:0,ordering,TranspositionTable(),use_lmr=enabled)
            score=s.negamax(p,4,-100000,100000)
            entry=s.tt.get(s.tt.key(p),p)
            assert p==before
            results.append((score,entry.move,s))
        assert results[0][0:2]==results[1][0:2]
        assert results[1][2].lmr_reductions>0
        assert results[1][2].lmr_researches>0
        assert results[0][1]==wanted
