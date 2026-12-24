# rows of one CPU data wire that touch a cell column and are not a known latch. usage: busload86.py bit
import re
src=open('tools/busbits86.py').read().split("if __name__=='__main__':")[0]
import sys; b=int(sys.argv[1]); exec(src)
import json
J=json.load(open('cells86/latchbits.json'))
D=[(v['col'],v['y'],k) for k,v in J.items() if b in v['bits']]
nets=set()
for p in SEED[b]:
    q=go(*p)
    if q: nets.add(q)
G={}
for q in nets: G.update(grow([q],60))
hs=set()
for q in G:
    for t in q:
        if t[0]=='H': hs.add(t)
out=[]
for c,x in enumerate(CC):
    for t in hs:
        lo,hi=t[2],t[3]
        if hi<x-215 or lo>x+215: continue
        side='pass' if lo<x-150 and hi>x+150 else 'end'
        near=[k for (cc,y,k) in D if cc==c and abs(y-t[1])<14]
        out.append((c,t[1],side,'latch '+near[0] if near else ''))
seen=set()
print('== D%d'%b,'latches',sorted((c,y,k) for c,y,k in D))
for o in sorted(out):
    k=(o[0],round(o[1]/12))
    if k in seen: continue
    seen.add(k); 
    if not o[3]: print(o[:3],end=' ')
print()
