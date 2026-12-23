# Pins of the 1987 cell types by statistics: per row of a type, in how many copies does a wire end on both sides / left only / right only?
# A row that is (almost) never one-sided is not a pin: wires pass over it.  usage: pins87.py dir type [type ...]   (type 700 = the counter flip-flop, F87 below)
import collections,sys
S=sys.argv[1]; T=[int(v) for v in sys.argv[2:]]; src=open(__file__.replace('pins87','at87')).read(); exec(src[:src.index("a=sys.argv[2:]")])
F87=[(29,15172,0),(28,15102,0),(24,18802,0),(24,20199,0),(26,16078,0),(35,15137,0),(15,15973,0),(30,15660,0),(23,18452,0),(25,18941,0),(15,15101,0),(17,14962,0),(23,20164,0),(15,14229,0),(25,20095,0),(31,16358,0),(30,16498,0),(32,15660,0),(35,16009,0),(26,15242,1),(32,14824,1),(23,19291,1),(14,17964,1),(15,13356,1),(15,16847,0),(34,17791,0),(33,17721,0),(14,14159,1),(37,17931,0),(33,18593,0),(14,15276,1),(14,17092,1),(14,16148,1),(35,16883,1),(17,14090,1)]
def copies(t):
    if t==700: return [(c,a,a+795,u) for c,a,u in F87]
    return [(c,int(p[0]),int(p[1]),int(p[4])) for c in cells for p in cells[c]['cells'] if int(p[3])==t and p[2]>.55]
def rows(t):
    Q=collections.defaultdict(lambda:[0,0,0]); C=copies(t)
    for c,a,b,u in C:
        got={}
        for e in E:
            if e[0]==c and a-8<=e[1]<=b+8: got.setdefault(round(((b-e[1]) if u else (e[1]-a))/34.9-(.0),0),set()).add(e[2])
        for k,v in got.items(): Q[k][0 if len(v)==2 else 1 if 'L' in v else 2]+=1
    return len(C),Q
if __name__=='__main__':
    for t in T:
        n,Q=rows(t); print('type',t,'copies',n)
        for k in sorted(Q): b,l,r=Q[k]; print('   +%d'%round(k*34.9),'both',b,'left only',l,'right only',r,'' if l+r>=max(3,.12*n) else '   <- passes over' if b>=3 else '')
