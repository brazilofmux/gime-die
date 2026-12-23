# go87.py dir col:row:S ... : follow a net through rows that carry on across cells, printing cell names at every end
import sys,heapq
A=sys.argv; S=A[1]; sys.argv=['x',S]; exec(open('tools/names87.py').read().split("if __name__")[0])
other={}
for e in E:
    for g in E:
        if g[0]==e[0] and g[2]!=e[2] and abs(g[1]-e[1])<8: other.setdefault(e[4],[]).append((g[4],e,g))
for a in A[2:]:
    c,y,s=a.split(':'); Q=[(0,e[4],'') for e in E if e[0]==int(c) and abs(e[1]-int(y))<9 and e[2]==s]; seen=set(); print('##',a)
    while Q:
        d,n,p=heapq.heappop(Q)
        if n in seen: continue
        seen.add(n)
        print('  %d n%d%s: %s'%(d,n,p,'; '.join('%d:%d%s %s'%(f[0],f[1],f[2],nm(f[0],f[1])) for f in sorted(by.get(n,[]))[:26])))
        if d<4:
            for m,e,g in other.get(n,[]):
                if m not in seen: heapq.heappush(Q,(d+1,m,' over %d:%d'%(e[0],e[1])))
