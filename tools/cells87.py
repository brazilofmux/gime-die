# Read one 1987 cell column as a run of 1986 cells. usage: cells87.py dir column -> dir/c87_NN.npz
# Every 1986 template (cells86/templates, half resolution, NMOS turned to the left, plain and upside down) is matched along the column in
# acid2, acid3 and acid5; the best non-overlapping sequence is then picked by dynamic programming.
import numpy as np,sys,glob,re; from PIL import Image; from scipy import ndimage as nd, fft as sf
S,ci=sys.argv[1],int(sys.argv[2])
TOP=[9517,10277,11017,11754,12548,13271,14229,15076,15906,16785,17726,18767,19790,20784]
BOT=[3126,3742,4291,5020,5647,6427,7149,7965,8833,9650,10710,11718,12657,13572,14382,15315,16129,16913,17666,18388,19101,19869,20660,21423]
X=(TOP+BOT)[ci]; y0,y1=(2950,11800) if ci<14 else (13150,21150)
def norm(g): g=g-nd.gaussian_filter(g,6); return g/np.sqrt(nd.gaussian_filter(g*g,12)+4)
half=lambda a: a[:a.shape[0]//2*2,:a.shape[1]//2*2].reshape(a.shape[0]//2,2,a.shape[1]//2,2).mean((1,3))
G=[norm(half(np.array(np.load(f'{S}/{n}.npy',mmap_mode='r')[y0:y1,X-180:X+180],dtype='f4'))) for n in ('a2','a3','a5')]
def shift_to(ref,g):
    # line picture g up with ref: best shift (+-14 half px) in 300-row pieces, then a straight line through the good ones
    R=[]
    for y in range(20,ref.shape[0]-320,150):
        a,b=ref[y:y+300],g[y:y+300]; c=sf.irfft2(sf.rfft2(a)*np.conj(sf.rfft2(b)),a.shape); c=np.roll(c,(14,14),(0,1))[:29,:29]; j,i=np.unravel_index(c.argmax(),c.shape)
        R.append((y+150,j-14,i-14,c.max()/np.linalg.norm(a)/np.linalg.norm(b)))
    R=np.array(R); w=R[:,3]>.25
    if w.sum()<4: return g,0
    out=[]
    for k in (1,2):
        v=w.copy()
        for _ in range(4): q=np.polyfit(R[v,0],R[v,k],1); r=np.abs(np.polyval(q,R[:,0])-R[:,k]); v=w&(r<max(1.5,2*np.median(r[v])))
        out.append(q)
    yy,xx=np.mgrid[0:g.shape[0],0:g.shape[1]].astype('f4'); return nd.map_coordinates(g,[yy-np.polyval(out[0],yy),xx-np.polyval(out[1],yy)],order=1).astype('f4'),w.mean()
q0,q2=shift_to(G[1],G[0]),shift_to(G[1],G[2]); G=[q0[0],G[1],q2[0]]                 # acid3 is the reference
H,W=G[0].shape; sh=(sf.next_fast_len(H+300),sf.next_fast_len(W+150)); F=[sf.rfft2(g,sh) for g in G]
I=[np.pad(np.cumsum(np.cumsum(q,0),1),((1,0),(1,0))) for g in G for q in (g,g*g)]
box=lambda i,h,w: i[h:,w:]-i[:-h,w:]-i[h:,:-w]+i[:-h,:-w]
hits=[]
for f in sorted(glob.glob('cells86/templates/T*_type*.png')):
    t=int(re.search(r'type(\d+)',f)[1]); T=np.array(Image.open(f).convert('L'),dtype='f4')[:,65:335][:,::-1]; full=T.shape[0]
    if full<24: continue
    for ud in (0,1):
        U=norm(half(T[::-1] if ud else T)); m=5 if full>=80 else 3; U=U[m:-m]; h,w=U.shape; U=U-U.mean(); U/=np.linalg.norm(U); K=np.conj(sf.rfft2(U,sh)); s=0
        for k in range(3):
            c=sf.irfft2(F[k]*K,sh)[:H-h+1,:W-w+1]; a,b=box(I[2*k],h,w),box(I[2*k+1],h,w); s=s+nd.maximum_filter(c/np.sqrt(np.maximum(b-a*a/(h*w),1)),3)
        s/=3; best=s.max(1); xs=s.argmax(1); pk=(best==nd.maximum_filter1d(best,9))&(best>.35)
        for y in np.flatnonzero(pk): hits.append((y-m,y+h+m,best[y],t,ud,xs[y]))
hits=np.array(hits); o=np.argsort(hits[:,1]); hits=hits[o]; e=hits[:,1].astype(int); B=np.zeros(H+400); src=np.full(H+400,-1); k=0
for y in range(1,H+20):
    B[y]=B[y-1]; src[y]=-1
    while k<len(hits) and e[k]<=y:
        a=max(int(hits[k,0])+4,0); v=B[min(a,y-1)]+(hits[k,1]-hits[k,0])*(hits[k,2]-.38)      # neighbours may overlap by the template's margin
        if v>B[y]: B[y]=v; src[y]=k
        k+=1
y=H+19; P=[]
while y>0:
    if src[y]>=0: P.append(hits[int(src[y])]); y=min(max(int(P[-1][0])+4,0),y-1)
    else: y-=1
P=np.array(P[::-1]); P[:,0]=P[:,0]*2+y0; P[:,1]=P[:,1]*2+y0; np.savez(f'{S}/c87_{ci:02d}.npz',cells=P,x=X)
print(ci,'aligned %.2f %.2f'%(q0[1],q2[1]),'cells',len(P),'covered %.2f'%((P[:,1]-P[:,0]).sum()/(y1-y0)),'score 10/50%',np.percentile(P[:,2],(10,50)).round(2),flush=True)
