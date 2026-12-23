# local offset of each picture against m1 on a grid (phase correlation of gradient magnitude), all four turns tried on a coarse copy
import numpy as np, sys, json
S=sys.argv[1]; n=sys.argv[2]
A=np.load(f'{S}/m1.npy',mmap_mode='r'); B=np.load(f'{S}/{n}.npy',mmap_mode='r')
def g(a):
    a=a.astype('f4'); y,x=np.gradient(a); r=np.hypot(x,y); return (r-r.mean())*np.outer(np.hanning(r.shape[0]),np.hanning(r.shape[1]))
def pc(a,b):
    F=np.fft.rfft2(g(a))*np.conj(np.fft.rfft2(g(b))); c=np.fft.irfft2(F/(abs(F)+1e-3*abs(F).mean()),a.shape)
    i=np.unravel_index(c.argmax(),c.shape); d=[k if k<s//2 else k-s for k,s in zip(i,c.shape)]; return d,float(c.max()/c.std())
def sm(a): h,w=[s//12*12 for s in a.shape]; return np.array(a[:h,:w]).reshape(h//12,12,w//12,12).mean((1,3))
a=sm(A)[:2000,:2000]; b=sm(B)[:2000,:2000]
best=max(((pc(a,np.rot90(b,k)),k) for k in range(4)),key=lambda t:t[0][1]); print(n,'turn',best[1]*90,'coarse offset',[12*d for d in best[0][0]],'score',round(best[0][1],1))
k=best[1]; B=np.rot90(B,k); oy,ox=[12*d for d in best[0][0]]
R=[]
for y in range(1500,22600,3000):
    row=[]
    for x in range(1500,22600,3000):
        p=A[y:y+1024,x:x+1024]; q=B[max(y-oy,0):y-oy+1024,max(x-ox,0):x-ox+1024]
        if p.shape!=q.shape or p.size<1024*1024: row.append('   --   '); continue
        d,s=pc(p,q); row.append('%4d,%4d/%3d'%(d[0]+oy,d[1]+ox,s))
    print('  '.join(row))
