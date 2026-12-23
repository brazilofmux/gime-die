# Which way up is each 1987 gate? Each copy is matched against one picture of its type, plain and upside down. usage: orient87.py dir -> maps/orient87.csv
import numpy as np,sys,csv,collections; from scipy import ndimage as nd
S=sys.argv[1]; A={n:np.load(f'{S}/{n}.npy',mmap_mode='r') for n in ('a3','a5')}; X=[int(np.load(f'{S}/c87_{c:02d}.npz')['x']) for c in range(38)]
def nz(g): g=g-nd.gaussian_filter(g,10); return g/np.sqrt(nd.gaussian_filter(g*g,20)+6)
C=[(int(r[0]),int(r[2]),int(r[3]),int(r[4]),bool(r[5]),float(r[6])) for r in list(csv.reader(open('maps/cells87.csv')))[1:]]
seed={207:(9,7454),161:None,157:None,88:(9,5846),204:None,205:None,133:None,156:None,75:None,110:None,151:None}
def pic(k,n,m=0): return nz(np.array(A[n][k[1]-m:k[2]+m,X[k[0]]-170-m//2:X[k[0]]+170+m//2],dtype='f4'))
def best(t,g):
    t=t[6:-6,12:-12]; t=t-t.mean(); t/=np.linalg.norm(t); b=-1
    from scipy.signal import fftconvolve
    r=fftconvolve(g,t[::-1,::-1],'valid'); e=np.sqrt(fftconvolve(g*g,np.ones_like(t),'valid')); return float((r/e).max())
out=[]
for t in seed:
    L=[k for k in C if k[3]==t and k[5]>=.55]
    if not L: continue
    s=next((k for k in L if seed[t] and k[:2]==seed[t]),max(L,key=lambda k:k[5]))
    for k in L:
        p=[np.mean([best(q if not u else q[::-1],pic(k,n,14)) for n,q in ((n,pic(s,n)) for n in A)]) for u in (0,1)]
        out.append((k[0],k[1],k[2],t,s[0],s[1],int(p[1]>p[0]),round(float(p[0]),2),round(float(p[1]),2),k[4]))
csv.writer(open('maps/orient87.csv','w')).writerows([('column','y0','y1','type','seed_col','seed_y0','upside_down_vs_seed','score_same','score_turned','old_flag')]+out)
for t in seed:
    w=[o for o in out if o[3]==t]
    if w: su=next(o[9] for o in w if (o[0],o[1])==(o[4],o[5])); print('type',t,'seed',w[0][4:6],len(w),'copies; flag wrong:',[(o[0],o[1],o[7],o[8]) for o in w if (o[6]==1)!=(o[9]!=su)],' unclear:',sum(abs(o[7]-o[8])<.08 for o in w))
