"""Evaluation bridge. Internal contract: scores are side-to-move centipawns."""
_external = None

def register_evaluator(function, perspective="white"):
    global _external
    if perspective not in ("white", "side_to_move"):
        raise ValueError("perspective must be white or side_to_move")
    _external=(function,perspective)

def evaluate(position):
    if _external:
        fn,perspective=_external
        try:
            value=fn(position)
            return int(value if perspective=="side_to_move" or position.side_to_move==1 else -value)
        except Exception:
            pass
    # Development-only material fallback; not Anita's evaluator.
    values={'P':100,'N':320,'B':330,'R':500,'Q':900,'K':0}
    white=sum(values[p.upper()]*(1 if p.isupper() else -1) for row in position.board for p in row if p!='.')
    return white if position.side_to_move==1 else -white
