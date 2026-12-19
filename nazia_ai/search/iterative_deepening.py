from .pruning import Searcher
from .transposition_table import TranspositionTable
from .search_stats import SearchStats
from ..integration.evaluator_adapter import evaluate
from ..integration.ordering_adapter import order_moves
from .time_manager import TimeManager

def iterative_search(position,fallback,budget_ms,max_depth=7,use_aspiration=True,use_lmr=False):
    manager=TimeManager(budget_ms);deadline=manager.deadline
    tt=TranspositionTable();s=Searcher(deadline,evaluate,order_moves,tt,use_lmr=use_lmr);stats=SearchStats().start()
    best=fallback;score=0;done=0;attempt=0;pv=[];best_pv=[fallback];asp_fail=0
    for d in range(1,max_depth+1):
        attempt=d
        try:
            window=50 if use_aspiration and d>1 else 1000000
            a,b=(score-window,score+window) if d>1 else (-1000000,1000000)
            while True:
                rootmoves=order_moves(position,position.legal_moves(),0,None,pv[0] if pv else None,s.killers,s.history)
                localbest=best;localscore=-1000000
                for i,m in enumerate(rootmoves):
                    s.check_time();u=position.make_move(m)
                    try:
                        value=-s.negamax(position,d-1,-b,-a,1)
                        line=[m]+s.pv.get(1,[])
                    finally: position.unmake_move(m,u)
                    if value>localscore:localscore=value;localbest=m;localpv=line
                    if value>a:a=value
                if use_aspiration and localscore<=score-window and d>1:asp_fail+=1;window*=2;a=score-window;b=score+window;continue
                if use_aspiration and localscore>=score+window and d>1:asp_fail+=1;window*=2;a=score-window;b=score+window;continue
                # Keep only a legal prefix. TT hits can provide a valid score
                # without a complete continuation, and stale child PVs must
                # never leak into the returned line.
                pv=[];probe=position.copy()
                for candidate in localpv:
                    if candidate not in probe.legal_moves():break
                    pv.append(candidate);probe.make_move(candidate)
                best,score=localbest,localscore
                if not pv or pv[0]!=best:pv=[best]
                best_pv=pv[:];break
            done=d
        except TimeoutError:break
    stats.finish();stats.completed_depth=done;stats.selective_depth=s.seldepth;stats.attempted_depth=attempt;stats.nodes=s.nodes;stats.qnodes=s.qnodes;stats.score=score;stats.tt_probes=tt.probes;stats.tt_hits=tt.hits;stats.beta_cutoffs=s.cutoffs;stats.pvs_researches=s.pvs_researches;stats.aspiration_failures=asp_fail;stats.lmr_reductions=s.lmr_reductions;stats.lmr_researches=s.lmr_researches;stats.timed_out=done<attempt;stats.best_move=best
    result=stats.to_dict();result['principal_variation']=best_pv
    return best,result
