# Group the latches by shared clock (C or CB) and list the CPU data bit of each. Run after latchnets86.py and busbits86.py.
import json,collections
import sys; sys.path.insert(0,'tools'); import latchnets86 as N
R={int(k):v for k,v in json.load(open('cells86/latchbits.json')).items()}; L={o['id']:o for o in N.L}; pin={}
for o in N.L:
    for p in ('C','CB','CLR'):
        q=N.rownets(o['cx'],o['rows'][p]+N.dy(o)); [N.close(*k) for k in q]; [N.join(N.key(*q[0]),N.key(*k)) for k in q[1:]]; pin[o['id'],p]=q
f=lambda i,p: N.find(N.key(*pin[i,p][0])) if pin[i,p] else None
par={i:i for i in L}
def fd(a):
    while par[a]!=a: a=par[a]
    return a
for p in ('C','CB'):
    g=collections.defaultdict(list); [g[f(i,p)].append(i) for i in L if f(i,p)]
    for m in g.values(): [par.__setitem__(fd(m[0]),fd(k)) for k in m[1:] if fd(m[0])!=fd(k)]
G=collections.defaultdict(list); [G[fd(i)].append(i) for i in L]
for m in sorted(G.values(),key=lambda m:-len(m)):
    b=lambda i: ('D'+'/'.join(map(str,R[i]['bits']))) if R[i]['bits'] else 'R%d'%R[i]['ram'] if 'ram' in R[i] else '?'
    c=collections.Counter(b(i) for i in m if b(i)!='?'); cl=len({f(i,'C') for i in m}),len({f(i,'CB') for i in m})
    print(len(m),'clock nets C/CB',cl,'reset nets',len({f(i,'CLR') for i in m}),'REPEATED '+str([k for k,v in c.items() if v>1]) if max(c.values(),default=0)>1 else '', ' '.join(f'{i}:{b(i)}' for i in sorted(m,key=b)))
