# Average all copies of a cell found by ffind86.py (metal | transistors), and test every wire row of the cell:
# how many copies have a metal-2 wire on both sides, neither side, or one side only. A row that is never
# one-sided is a pass-through; a pin row has a stub in every copy.
# usage: family86.py ffind_output span out.png min_score
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import look86 as L, viapins86 as V
from multiprocessing import Pool; from scipy import ndimage as nd; from PIL import Image,ImageDraw
G=V.G;K=2.52;H=24298;HW=210;S=2.0;P=60;ix=L.ix
def rd(ci,y0,y1):
    """metal, acid at S px/metal px, y0..y1"""
    yc=(y0+y1)/2;best=None
    for k,(a,b) in ix['xc'].items():
        n,c=k.split(':');j=V.ST.index(n);e=V.EXT[j]
        if int(c)!=ci: continue
        cm=V.base(ci,yc)+a+b*(yc-12000);m=min(cm-HW-e[0],e[2]-cm-HW,y0-e[1],e[3]-y1)
        if best is None or m>best[0]: best=(m,n,e,cm)
    if best is None or best[0]<-25: return None
    _,n,e,cm=best;da,db=ix['dy'].get(f'{n}:{ci}',(-20.,0.));dy=da+db*(yc-12000)
    im=Image.open(f'{G}/tiles86/{n}.png').convert('L');w,h=int(2*HW*S),int((y1-y0)*S)
    m=np.asarray(im.crop([int(q*K) for q in(cm-HW-e[0],y0-e[1],cm+HW-e[0],y1-e[1])]).resize((w,h),Image.LANCZOS),np.float32)
    c=np.load(f'{G}/cells86/col{ci:02d}.npy',mmap_mode='r');Y=np.arange(h)/S+y0-dy;R=H-1-(Y-V.fit['dy'][2])-2300
    X=270-(np.arange(w)/S-HW-22/1.26);r0=max(int(R.min())-2,0);q=np.asarray(c[r0:int(R.max())+3],np.float32);q=q.mean(2) if q.ndim==3 else q
    a=nd.map_coordinates(q,np.meshgrid(R-r0,X,indexing='ij'),order=1,mode='nearest')
    return m,a,n,cm
hp=lambda z:nd.gaussian_filter(z,2)-nd.gaussian_filter(z,20)
if __name__=='__main__': f,span,tag,thr=sys.argv[1],int(sys.argv[2]),sys.argv[3],float(sys.argv[4])
def fsh(z,ref,R=24,RX=6):
    c=int(P*S);h=hp(z)[:,60:-60];t=np.zeros_like(h);t[c:-c]=ref[c:-c,60:-60];t[c:-c]-=t[c:-c].mean()
    k=np.fft.irfft2(np.fft.rfft2(h)*np.conj(np.fft.rfft2(t)),s=h.shape);b=(-9,0,0)
    for d in range(-R,R+1):
        for x in range(-RX,RX+1):
            if k[d,x]>b[0]: b=(float(k[d,x]),d,x)
    q=np.roll(h,(-b[1],-b[2]),(0,1))[c:-c];q=q-q.mean();u=t[c:-c]
    return float((q*u).sum()/np.sqrt((q*q).sum()*(u*u).sum())),b[1],b[2]
def job(a):
    o,span=a
    r=rd(o['col'],o['y']-P-(20 if o['flip'] else 0),o['y']+span+P-(20 if o['flip'] else 0))
    if r is None: return None
    m,a,n,cm=r
    return (m[::-1],a[::-1],n) if o['flip'] else (m,a,n)
if __name__=='__main__':
    O=[dict(s=float(q[0]),col=int(q[1]),y=int(q[2]),flip=int(q[4])) for q in (l.split() for l in open(f)) if len(q)==5 and q[0][0] in '01' and float(q[0])>=thr]
    with Pool(2) as p: Z=p.map(job,[(o,span) for o in O])
    g=[(o,z) for o,z in zip(O,Z) if z]; res={}
    for k,name in((1,'acid'),(0,'metal')):
        X=[z[k] for _,z in g];ref=hp(X[0])
        for it in range(2):
            s=[fsh(x,ref) for x in X]
            N=np.array([nd.shift((x-x.mean())/x.std(),(-d,-e),order=1,mode='nearest') for x,(v,d,e) in zip(X,s)]);kp=[i for i in range(len(X)) if s[i][0]>.45];ref=hp(N[kp].mean(0))
        res[name]=(N[kp],kp)
    A=res['metal'][0];OO=[g[i][0] for i in res['metal'][1]];print(tag,'copies',len(O),'metal',len(A),'acid',len(res['acid'][0]))
    def b(z,y,x0,x1):
        q=lambda a,c:z[max(int((y+a)*S),0):int((y+c)*S),x0*2:x1*2].mean(); return q(-5,5)-min(q(-19,-14),q(14,19))
    # phase of the 35 px rows
    pr=np.array([np.mean([max(b(z,y,37,60),0)+max(b(z,y,345,385),0) for z in A]) for y in range(20,int(A.shape[1]/S)-20)]);n=int((len(pr))/34.9)
    ph=max(range(35),key=lambda q:sum(pr[int(q+34.9*i)] for i in range(n-0) if q+34.9*i<len(pr)));y=20+ph
    while y<A.shape[1]/S-20:
        l=np.array([b(z,y,37,60)>.6 for z in A]);r=np.array([b(z,y,345,385)>.6 for z in A])
        print('row %5.0f both %2d none %2d L %2d R %2d'%(y,(l&r).sum(),(~l&~r).sum(),(l&~r).sum(),(~l&r).sum()),'  in seed copy:','L' if l[0] else '-','R' if r[0] else '-', 'metal y %.0f'%(OO[0]['y']-P+y)); y+=34.9
    M=[A.mean(0),res['acid'][0].mean(0)];c8=lambda z:np.clip((z-np.percentile(z,.5))/(np.percentile(z,99.5)-np.percentile(z,.5))*255,0,255).astype(np.uint8)
    U=1.5;h,w=M[0].shape;W,Hh=int(w*U),int(h*U);im=Image.new('RGB',(2*W+10,Hh));d=ImageDraw.Draw(im)
    for k,m in enumerate(M):
        im.paste(Image.fromarray(c8(m)).resize((W,Hh),Image.LANCZOS),(k*(W+10),0))
        for x in range(0,420,50): u=k*(W+10)+x*S*U;d.line((u,0,u,Hh),fill=(0,90,160));d.text((u+2,1),str(x),fill=(255,255,0))
        for y in range(0,int(h/S),50): u=y*S*U;d.line((k*(W+10),u,k*(W+10)+W,u),fill=(0,90,160));d.text((k*(W+10)+2,u+1),str(y),fill=(255,255,0))
    im.save(tag)
