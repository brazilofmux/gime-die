# nets on the metal-2 rows of a cell: column:y0:y1 ...
import sys,json,collections; sys.path.insert(0,'tools'); import latchnets86 as N, followx86 as F
# caution: a net can still merge two wires that share one vertical track; check the breaks by eye
L={o['id']:o for o in N.L}; P={}
for o in N.L:
    q=N.rownets(o['cx'],o['rows']['D']+N.dy(o)); [N.close(*k) for k in q]; [N.join(N.key(*q[0]),N.key(*k)) for k in q[1:]]; P[o['id']]=q
mem=collections.defaultdict(list)
for n,r in N._done: mem[N.find(N.key(n,r))].append((n,r))
def merged(root):
    m=[]
    for k,c,a,b in sorted({s for n,r in mem[root] for s in F.segs(n,r)}):
        for q in m:
            if q[0]==k and abs(q[1]-c)<=7 and a<=q[3]+60 and b>=q[2]-60: q[2]=min(a,q[2]);q[3]=max(b,q[3]);break
        else: m.append([k,c,a,b])
    return [q for q in m if q[3]-q[2]>30]
CC=[24802,23907,23013,22081,21099,20062,19050,17907,16784,15193,14031,12943,11813,10478,9368,8145,7044,5897,4972,3979]
def go(x,y,l='H'):
    s=set()
    for n in F.S:
        r=F.at(n,float(x),float(y),layer=l)
        if r is not None: s.add((n,r)); N.close(n,r)
    rr={N.find(N.key(*k)) for k in s}; mem.clear(); [mem[N.find(N.key(n,r))].append((n,r)) for n,r in N._done]
    return tuple(sorted({tuple(q) for r in rr for q in merged(r)}))
for a in sys.argv[1:]:
    c,y0,y1=map(int,a.split(':')); print('## column',c,y0,y1); seen={}
    for y in range(y0,y1+1,5):
        for dx in (-185,-150,-60,60,150,185):
            q=go(CC[c]+dx,y)
            h=[t for t in q if t[0]=='H' and abs(t[1]-y)<9]
            if h: seen.setdefault(q,set()).add(h[0][1])
    for q,ys in sorted(seen.items(),key=lambda t:min(t[1])): print('  row',sorted(ys),'net',[t for t in q][:16],'...' if len(q)>16 else '')
