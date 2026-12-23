# The loose tips of a 1987 net: segment ends with no contact, no cell and no crossing partner near them, i.e. where the tracer gave up. usage: tips87.py dir col:row:side ...
import sys
S=sys.argv[1]; A=sys.argv[2:]; src=open('tools/at87.py').read(); sys.argv=['x',S]; exec(src[:src.index("a=sys.argv[2:]")])
from scipy.spatial import cKDTree
via=np.loadtxt('maps/vias87.csv',delimiter=',',skiprows=1); T=cKDTree(via[via[:,2]>=1.02][:,:2])
for a in A:
    c,y,s=a.split(':'); m=[e for e in E if e[0]==int(c) and e[2]==s and abs(e[1]-int(y))<=8]
    for n in sorted({e[4] for e in m}):
        I=np.flatnonzero(root==n); print('##',a,'n%d'%n,' '.join('%d:%d%s'%e[:3] for e in sorted(by[n])))
        for i in I:
            l,p,q,c0,c1,cm=(int(v) for v in seg[i]); 
            if q-p<45: continue
            t=[]
            for u,v in ((p,c0),(q,c1)):
                x,yy=(v,u) if l==0 else (u,v)
                cellend=l==1 and any(abs(x-X[k])<178 and field(k,yy) for k in X)
                t.append('%d%s'%(u,'' if T.query((x,yy))[0]<20 else ' cell' if cellend else ' LOOSE'))
            print('   ','V' if l==0 else 'H',cm,':',' - '.join(t))
