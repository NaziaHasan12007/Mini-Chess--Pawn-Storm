MATE=100000

def quiescence(searcher,p,alpha,beta,ply=0,qdepth=0):
    searcher.check_time();searcher.nodes+=1;searcher.qnodes+=1
    checked=p.in_check()
    if checked:
        moves=p.legal_moves()
        if not moves:return -MATE+ply
        for m in moves:
            u=p.make_move(m)
            try: score=-quiescence(searcher,p,-beta,-alpha,ply+1,qdepth+1)
            finally:p.unmake_move(m,u)
            if score>=beta:return beta
            alpha=max(alpha,score)
        return alpha
    stand=searcher.evaluator(p)
    if stand>=beta:return beta
    alpha=max(alpha,stand)
    if qdepth>=12:return alpha
    moves=[]
    for m in p.legal_moves():
        fr,fc=6-int(m[1]),ord(m[0])-97;tr,tc=6-int(m[3]),ord(m[2])-97
        if p.board[tr][tc]!='.' or (p.board[fr][fc].upper()=='P' and int(m[3]) in (1,6)):moves.append(m)
    for m in moves:
        u=p.make_move(m)
        try:score=-quiescence(searcher,p,-beta,-alpha,ply+1,qdepth+1)
        finally:p.unmake_move(m,u)
        if score>=beta:return beta
        alpha=max(alpha,score)
    return alpha
