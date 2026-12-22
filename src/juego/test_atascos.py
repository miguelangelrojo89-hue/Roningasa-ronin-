# Uso: python3 test_atascos.py data.h  -> busca posiciones sin salida (contando la llave) en cada nivel
# Replica exacta de player_tick (game.c) sin enemigos; busca estados sin salida
import re,sys
from collections import deque
s=open(sys.argv[1]).read()
m=re.search(r'LEVELS\[19\]\[15\]\[29\]=\{(.*?)\};',s,re.S).group(1)
rows=re.findall(r'"([^"]*)"',m)
W,H=28,15
def run(li):
    g=[list(r) for r in rows[li*15:(li+1)*15]]
    for y in range(H):
        for x in range(W):
            c=g[y][x]
            if c=='P': start=(x,y); g[y][x]=' '
            elif c in 'EF': g[y][x]=' '
            elif c=='D': door=(x,y)
            elif c=='k': key=(x,y)
    def cell(x,y): return '=' if x<0 or x>=W or y<0 or y>=H else g[y][x]
    def solid(x,y): return x<0 or x>=W or y<0 or y>=H or g[y][x] in '#=rx'
    def sup(x,y): c=cell(x,y); return c in 'H-' or solid(x,y+1) or cell(x,y+1)=='H'
    def tick(st,k):
        x,y,air,jl,face=st; l,r,u,d=k
        if air: air-=1
        if not air and not sup(x,y): y+=1
        else:
            if not u: jl=0
            else:
                if not jl and cell(x,y)!='H' and not air and solid(x,y+1):
                    dx=-1 if l else (1 if r else face)
                    if cell(x,y-1)=='-': y-=1
                    elif cell(x+dx,y)=='r' and not solid(x,y-1) and not solid(x+dx,y-1):
                        x+=dx; y-=1; face=dx; air=2; l=r=u=d=0
                    else: air=4
                jl=1
            prone=d and cell(x,y)!='H' and solid(x,y+1) and not air
            if l or r:
                dx=1 if r else -1; face=dx
                if not prone and not solid(x+dx,y): x+=dx
            elif u:
                if cell(x,y)=='H' and cell(x,y-1)=='H': y-=1
            elif d:
                if not solid(x,y+1): y+=1
        if y>=H-1 or cell(x,y)=='^': return 'DEAD'
        return (x,y,air,jl,face)
    keys=[(l,r,u,d) for l in (0,1) for r in (0,1) for u in (0,1) for d in (0,1)]
    s0=(start[0],start[1],0,0,1)
    # fase 0 sin llave, fase 1 con llave; al morir se vuelve al inicio conservando la llave
    def nxt(node):
        st,ph=node; out=[]
        for k in keys:
            n=tick(st,k)
            if n=='DEAD': out.append((s0,ph)); continue
            nph=ph or (n[0],n[1])==key
            if nph and (n[0],n[1])==door: out.append('WIN'); continue
            out.append((n,nph))
        return out
    seen={(s0,0)}; q=deque([(s0,0)]); E={}
    while q:
        a=q.popleft(); E[a]=nxt(a)
        for b in E[a]:
            if b!='WIN' and b not in seen: seen.add(b); q.append(b)
    rev={}
    for a,bs in E.items():
        for b in bs: rev.setdefault(b,set()).add(a)
    good={'WIN'}; q=deque(['WIN'])
    while q:
        c=q.popleft()
        for a in rev.get(c,()):
            if a not in good: good.add(a); q.append(a)
    bad=[a for a in seen if a not in good]
    cells=sorted(set((a[0][0],a[0][1],a[1]) for a in bad))
    print('nivel %2d: estados %5d  sin salida %d %s'%(li+1,len(seen),len(bad),cells[:12]))
    return g,cells
for li in range(19): run(li)
