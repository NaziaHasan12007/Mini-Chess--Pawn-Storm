"""Move-ordering bridge; fallback preserves legal generator order."""
from afroza_ai.ordering import order_moves as _afroza_order_moves

_external=_afroza_order_moves

def register_orderer(function):
    global _external;_external=function

def order_moves(position,candidates,ply=0,tt_move=None,pv_move=None,killers=None,history=None):
    original=list(candidates)
    if not _external:return original
    try:
        proposed=list(_external(position,original,position.side_to_move,ply,tt_move,pv_move,
                                [m for m in (killers or {}).get(ply,[])],history or {}))
        if len(proposed)==len(original) and set(proposed)==set(original):return proposed
    except Exception:pass
    return original
