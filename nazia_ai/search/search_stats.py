"""Search counters and report serialization."""
from dataclasses import dataclass, asdict
from time import monotonic

@dataclass
class SearchStats:
    completed_depth:int=0
    selective_depth:int=0
    attempted_depth:int=0
    nodes:int=0
    qnodes:int=0
    score:int=0
    elapsed_ms:float=0.0
    tt_probes:int=0
    tt_hits:int=0
    beta_cutoffs:int=0
    pvs_researches:int=0
    aspiration_failures:int=0
    lmr_reductions:int=0
    lmr_researches:int=0
    timed_out:bool=False
    best_move:str|None=None
    _started:float|None=None

    def start(self): self._started=monotonic();return self
    def finish(self):
        if self._started is not None:self.elapsed_ms=(monotonic()-self._started)*1000
        return self
    @property
    def nps(self):return int(self.nodes*1000/self.elapsed_ms) if self.elapsed_ms>0 else 0
    @property
    def tt_hit_rate(self):return self.tt_hits/self.tt_probes if self.tt_probes else 0.0
    def to_dict(self):
        d=asdict(self);d.pop('_started',None);d['nps']=self.nps;d['tt_hit_rate']=self.tt_hit_rate
        return d
