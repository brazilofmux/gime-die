# Follow a wire over cells: from column:row:side, print the net, its ends, and for each end the wire on the other side of the cell (if the row is taken as passing over).
# ? marks a loose joint: a wire whose end lies within 30 px of a dead end.  usage: walk87.py dir [-dN] c:y:S [c:y:S ...]
import sys
S=sys.argv[1]; A=sys.argv[2:]; D=3
if A[0].startswith('-d'): D=int(A[0][2:]); A=A[1:]
src=open(__file__.replace('walk87','at87')).read(); exec(src[:src.index("a=sys.argv[2:]")])
segs={}
for i in range(len(seg)): segs.setdefault(int(root[i]),[]).append([int(v) for v in seg[i][:6]])
def loose(n):
    o=set()
    for l,p,q,c0,c1,cm in segs[n]:
        for along,cross in ((p,c0),(q,c1)):
            x,y=(along,cross) if l==1 else (cross,along)
            if any(s[0]!=l and abs(s[5]-(x if l else y))<26 and s[1]-20<(y if l else x)<s[2]+20 for s in segs[n]): continue
            for m,(l2,p2,q2,d0,d1,dm) in enumerate(seg[:,:6]):
                if root[m]==n: continue
                for al2,cr2 in ((p2,d0),(q2,d1)):
                    x2,y2=(al2,cr2) if l2==1 else (cr2,al2)
                    if l2!=l and abs(x-x2)<30 and abs(y-y2)<30: o.add(int(root[m]))
    return o
def show(n,frm,d,seen,mark=''):
    if n in seen: print('  '*(D-d)+mark+'net',n,'(seen)'); return
    seen.add(n); v=['%s%d:%d-%d'%('VH'[s[0]],s[5],s[1],s[2]) for s in segs[n]]
    print('  '*(D-d)+mark+'net',n,' '.join(v)[:150])
    for f in sorted(by.get(n,[])):
        if frm and f[0]==frm[0] and abs(f[1]-frm[1])<8 and f[2]==frm[2]: continue
        o=[g for g in E if g[0]==f[0] and abs(g[1]-f[1])<8 and g[2]!=f[2]]
        print('  '*(D-d)+' end c%d:%d%s %s'%(f[0],f[1],f[2],cell(f[0],f[1])),'| other side:' if o else '| stops here')
        if d>0:
            for g in o: show(g[4],g,d-1,seen,'  over: ')
    if d>0:
        for m in sorted(loose(n)): show(m,None,d-1,seen,'  ?loose: ')
for a in A:
    c,y,s=a.split(':'); c,y=int(c),int(y); print('=====',a)
    for e in [e for e in E if e[0]==c and abs(e[1]-y)<8 and e[2]==s]: show(e[4],e,D,set())
