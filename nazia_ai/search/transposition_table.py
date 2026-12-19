EXACT, LOWER, UPPER = 0, 1, 2
class Entry:
    __slots__=('key','depth','score','flag','move','signature')
    def __init__(self,key,depth,score,flag,move,signature=None): self.key=key;self.depth=depth;self.score=score;self.flag=flag;self.move=move;self.signature=signature
class TranspositionTable:
    def __init__(self): self.entries={};self.hits=0;self.probes=0
    def key(self,p):
        from .zobrist_hash import zobrist_hash
        return zobrist_hash(p)
    def get(self,key,position=None):
        e=self.entries.get(key)
        if e and position is not None and e.signature != self.signature(position):
            return None
        if e:self.hits+=1
        return e
    @staticmethod
    def signature(p): return (tuple(''.join(r) for r in p.board),p.side_to_move,p.halfmove_clock)
    def put(self,key,depth,score,flag,move,position=None):
        if position is None: raise ValueError('position identity is required for collision-safe TT storage')
        old=self.entries.get(key)
        if old is None or depth>=old.depth:self.entries[key]=Entry(key,depth,score,flag,move,self.signature(position) if position is not None else None)
    @staticmethod
    def score_to_table(score,ply): return score+ply if score>90000 else score-ply if score< -90000 else score
    @staticmethod
    def score_from_table(score,ply): return score-ply if score>90000 else score+ply if score< -90000 else score
