import time
from .quiescence import quiescence
from .transposition_table import EXACT, LOWER, UPPER
MATE=100000
class Searcher:
    def __init__(self,deadline,evaluator,ordering,tt,use_lmr=False,use_pvs=True):
        self.deadline=deadline;self.evaluator=evaluator;self.ordering=ordering;self.tt=tt;self.use_lmr=use_lmr;self.use_pvs=use_pvs
        self.nodes=self.qnodes=self.seldepth=self.cutoffs=self.pvs_researches=self.lmr_reductions=self.lmr_researches=0
        self.killers={};self.history={};self.pv={}
    def check_time(self):
        if time.monotonic()>=self.deadline: raise TimeoutError
    def negamax(self,p,depth,alpha,beta,ply=0,pv=True):
        self.check_time();self.nodes+=1;self.seldepth=max(self.seldepth,ply)
        if p.is_draw():return 0
        if depth<=0:return quiescence(self,p,alpha,beta,ply)
        alpha0,beta0=alpha,beta;key=self.tt.key(p);self.tt.probes+=1;entry=self.tt.get(key,p);ttmove=None
        if entry:
            ttmove=entry.move
            if entry.depth>=depth:
                score=self.tt.score_from_table(entry.score,ply)
                if entry.flag==EXACT:return score
                if entry.flag==LOWER:alpha=max(alpha,score)
                elif entry.flag==UPPER:beta=min(beta,score)
                if alpha>=beta:return score
        moves=self.ordering(p,p.legal_moves(),ply,ttmove,None,self.killers,self.history)
        if not moves:return -MATE+ply if p.in_check() else 0
        best=-MATE;bestmove=None
        for i,m in enumerate(moves):
            fr,fc=6-int(m[1]),ord(m[0])-97;tr,tc=6-int(m[3]),ord(m[2])-97
            capture=p.board[tr][tc]!='.';promotion=p.board[fr][fc].upper()=='P' and int(m[3]) in (1,6)
            evasion=p.in_check()
            undo=p.make_move(m)
            try:
                reduced=self.use_lmr and depth>=4 and i>=4 and not capture and not promotion and not evasion and not p.in_check()
                if i==0 or not self.use_pvs:score=-self.negamax(p,depth-1,-beta,-alpha,ply+1,pv)
                else:
                    if reduced:self.lmr_reductions+=1
                    score=-self.negamax(p,depth-(2 if reduced else 1),-alpha-1,-alpha,ply+1,False)
                    if score>alpha and (reduced or score<beta):
                        if reduced:self.lmr_researches+=1
                        else:self.pvs_researches+=1
                        score=-self.negamax(p,depth-1,-beta,-alpha,ply+1,pv)
            finally:p.unmake_move(m,undo)
            if score>best:best,bestmove=score,m
            if score>alpha:alpha=score
            if alpha>=beta:
                self.cutoffs+=1
                if not capture:
                    ks=self.killers.setdefault(ply,[]);ks.insert(0,m);del ks[2:]
                    hk=(p.side_to_move,m);self.history[hk]=min(1_000_000,self.history.get(hk,0)+depth*depth)
                break
        flag=UPPER if best<=alpha0 else LOWER if best>=beta0 else EXACT
        self.tt.put(key,depth,self.tt.score_to_table(best,ply),flag,bestmove,p)
        if bestmove is not None:
            self.pv[ply]=[bestmove]+self.pv.get(ply+1,[])
        else:self.pv[ply]=[]
        return best
