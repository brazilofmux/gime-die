# Label register latches with the CPU data bit on their D pin.
# Seeds: points on each bit's wire, checked by eye (NOTES.md "CPU data bus found"). A latch gets a bit when its D net holds a seed's net.
import sys,json,collections; sys.argv=['x']; sys.path.insert(0,'tools'); from cellnets86 import *
SEED={0:[(18631,8800,'V'),(17880,9866,'H'),(16278,11000,'V'),(13722,14500,'V'),(11616,8000,'V'),(9620,5904,'H'),(7831,6400,'V'),(6086,7900,'V'),(5556,8000,'V'),(4000,4916,'H'),(3979,6174,'H')],
1:[(18256,9200,'V'),(16460,12000,'V'),(14254,15000,'V'),(14258,13500,'V'),(13822,15000,'V'),(12332,9000,'V'),(7535,7800,'V'),(4700,8000,'V')],
4:[(18311,9200,'V'),(18297,15000,'V'),(17900,12068,'H'),(11400,6988,'H'),(11600,16802,'H')],
3:[(18561,9200,'V'),(17701,11000,'V'),(17850,9031,'H'),(15100,17577,'H'),(14377,17650,'V'),(13800,17749,'H'),(13587,15000,'V'),(13592,13600,'V'),(12705,14500,'V'),(9582,9000,'V'),(7586,12700,'V'),(6436,9000,'V'),(20300,9553,'H'),(7585,13100,'V')],
2:[(18528,9200,'V'),(17729,11000,'V'),(16606,16000,'V'),(13851,15000,'V'),(12733,16000,'V'),(10716,9000,'V'),(8922,9000,'V'),(7231,13750,'V'),(5286,9000,'V'),(4191,4700,'V'),(19474,15000,'V'),(19477,10500,'V')],
5:[(18717,10000,'V'),(18708,13300,'V'),(18000,13574,'H'),(15177,17294,'H'),(14500,17294,'H'),(13700,17504,'H'),(12500,18654,'H'),(11300,14532,'H'),(11700,14532,'H'),(9300,9186,'H')],
6:[(15598,15000,'V')],7:[(15692,15000,'V'),(13317,16000,'V'),(13311,13850,'V'),(13900,9297,'H'),(8200,11524,'H'),(9000,8032,'H')]}
# Latch 71: the tracer joins its D bar (x 12780 on, fed from D3's vertical at 13587) to a D4 wire that ends at a via at x 12755. The gap is clear in the photo.
FIX={71:3}
# RAM data side. First stage: three 8-latch registers sharing one wire per bit (RAMD routes in NOTES.md); R5, and latch 31 on R0, by elimination.
# Second stage: fed by one first-stage latch each. 39, 41, 44, 46 (R1, R2, R4, R5 in some order) are not settled.
RAM={0:(3,30,31),1:(20,32,33),2:(19,27,29),3:(2,15,26),4:(4,28,40),5:(12,18,34),6:(11,17,21),7:(10,24,25)}
STAGE2={8:2,9:3,6:4,7:10,16:11,13:12,14:20,5:19,37:26,38:30,43:25,45:21}
RB={i:b for b,g in RAM.items() for i in g}; RB.update({i:RB[j] for i,j in STAGE2.items()})
def hops(q):
    """nets reached from q by a strict column-edge or seam hop"""
    out=set()
    for k,c,a,b in q:
        if k=='H':
            for x,s in ((b,1),(a,-1)):
                if min(abs(x-z) for z in CC)>170: continue   # a gap further out is a capped end beside a via, not a cell crossing (seen at 7231-7247, 5723)
                for g in range(12,81,6):
                    r=go(x+s*g,c)
                    h=[t for t in r if t[0]=='H' and abs(t[1]-c)<=6 and t[2]-8<=x+s*g<=t[3]+8]
                    if h and r!=q:
                        t=h[0]; far=t[2]-x if s>0 else x-t[3]
                        if far<=80: out.add((r,('H',c,x,t[2] if s>0 else t[3])))
                        break
                    if h: break
        elif 13500<c<14400 and (abs(b-13700)<25 or abs(b-14005)<25 or abs(a-13700)<25 or abs(a-14012)<25):
            for y,s in ((b,1),(a,-1)):
                for dx in (0,-8,8,-14,14):
                    r=go(c+dx,y+s*25,'V')
                    if r and r!=q and any(t[0]=='V' and abs(t[1]-c)<=15 for t in r): out.add((r,('V',c,y,dx))); break
    return out
def grow(starts,lim=400):
    seen={q:None for q in starts if q}; todo=list(seen)
    while todo and len(seen)<lim:
        q=todo.pop()
        for r,how in hops(q):
            if r not in seen: seen[r]=(q,how); todo.append(r)
    return seen
def main():
    """bits per latch: 'wire' = the D net itself is a checked bus net; 'crossing' = reached through same-row column crossings (assumed pass-through)"""
    S={b:[go(*p) for p in ps] for b,ps in SEED.items()}
    for b,ps in SEED.items(): [print('no net at seed',b,p) for p,q in zip(ps,S[b]) if not q]
    W={}; G={}
    for b,q in S.items():
        for n in q: [W.setdefault(t,set()).add(b) for t in n]
        for n in grow(q): [G.setdefault(t,set()).add(b) for t in n]
    for nm,M in (('wire',W),('crossing',G)): print('conflicts',nm,[(t,v) for t,v in M.items() if len(v)>1][:8])
    R={}
    for l in L.values():
        y=l['rows']['D']+N.dy(l); net=()
        for n,r in P[l['id']][:1]:
            rt=N.find(N.key(n,r)); mem.clear(); [mem[N.find(N.key(a,c))].append((a,c)) for a,c in N._done]; net=tuple(sorted(tuple(q) for q in merged(rt)))
        if l['id'] in FIX: R[l['id']]=dict(bits=[FIX[l['id']]],how='by eye',net=net,col=l['col'],y=y); continue
        a=set().union(*[W.get(t,set()) for t in net]); c=set().union(*[G.get(t,set()) for t in net])
        if l['id'] in RB and not (a or c): R[l['id']]=dict(bits=[],ram=RB[l['id']],how='ram stage 2' if l['id'] in STAGE2 else 'ram',net=net,col=l['col'],y=y); continue
        R[l['id']]=dict(bits=sorted(a or c),how='wire' if a else 'crossing' if c else '',net=net,col=l['col'],y=y)
    return R
if __name__=='__main__':
    R=main(); json.dump({str(k):v for k,v in R.items()},open('cells86/latchbits.json','w'))
    print(collections.Counter(v['how'] or 'unlabelled' for v in R.values())); un=collections.defaultdict(list)
    [un[v['net']].append(k) for k,v in R.items() if not v['how']]
    print('no wire',[k for k,v in R.items() if not v['net']]); print('unlabelled, grouped by wire',sorted(un.values(),key=lambda g:-len(g)))
