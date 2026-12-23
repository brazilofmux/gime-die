# Join 1987 wires across cells: two ends on the same row of one gate, one from each side, are one wire (a row holds at most one pin).
# usage: cross87.py dir -> dir/nets87x.npz, and a check: nets that then hold two gate outputs
import sys,csv,collections
S=sys.argv[1]; src=open('tools/at87.py').read(); sys.argv=['x',S]; exec(src[:src.index("a=sys.argv[2:]")])
C=[(int(r[0]),int(r[2]),int(r[3]),int(r[4]),bool(r[5]),float(r[6])) for r in list(csv.reader(open('maps/cells87.csv')))[1:]]
SINGLE={204,205,133,207,161,157,151,156,88,75,110,251,212,217,253,40,19,26,149,206,265,303,307,317,279,267,309,318,311,319,306,257,258,259,434,150,162,126}
OUT={88:17,207:155,204:155,217:155,161:155,157:190,253:17}      # output row from the cell's start when not flipped: the row whose nets never clash (1987, 435 joins)
par={}
def f(a):
    while par.get(a,a)!=a: a=par[a]
    return a
def at(c,y): return next((k for k in C if k[0]==c and k[1]-3<=y<=k[2]+3 and k[5]>=.5),None)
J=[]
bycol=collections.defaultdict(list)
for e in set(E): bycol[e[0]].append(e)
for c,L in bycol.items():
    R=[e for e in L if e[2]=='R']
    for a in (e for e in L if e[2]=='L'):
        m=[b for b in R if abs(b[1]-a[1])<=7]
        if not m: continue
        b=min(m,key=lambda b:abs(b[1]-a[1])); k=at(c,(a[1]+b[1])//2)
        if k and k[3] in SINGLE and len(by[a[4]])>1 and len(by[b[4]])>1:
            x,y=f(a[4]),f(b[4])
            if x!=y: par[max(x,y)]=min(x,y); J.append((c,a[1],b[1],k[3]))
if __name__=='__main__':
    print(len(J),'joins across cells')
    o=collections.defaultdict(set)
    for k in C:
        if k[3] in OUT and k[5]>=.6:
            y=(k[2]-OUT[k[3]]) if k[4] else k[1]+OUT[k[3]]
            for e in bycol[k[0]]:
                if abs(e[1]-y)<=8 and len(by[e[4]])>1: o[f(e[4])].add((k[0],k[1],k[3]))
    print(sum(len(v)==1 for v in o.values()),'nets with one gate output,',sum(len(v)>1 for v in o.values()),'with more:')
    for n,v in o.items():
        if len(v)>1: print('  ',sorted(v)[:8])
    z=dict(np.load(S+'/nets87k.npz')); z['root']=np.array([f(int(v)) for v in z['root']]); np.savez(S+'/nets87x.npz',**z)
