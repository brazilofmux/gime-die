# Data pins of all 1987 latches (types 85, 90, 149; pins from latch85.py), wire pieces joined through the cells. usage: bus87.py dir
import csv,numpy as np,collections,sys
S=sys.argv[1]  # working directory with nets87k.npz
z=np.load(S+'/nets87k.npz'); s=z['seg']; r=z['root']
p={}
def f(n):
    p.setdefault(n,n)
    while p[n]!=n: p[n]=p[p[n]]; n=p[n]
    return n
def u(a,b):
    if a is not None and b is not None: p[f(a)]=f(b)
H=np.flatnonzero(s[:,0]==1)
def at(x,y,side):
    b=None
    for j in H[abs(s[H,5]-y)<=7]:
        a0,a1=s[j,1],s[j,2]
        g=(x-150)-a1 if side=='L' else a0-(x+150)
        ok=(a1>x-260 and a0<x-165) if side=='L' else (a0<x+260 and a1>x+165)
        if ok:
            k=(abs(g),abs(s[j,5]-y))
            if b is None or k<b[0]: b=(k,int(r[j]))
    return b[1] if b else None
C=[]
for q in csv.reader(open('maps/cells87.csv')):
    if q[4:5] and q[4] in('85','90','149') and q[0].isdigit():
        c,x,y0,y1=map(int,q[:4]); up='flip' not in q[5]
        if q[4]=='90': g=lambda o,up=up,y0=y0,y1=y1:(y0+298-o if up else y1-298+o)
        else: g=lambda o,up=up,y0=y0,y1=y1:(y0+o if up else y1-o)
        d={}
        for n,o in (('D',14),('p48',48),('p84',84),('CLR',120),('p154',154),('p188',188),('NQa',222),('NQb',292)):
            if q[4]=='149' and o>190: continue
            L,R=at(x,g(o),'L'),at(x,g(o),'R'); d[n]=(L,R)
            if not n.startswith('NQ') : u(L,R)
            else: u(L,R)
        u(d['NQa'][0] or d['NQa'][1],d['NQb'][0] or d['NQb'][1]) if q[4]!='149' else 0
        C.append((c,y0,q[4]+('' if up else 'u'),d,g(14)))
if __name__=='__main__':
    G=collections.defaultdict(list)
    for c,y,t,d,yd in C:
        a=d['D'][0] or d['D'][1]; G[f(a) if a else None].append((c,y,t))
    for n,v in sorted(G.items(),key=lambda t:-len(t[1])): print(n,len(v),' '.join(f'{c}:{y}:{t}' for c,y,t in v))
