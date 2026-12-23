# all strips of columns not covered by a good match; a strip piece is a "seed", seeds found elsewhere in the gaps are copies
import numpy as np,sys,multiprocessing as mp; from PIL import Image,ImageDraw; from scipy import ndimage as nd, fft as sf
S=sys.argv[1]; A=np.load(S+'/a3.npy',mmap_mode='r')
def norm(g): g=g-nd.gaussian_filter(g,6); return g/np.sqrt(nd.gaussian_filter(g*g,12)+4)
half=lambda a: a[:a.shape[0]//2*2,:a.shape[1]//2*2].reshape(a.shape[0]//2,2,a.shape[1]//2,2).mean((1,3))
g=[]; X=[]
for c in range(38):
    z=np.load(f'{S}/c87_{c:02d}.npz'); P=z['cells']; X.append(int(z['x'])); y0,y1=(2950,11800) if c<14 else (13150,21150); P=P[(P[:,2]>.46)&~((P[:,3]==434)&(P[:,2]<.5))]; e=y0
    for a,b in [(p[0],p[1]) for p in P]+[(y1,y1)]:
        if a-e>110: g.append((c,int(e)-6,int(a)+6))
        e=max(e,b)
I=[norm(half(np.array(A[a:b,X[c]-180:X[c]+180],dtype='f4'))) for c,a,b in g]
blank=[i for i,q in enumerate(I) if np.array(A[g[i][1]:g[i][2],X[g[i][0]]-100:X[g[i][0]]+100],dtype='f4').std()<22]; print('strips',len(g),'blank',len(blank))
def score(a):
    # best match of a 100-row (200 px) piece from the middle of strip i inside every other strip
    i=a; q=I[i]; n=min(100,len(q)-8); m=(len(q)-n)//2; T=q[m:m+n,20:160]; T=(T-T.mean()); T/=np.linalg.norm(T); r=[]
    for j,p in enumerate(I):
        b=-1
        if len(p)>=n and j!=i:
            sh=(sf.next_fast_len(len(p)+n),320); F=sf.rfft2(p,sh); s2=np.pad(np.cumsum(np.cumsum(p*p,0),1),((1,0),(1,0))); v=s2[n:,140:]-s2[:-n,140:]-s2[n:,:-140]+s2[:-n,:-140]
            for U in (T,T[::-1]): c=sf.irfft2(F*np.conj(sf.rfft2(U,sh)),sh)[:len(p)-n+1,:41]/np.sqrt(np.maximum(v,1)); b=max(b,c.max())
        r.append(b)
    return r
with mp.get_context('fork').Pool(9) as pool: M=np.array(pool.map(score,range(len(I)),chunksize=4))
par=list(range(len(I)))
def f(a):
    while par[a]!=a: a=par[a]
    return a
for i in range(len(I)):
    for j in range(len(I)):
        if i in blank or j in blank or i==j: continue
        if M[i,j]>.55: par[f(i)]=f(j)
G={}
for i in range(len(I)):
    if i not in blank: G.setdefault(f(i),[]).append(i)
K=sorted(G.values(),key=lambda v:-sum(g[i][2]-g[i][1] for i in v)); print('groups',len(K)); 
for v in K[:14]: print(len(v),[(g[i][0],g[i][1],g[i][2]-g[i][1]) for i in v][:9])
im=Image.new('L',(9*245,900))
for k,v in enumerate(K[:9]):
    i=max(v,key=lambda i:(g[i][2]-g[i][1])<900 and (g[i][2]-g[i][1])); c,a,b=g[i]; b=min(b,a+1300); im.paste(Image.fromarray(np.array(A[a:b,X[c]-180:X[c]+180])).resize((240,(b-a)*2//3)),(k*245,0))
im.save(S+'/new.png')
