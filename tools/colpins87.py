# colpins87.py col y0 y1 : every row touching the column, each side, with direct wires. Needs scratch/w87/graph.pkl (graph87.py). Usage
import sys,os,pickle; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..')
g=pickle.load(open('scratch/w87/graph.pkl','rb')); s,E=(g['s'],g['E']) if isinstance(g,dict) else g[:2]
import csv
c,y0,y1=map(int,sys.argv[1:4]); X=None; C=[]
for q in csv.reader(open('maps/cells87.csv')):
    if q[0]==str(c): X=int(q[1]); C.append((int(q[2]),int(q[3]),q[4]+('u' if q[5] else '')))
def nb(i,skip,d):
    o=[]
    for e in E[i]:
        j=e[0] if isinstance(e,(tuple,list)) else e
        h=e[1] if isinstance(e,(tuple,list)) and len(e)>1 else ''
        if j==skip or h=='over': continue
        t,a,b,p=s[j][:4]; o.append(f"{h}{'H' if t==1 else 'V'}{p}({a}-{b})"+('{'+' '.join(nb(j,i,d-1))+'}' if d>1 else ''))
    return o
R={}
for i,q in enumerate(s):
    if q[0]!=1 or not y0<=q[3]<=y1: continue
    for e,sd in ((q[2],'L'),(q[1],'R')):
        if abs(e-X)<200 and (sd=='L')==(e<X): R.setdefault(round(q[3]),[]).append((sd,i))
for y in sorted(R):
    k=[f"{q[0]} t{q[2]} +{y-q[0]}" for q in C if q[0]-3<=y<=q[1]+3]
    print(y,'|'.join(k),*[f"\n     {sd} {s[i][1]}-{s[i][2]} "+'; '.join(nb(i,None,1)) for sd,i in R[y]])
