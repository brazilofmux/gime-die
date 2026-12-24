# Find copies of a cell on the 1987 die by its acid photo: scratch_dir column y0 y1
import numpy as np,sys
a=np.load(sys.argv[1]+'/a3.npy',mmap_mode='r'); m=np.load(sys.argv[1]+'/avg87.npy',mmap_mode='r')
print(a.shape,m.shape,a.dtype)
cx=[9517,10277,11017,11754,12548,13271,14229,15076,15906,16785,17726,18767,19790,20784]
bx=[3126,3742,4291,5020,5647,6427,7149,7965,8833,9650,10710,11718,12657,13572,14382,15315,16129,16913,17666,18388,19101,19869,20660,21423]
def g(x0,x1,y0,y1):
    z=np.asarray(a[y0:y1,x0:x1]).astype(np.float32)
    if z.ndim==3: z=z.mean(2)
    h,w=z.shape[0]//4*4,z.shape[1]//4*4; return z[:h,:w].reshape(h//4,4,w//4,4).mean((1,3))
def match(s,t):
    h,w=t.shape; tz=(t-t.mean())/t.std(); best=np.full(s.shape[0]-h+1,-1.)
    n=1<<int(np.ceil(np.log2(s.shape[0]+h)))
    for dx in range(0,s.shape[1]-w+1):
        z=s[:,dx:dx+w]
        num=np.fft.irfft((np.fft.rfft(z,n,axis=0)*np.conj(np.fft.rfft(tz,n,axis=0))).sum(1),n)[:len(best)]
        c1=np.concatenate([[0],np.cumsum(z.sum(1),dtype=float)]); c2=np.concatenate([[0],np.cumsum((z.astype(float)**2).sum(1))])
        N=h*w; m1=(c1[h:]-c1[:-h])/N; v=(c2[h:]-c2[:-h])/N-m1**2
        best=np.maximum(best,num/N/np.sqrt(np.maximum(v,1e-6)))
    return best
c,y0,y1=[int(v) for v in sys.argv[2:5]]
X=(cx+bx)[c]; t=g(X-165,X+165,y0,y1)
out=[]
for i,x in enumerate(cx+bx):
    lo,hi=(2950,11800) if i<14 else (13150,21150)
    s=g(x-195,x+195,lo,hi)
    for f,tt in ((0,t),(1,t[::-1])):
        r=match(s,tt)
        while r.max()>0.5:
            k=int(r.argmax()); out.append((float(r[k]),i,lo+4*k,f)); r[max(0,k-25):k+25]=-1
out.sort(reverse=True)
for o in out[:16]: print('%.2f col %d y %d flip %d'%o)
