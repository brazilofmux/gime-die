# learn a via template for the 1987 metal: start from six vias picked by eye, average, find more in the routing channels, repeat
import numpy as np, sys
from scipy import ndimage as nd
from PIL import Image, ImageDraw
from scipy.signal import fftconvolve
S=sys.argv[1]; A=np.load(S+'/m1.npy',mmap_mode='r'); R=15
seed=[(8425,15102),(8236,15138),(8483,15312),(8398,15312),(8236,15347),(8425,15277)]
def cut(x,y): return np.array(A[y-R:y+R+1,x-R:x+R+1],dtype='f4')
yy,xx=np.mgrid[-R:R+1,-R:R+1]; rr=np.hypot(yy,xx); m=rr<=13
ring=np.where(rr<3.5,-1.0,np.where((rr>5)&(rr<9),1.0,np.where((rr>11)&(rr<14),-0.6,0))); ring-=ring.mean()
def snap(x,y):   # best bright-ring-around-a-dark-spot within 8 px of the click
    return max(((float((cut(x+i,y+j)*ring).sum()),x+i,y+j) for i in range(-8,9) for j in range(-8,9)))[1:]
def ncc(T,a):   # normalised match inside the round window only
    M=m.astype('f4'); N=M.sum(); t=(T-T[m].mean())*M; t/=np.sqrt((t*t).sum()); a=a-a.mean()
    f=lambda k,q: fftconvolve(q,k[::-1,::-1],mode='valid')
    s=f(M,a); v=np.maximum(f(M,a*a)-s*s/N,1); return f(t.astype('f4'),a)/np.sqrt(v)
P=[snap(*s) for s in seed]; print(P); T=np.mean([cut(*p) for p in P],0)
boxes=[(8150,13600,8650,20700),(12000,13600,12480,20700),(15480,13600,15960,20700),(11200,3300,11580,11400),(16950,3300,17560,11400)]
for it in range(4):
    hits=[]
    for x0,y0,x1,y1 in boxes:
        a=np.array(A[y0:y1,x0:x1],dtype='f4'); c=ncc(T,a); pk=(c==nd.maximum_filter(c,21))&(c>0.5); v,u=np.nonzero(pk)
        hits+=[(float(c[j,i]),x0+i+R,y0+j+R) for j,i in zip(v,u)]
    hits.sort(reverse=True); h=np.array([q[0] for q in hits]); print(it,len(h),np.histogram(h,np.arange(.5,1.01,.05))[0])
    T=np.mean([cut(x,y) for s,x,y in hits if s>0.8] ,0)
np.save('tools/via87_template.npy',T)
sh=Image.new('L',(20*66,8*66)); d=ImageDraw.Draw(sh)
rng=np.random.default_rng(1)
for r,lo in enumerate((.9,.85,.8,.75,.7,.65,.6,.55)):
    q=[k for k in hits if lo<=k[0]<lo+.05]; 
    for i,k in enumerate(rng.permutation(len(q))[:20]): sh.paste(Image.fromarray(cut(q[k][1],q[k][2]).astype('u1')).resize((62,62)),(i*66,r*66))
sh.save(S+'/via87.png')
