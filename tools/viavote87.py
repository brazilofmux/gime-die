# Join the via candidates of the three 1987 metal pictures. usage: viavote87.py dir (holding m1/m8/m9.npy, vias87.npy, fit_m8/m9.npy)
# At every candidate the three patches are lined up (+-3 px), brought to the same contrast and averaged; the average is scored. Grain averages out, a hole does not.
import numpy as np,sys; S=sys.argv[1]
T=np.load('tools/via87_template.npy'); R=15; yy,xx=np.mgrid[-R:R+1,-R:R+1]; rr=np.hypot(yy,xx); m=rr<=13
t=T[m]-T[m].mean(); t/=np.sqrt((t*t).sum()); core=rr<2.5; ring=(rr>5.5)&(rr<8.5)
V=np.load(S+'/vias87.npy'); A={q:np.load(f'{S}/{q}.npy',mmap_mode='r') for q in ('m1','m8','m9')}; C={q:np.load(f'{S}/fit_{q}.npy') for q in ('m8','m9')}
def basis(p): u,v=p[:,0]/12000-1,p[:,1]/12000-1; return np.stack([np.ones_like(u),u,v,u*v,u*u,v*v,u**3,v**3,u*u*v,u*v*v],1)
pos={'m1':V[:,:2]}; 
for q in C: pos[q]=V[:,:2]-basis(V[:,:2])@C[q]
def ncc(p): w=p[m]-p[m].mean(); return float((w*t).sum()/np.sqrt((w*w).sum()+1))
out=[]
for k in range(len(V)):
    ps=[]
    for q in A:
        x,y=np.rint(pos[q][k]).astype(int); a=np.array(A[q][y-R-3:y+R+4,x-R-3:x+R+4],dtype='f4')
        if a.shape!=(2*R+7,2*R+7): continue
        best=max((a[j:j+2*R+1,i:i+2*R+1] for j in range(7) for i in range(7)),key=ncc); ps.append((best-best.mean())/(best.std()+1))
    if not ps: out.append((V[k,0],V[k,1],0,-9)); continue   # at the picture's edge
    p=np.mean(ps,0); out.append((V[k,0],V[k,1],ncc(p),p[ring].mean()-p[core].mean()))
np.save(S+'/viascore87.npy',np.array(out))
