# Mean picture of a 1987 cell over all its copies, transistors and metal. usage: meancell87.py dir column y0 y1 out_prefix [min]
# The seed is found again (plain and upside down) in all 38 columns of acid3; every copy is then lined up in acid2, 3, 5 and the averaged metal.
import numpy as np,sys,glob; from PIL import Image; from scipy import ndimage as nd, fft as sf
S,c0,y0,y1,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; T0=float(sys.argv[6]) if len(sys.argv)>6 else .55
A={n:np.load(f'{S}/{n}.npy',mmap_mode='r') for n in ('a2','a3','a5','avg87')}; X=[int(np.load(f'{S}/c87_{c:02d}.npz')['x']) for c in range(38)]
def nz(g): g=g-nd.gaussian_filter(g,10); return g/np.sqrt(nd.gaussian_filter(g*g,20)+6)
cut=lambda n,x,a,b,w=185: nz(np.array(A[n][a:b,x-w:x+w],dtype='f4')); raw=lambda n,x,a,b,w=185: np.array(A[n][a:b,x-w:x+w],dtype='f4')
seed=cut('a3',X[c0],y0,y1); h=y1-y0; t=seed[5:-5,20:-20]; t=t-t.mean(); t/=np.linalg.norm(t); H=[]
def scan(c):
    H=[]
    a,b=(2950,11800) if c<14 else (13150,21150); g=cut('a3',X[c],a,b); sh=(sf.next_fast_len(len(g)+h),540); F=sf.rfft2(g,sh); I=np.pad(np.cumsum(np.cumsum(g*g,0),1),((1,0),(1,0))); th,tw=t.shape; v=np.sqrt(I[th:,tw:]-I[:-th,tw:]-I[th:,:-tw]+I[:-th,:-tw])
    for u in (0,1):
        m=sf.irfft2(F*np.conj(sf.rfft2(t[::-1] if u else t,sh)),sh)[:len(g)-th+1,:371-tw]/v; bx=m.max(1)
        for y in np.flatnonzero((bx==nd.maximum_filter1d(bx,h//2))&(bx>T0)): H.append((float(bx[y]),c,int(a+y-5),u,int(m[y].argmax())-20))
    return H
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(6) as ex: H=[h for q in ex.map(scan,range(38)) for h in q]
H.sort(reverse=True); print('copies',[(round(s,2),c,y,u,x) for s,c,y,u,x in H])
def line(ref,g,r=12):
    # shift that lines g up with ref (both same size)
    q=sf.irfft2(sf.rfft2(ref)*np.conj(sf.rfft2(g)),ref.shape); q=np.roll(q,(r,r),(0,1))[:2*r+1,:2*r+1]; j,i=np.unravel_index(q.argmax(),q.shape); return j-r,i-r
res={}
for lay in ('acid','metal'):
    P=[]
    for s,c,y,u,x in H:
        for n in (('a3','a2','a5') if lay=='acid' else ('avg87',)):
            a=raw(n,X[c]+x,y-14,y+h+14,199); a=a[::-1] if u else a
            q=nz(a)[14:-14,14:-14]
            if lay=='acid': dy,dx=line(seed,q)
            else: dy,dx=(-1 if not u else 1),-5; 
            if lay=='metal' and P:
                j,i=line(nz(np.mean(P,0)),nz(a[14-dy:14-dy+h,14-dx:14-dx+370]),6); dy+=j; dx+=i
            w=a[14-dy:14-dy+h,14-dx:14-dx+370]
            if w.shape==(h,370): P.append((w-w.mean())/w.std())
    P=np.array(P); res[lay]=P; m=np.median(P,0) if len(P)>4 else P.mean(0); lo,hi=np.percentile(m,(1,99)); Image.fromarray((np.clip((m-lo)/(hi-lo),0,1)*255).astype('u1')).save(f'{out}_{lay}.png'); print(lay,len(P))
