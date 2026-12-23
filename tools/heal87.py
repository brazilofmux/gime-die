# Pairs of 1987 wire ends that face each other on one track across a small gap and belong to different nets: broken by dirt, or two wires?
# usage: heal87.py dir -> dir/heal.npy  rows (layer, end a, end b, cross, via at a, via at b, longest dark run, seg i, seg j)
import numpy as np,sys; from scipy.spatial import cKDTree
S=sys.argv[1]; A=np.load(S+'/avg87.npy',mmap_mode='r'); z=np.load(S+'/nets87j.npz'); seg,root=z['seg'],z['root']
via=np.loadtxt('maps/vias87.csv',delimiter=',',skiprows=1); T=cKDTree(via[via[:,2]>=1.02][:,:2]); out=[]
for l in (0,1):
    I=np.flatnonzero(seg[:,0]==l); s=seg[I]; st=cKDTree(np.c_[s[:,1],s[:,3]*3.])
    for k,(i,r) in enumerate(zip(I,s)):
        q,c1=float(r[2]),float(r[4])
        for j in st.query_ball_point((q+24,c1*3.),30):
            t=s[j]; p,c0=float(t[1]),float(t[3]); 
            if j==k or root[I[j]]==root[i] or not 1<=p-q<=48 or abs(c0-c1)>8: continue
            xy=lambda a,c:(c,a) if l==0 else (a,c)
            va,vb=T.query(xy(q,c1))[0]<17, T.query(xy(p,c0))[0]<17
            a0,a1=int(q)-4,int(p)+5; m=int(round((c0+c1)/2)); g=np.array(A[a0:a1,m-7:m+8] if l==0 else A[m-7:m+8,a0:a1].T,dtype=float).max(1)
            d=g<110; run=b=0
            for v in d: b=b+1 if v else 0; run=max(run,b)
            out.append((l,q,p,m,va,vb,run,i,I[j]))
o=np.array(out,dtype=int); np.save(S+'/heal.npy',o)
print(len(o),'pairs'); 
for va,vb in ((0,0),(1,0),(0,1),(1,1)):
    w=o[(o[:,4]==va)&(o[:,5]==vb)]; print('via at ends',va,vb,':',len(w),' longest dark run',np.bincount(np.minimum(w[:,6],20)).tolist() if len(w) else '')
