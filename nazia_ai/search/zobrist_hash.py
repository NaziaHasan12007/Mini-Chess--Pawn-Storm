"""Deterministic 64-bit Zobrist hashing for referee MiniChess positions.

Includes pieces, side to move, and halfmove clock. Hashing is recomputed from
position for safety; the small 30-square board makes this inexpensive.
"""
import random

_MASK=(1<<64)-1
_rng=random.Random(0xC3117A1)
_PIECES="KQRBNPkqrbnp"
_PIECE_KEYS={(piece,sq):_rng.getrandbits(64) for piece in _PIECES for sq in range(30)}
_SIDE_KEY=_rng.getrandbits(64)
_CLOCK_KEYS=tuple(_rng.getrandbits(64) for _ in range(81))

def zobrist_hash(position):
    value=0
    for row in range(6):
        for col in range(5):
            piece=position.board[row][col]
            if piece!='.': value^=_PIECE_KEYS[(piece,row*5+col)]
    if position.side_to_move==2:value^=_SIDE_KEY
    # Clock is capped since any value >=80 is already terminal by the referee.
    value^=_CLOCK_KEYS[min(80,max(0,int(position.halfmove_clock)))]
    return value&_MASK

hash_position=zobrist_hash
