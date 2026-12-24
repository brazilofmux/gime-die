# follow87.py dir [-nN] V:x:y | H:y:x ...  follow a wire outward: seg list with how each was reached, and the cells it touches. "over" = same row on the other side of a column: MAY be another wire.
import sys,os,io,contextlib; W=os.path.abspath(sys.argv[1]); A=sys.argv[2:]; N=24
if A[0].startswith('-n'): N=int(A.pop(0)[2:])
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); src=open('tools/graph87.py').read(); f=W+'/graph.pkl'; import pickle
sys.argv=['x',W]
if not os.path.exists(f):
    with contextlib.redirect_stdout(io.StringIO()): exec(src)
g=pickle.load(open(f,'rb')); s,E=(g['s'],g['E']) if isinstance(g,dict) else g[:2]
import csv,collections
CL=collections.defaultdict(list); X={}
for q in csv.reader(open('maps/cells87.csv')):
    if q[0].isdigit(): X[int(q[0])]=int(q[1]); CL[int(q[0])].append((int(q[2]),int(q[3]),q[4]+('u' if q[5] else ''),float(q[6])))
def pins(i):
    t,a,b,p=s[i][:4]; o=[]
    if t!=1: return ''
    for c,x in X.items():
        if not ((2950<p<11800) if c<14 else (13150<p<21150)): continue
        for e,sd in ((a,'R'),(b,'L')):
            if abs(e-x)<178 and (sd=='R')==(e>x):
                k=[q for q in CL[c] if q[0]-3<=p<=q[1]+3]; o.append(f'{sd}['+(f'{c} {max(k,key=lambda q:q[3])[0]} t{max(k,key=lambda q:q[3])[2]} +{p-max(k,key=lambda q:q[3])[0]}' if k else f'{c} gap')+']')
    return ' '.join(o)
STEP='-s' in A; A=[a for a in A if a!='-s']
def incol(j):
    t,a,b,p=s[j][:4]
    for c,x in X.items():
        y=p if t==1 else (a+b)//2
        if ((2950<y<11800) if c<14 else (13150<y<21150)):
            if (t==1 and a>x-165 and b<x+165) or (t==0 and abs(p-x)<150): return True
    return False
for a in A:
    k,u,v=a.split(':'); u,v=int(u),int(v); t=0 if k=='V' else 1; print('===',a)
    c=[i for i,q in enumerate(s) if q[0]==t and abs(q[3]-u)<=12 and q[1]-8<=v<=q[2]+8]
    if not c: print('  nothing'); continue
    c=min(c,key=lambda i:abs(s[i][3]-u)); Q=[(c,'start',None)]; seen={c}; n=0
    while Q and n<N:
        i,h,fr=Q.pop(0); n+=1; print('  ',h,'HV'[s[i][0]==0],s[i][3],(s[i][1],s[i][2]),pins(i),'<-',s[fr][3] if fr is not None else '')
        for j,w,cost in sorted(E[i],key=lambda e:e[2]):
            if w=='step' and not STEP: continue
            if incol(j): continue
            if j not in seen: seen.add(j); Q.append((j,w,i))
