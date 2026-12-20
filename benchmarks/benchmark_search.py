"""Repeatable MiniChess search benchmarks; run with python benchmarks/benchmark_search.py."""
import json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from nazia_ai.position import Position
from nazia_ai.search.search_engine import choose_move

def fixtures():
    return [
      ('opening-p1',Position.initial()),
      ('middlegame-p1',Position([list(x) for x in ('kq..r','p..pp','..b..','..N..','PP..P','R.BQK')],1)),
      ('tactical-p2',Position([list(x) for x in ('k...r','p....','..q..','..R..','....P','...QK')],2)),
      ('check-evasion-p1',Position([list(x) for x in ('k....','..r..','..K..','.....','.....','....R')],1)),
      ('endgame-p2',Position([list(x) for x in ('k....','.....','.....','.....','.....','....K')],2)),
      ('terminal-mate-p2',Position([list(x) for x in ('kKR..','.....','.....','.....','.....','.....')],2)),
    ]

def main():
  for name,p in fixtures():
    turn={'board':[''.join(r) for r in p.board],'you':p.side_to_move,'ply':0,'history':[]}
    move,info=choose_move(turn,1500,7)
    print(json.dumps({'position':name,'side':p.side_to_move,'move':move,**info},sort_keys=True))
if __name__=='__main__':main()
