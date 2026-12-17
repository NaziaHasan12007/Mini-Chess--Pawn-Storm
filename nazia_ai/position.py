"""CSE 3117 referee Minichess position and legal move generator.

Rows are stored in referee order: row 0 is rank 6, row 5 is rank 1;
columns 0..4 are files a..e. Moves are four-character UCI-like strings.
"""
from dataclasses import dataclass
from typing import Iterable

START_BOARD = ("kqbnr", "ppppp", ".....", ".....", "PPPPP", "RNBQK")
WHITE, BLACK = 1, 2

def side_of(piece: str) -> int:
    return WHITE if piece.isupper() else BLACK

def square_name(row: int, col: int) -> str:
    return chr(97 + col) + str(6 - row)

def parse_square(s: str) -> tuple[int, int]:
    if len(s) != 2 or s[0] not in "abcde" or s[1] not in "123456":
        raise ValueError(f"invalid square: {s!r}")
    return 6 - int(s[1]), ord(s[0]) - 97

@dataclass
class Position:
    board: list[list[str]]
    side_to_move: int = WHITE
    halfmove_clock: int = 0

    @classmethod
    def initial(cls):
        return cls([list(r) for r in START_BOARD], WHITE, 0)

    @classmethod
    def from_turn(cls, turn):
        board = turn["board"]
        if len(board) != 6 or any(len(row) != 5 for row in board):
            raise ValueError("referee Minichess board must be 6 rows by 5 columns")
        # `you` is client identity; board/ply determines actual side to move.
        ply = int(turn.get("ply", len(turn.get("history", []))))
        stm = WHITE if ply % 2 == 0 else BLACK
        # Referee history lets us recover the no-progress clock without relying
        # on persistent client state. A pawn move or capture resets it.
        clock=0
        replay=cls.initial()
        for move in turn.get("history", []):
            if not isinstance(move,str) or len(move)!=4: continue
            try:
                fr,fc=parse_square(move[:2]);tr,tc=parse_square(move[2:])
                piece=replay.board[fr][fc];capture=replay.board[tr][tc]!='.'
                replay.make_move(move)
                clock=0 if piece.upper()=='P' or capture else clock+1
            except (ValueError,IndexError):
                clock=0
        return cls([list(r) for r in board], stm, clock)

    def copy(self):
        return Position([r[:] for r in self.board], self.side_to_move, self.halfmove_clock)

    def king_square(self, side=None):
        side = self.side_to_move if side is None else side
        k = "K" if side == WHITE else "k"
        for r in range(6):
            for c in range(5):
                if self.board[r][c] == k: return r, c
        return None

    def attacked(self, row, col, by_side):
        b = self.board
        # Pawn attacks toward decreasing rows for White, increasing for Black.
        pawn = "P" if by_side == WHITE else "p"
        source_row = row + (1 if by_side == WHITE else -1)
        for dc in (-1, 1):
            c = col + dc
            if 0 <= source_row < 6 and 0 <= c < 5 and b[source_row][c] == pawn: return True
        knight = "N" if by_side == WHITE else "n"
        for dr, dc in ((-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)):
            r,c=row+dr,col+dc
            if 0<=r<6 and 0<=c<5 and b[r][c]==knight: return True
        king = "K" if by_side == WHITE else "k"
        for dr in (-1,0,1):
            for dc in (-1,0,1):
                r,c=row+dr,col+dc
                if (dr or dc) and 0<=r<6 and 0<=c<5 and b[r][c]==king: return True
        for dr,dc,pieces in ((0,1,"RQ"),(0,-1,"RQ"),(1,0,"RQ"),(-1,0,"RQ"),(1,1,"BQ"),(1,-1,"BQ"),(-1,1,"BQ"),(-1,-1,"BQ")):
            r,c=row+dr,col+dc
            while 0<=r<6 and 0<=c<5:
                p=b[r][c]
                if p != ".":
                    if side_of(p)==by_side and p.upper() in pieces: return True
                    break
                r+=dr;c+=dc
        return False

    def in_check(self, side=None):
        side = self.side_to_move if side is None else side
        k=self.king_square(side)
        return False if k is None else self.attacked(*k, 3-side)

    def pseudo_moves(self):
        side=self.side_to_move; b=self.board
        for r in range(6):
            for c in range(5):
                p=b[r][c]
                if p=="." or side_of(p)!=side: continue
                kind=p.upper()
                if kind=="P":
                    dr=-1 if side==WHITE else 1; nr=r+dr
                    if 0<=nr<6 and b[nr][c]==".": yield square_name(r,c)+square_name(nr,c)
                    for dc in (-1,1):
                        nc=c+dc
                        if 0<=nr<6 and 0<=nc<5 and b[nr][nc]!="." and side_of(b[nr][nc])!=side:
                            yield square_name(r,c)+square_name(nr,nc)
                else:
                    dirs=[]
                    if kind in "RQ": dirs += [(0,1),(0,-1),(1,0),(-1,0)]
                    if kind in "BQ": dirs += [(1,1),(1,-1),(-1,1),(-1,-1)]
                    if kind=="N": dirs=[(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)]
                    if kind=="K": dirs=[(dr,dc) for dr in (-1,0,1) for dc in (-1,0,1) if dr or dc]
                    for dr,dc in dirs:
                        nr,nc=r+dr,c+dc
                        while 0<=nr<6 and 0<=nc<5:
                            target=b[nr][nc]
                            if target==".": yield square_name(r,c)+square_name(nr,nc)
                            else:
                                if side_of(target)!=side: yield square_name(r,c)+square_name(nr,nc)
                                break
                            if kind in "NK": break
                            nr+=dr;nc+=dc

    def make_move(self, move):
        fr,fc=parse_square(move[:2]); tr,tc=parse_square(move[2:])
        p=self.board[fr][fc]; captured=self.board[tr][tc]
        self.board[fr][fc]="."; self.board[tr][tc]=p
        if p.upper()=="P" and tr in (0,5): self.board[tr][tc]="Q" if p.isupper() else "q"
        old=(p,captured,self.side_to_move,self.halfmove_clock)
        self.side_to_move=3-self.side_to_move
        self.halfmove_clock=0 if p.upper()=="P" or captured!="." else self.halfmove_clock+1
        return old

    def unmake_move(self, move, old):
        fr,fc=parse_square(move[:2]);tr,tc=parse_square(move[2:])
        p,captured,side,clock=old
        self.board[fr][fc]=p;self.board[tr][tc]=captured
        self.side_to_move=side;self.halfmove_clock=clock

    def legal_moves(self):
        legal=[]
        for move in self.pseudo_moves():
            undo=self.make_move(move)
            safe=not self.in_check(undo[2])
            self.unmake_move(move,undo)
            if safe: legal.append(move)
        return legal

    def is_draw(self):
        pieces=[p for row in self.board for p in row if p!="."]
        return (len(pieces)==2 and all(p.upper()=="K" for p in pieces)) or self.halfmove_clock>=80

def perft(position: Position, depth: int) -> int:
    if depth==0: return 1
    total=0
    for move in position.legal_moves():
        undo=position.make_move(move);total+=perft(position,depth-1);position.unmake_move(move,undo)
    return total
