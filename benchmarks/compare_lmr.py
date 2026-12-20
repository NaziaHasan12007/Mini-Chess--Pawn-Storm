"""A/B LMR benchmark using identical deterministic boards and search budgets."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nazia_ai.position import Position
from nazia_ai.search.iterative_deepening import iterative_search

def pos(rows,stm):return Position([list(r) for r in rows],stm)
fixtures=[
 ('opening-w',Position.initial()),
 ('opening-b',Position([list(r) for r in Position.initial().board],2)),
 ('middle-w',pos(('kq..r','p..pp','..b..','..N..','PP..P','R.BQK'),1)),
 ('tactical-b',pos(('k...r','p....','..q..','..R..','....P','...QK'),2)),
 ('check-evasion-w',pos(('k....','..r..','..K..','.....','.....','....R'),1)),
 ('endgame-b',pos(('k....','.....','.....','.....','.....','....K'),2)),
]
for name,p in fixtures:
 for enabled in (False,True):
  m,stats=iterative_search(p.copy(),p.legal_moves()[0] if p.legal_moves() else None,1500,5,use_lmr=enabled)
  print(json.dumps({'position':name,'lmr':enabled,'move':m,**stats},sort_keys=True))
