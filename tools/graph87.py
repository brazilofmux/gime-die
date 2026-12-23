# wire graph of the 1987 metal, built once with bins by position; edges: cont, via, corner, step, over
import numpy as np,csv,pickle,collections
import sys; S=sys.argv[1]  # working directory (nets87k.npz, avg87.npy)
s=[tuple(int(v) for v in q) for q in np.load(S+'/nets87k.npz')['seg'][:,[0,1,2,5]]]
W=100; bin_=[collections.defaultdict(list),collections.defaultdict(list)]
for i,(t,a,b,p) in enumerate(s): bin_[t][p//W].append(i)
def line(t,p,r):
    for k in range((p-r)//W,(p+r)//W+1):
        for j in bin_[t].get(k,()):
            if abs(s[j][3]-p)<=r: yield j
G=collections.defaultdict(list)
for q in csv.reader(open('maps/vias87.csv')):
    try: x,y,c=map(float,q[:3])
    except ValueError: continue
    if c>=1: G[int(x)//40,int(y)//40].append((x,y))
def via(x,y,r=13): return any(abs(a-x)<r and abs(b-y)<r for i in (-1,0,1) for j in (-1,0,1) for a,b in G.get((x//40+i,y//40+j),()))
C=[[False,False] for _ in s]
for i,(t,a,b,p) in enumerate(s):
    for j in line(t,p,6):
        if j!=i:
            if 0<=a-s[j][2]<34: C[i][0]=True
            if 0<=s[j][1]-b<34: C[i][1]=True
X={}
for q in csv.reader(open('maps/cells87.csv')):
    if q[0].isdigit(): X[int(q[0])]=int(q[1])
XS=[(x,2950 if c<14 else 13150,11800 if c<14 else 21150) for c,x in X.items()]
E=[[] for _ in s]
for i,(t,a,b,p) in enumerate(s):
    for j in line(t,p,47):
        if j==i: continue
        _,aj,bj,pj=s[j]; dp=abs(pj-p)
        if dp<=6 and (0<=aj-b<34 or 0<=a-bj<34): E[i].append((j,'cont',.1))
        elif 18<=dp and ((abs(aj-b)<45 and not C[i][1] and not C[j][0]) or (abs(bj-a)<45 and not C[i][0] and not C[j][1])): E[i].append((j,'step',3))
    if t==1:
        for x,y0,y1 in XS:
            if y0<p<y1:
                for near,side in ((abs(b-x+160)<110,1),(abs(a-x-160)<110,-1)):
                    if near:
                        for j in line(1,p,7):
                            if j!=i and (abs(s[j][1]-x-160)<110 if side==1 else abs(s[j][2]-x+160)<110): E[i].append((j,f'over{x}',6))
        for k in range((a-18)//W,(b+18)//W+1):
            for j in bin_[0].get(k,()):
                _,aj,bj,pj=s[j]
                if a-18<=pj<=b+18 and aj-18<=p<=bj+18:
                    if via(pj,p): kk=('via',.1)
                    else:
                        e1=0 if abs(pj-a)<=abs(pj-b) else 1; e2=0 if abs(p-aj)<=abs(p-bj) else 1
                        if abs(pj-(a,b)[e1])<20 and abs(p-(aj,bj)[e2])<20 and not C[i][e1] and not C[j][e2]: kk=('corner',1)
                        else: continue
                    E[i].append((j,)+kk); E[j].append((i,)+kk)
pickle.dump((s,E,X),open(S+'/graph.pkl','wb')); print(len(s),sum(map(len,E))//2)
