# Stitch quarter-scale 1986 50x frames over a region of gime86metal.tif coordinates.
# usage: stitch50.py x0 y0 x1 y1 out.png   (output at P = 2.52 px per metal px, grayscale)
import sys, os, glob, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.signal import fftconvolve
G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=(os.environ.get('GIME_SCRATCH') or os.path.join(G, 'scratch')) + '/'; os.makedirs(S, exist_ok=True)
K=1.26; P=2*K; QW,QH=1560,1040
reg={int(k):v for k,v in json.load(open(G+'/tiles86/reg50.json')).items()}
x0,y0,x1,y1=map(float,sys.argv[1:5])
g2=np.load(G+'/tiles86/g2.npy',mmap_mode='r')
POS=json.load(open(os.environ['POS'])) if os.environ.get('POS') else None   # solved positions from mosaic50.py/anchor50.py
FS=float(os.environ.get('FSCALE','1'))    # frame enlargement (anchor50's scale): true quarter px per metal px = P/FSCALE
SH=json.load(open(os.environ['SHARP'])) if os.environ.get('SHARP') else {}   # sharpness per frame (sharp50.py): soft frames give way
LOCSH=float(os.environ.get('LOCSH','0'))   # power on per-pixel focus measure (0 = off; 8 = sharpest frame wins)
TH=float(os.environ.get('FROT','0'))      # frame rotation, radians (anchor50's rotation): positions already include it
def frame_pos(a,i):
    r,c=divmod(i,57); mx,my=reg[a][:2]
    return mx+604*(56-c)/K, my+408*(4-r)/K          # metal coords of frame top-left
flats={}
def flat(a):
    if a not in flats:
        fs=sorted(glob.glob(f'{G}/tiles86/q/a{a}/*.jpg'))
        st=np.array([np.asarray(Image.open(f).convert('L').resize((390,260)),np.float32) for f in fs])
        fl=nd.gaussian_filter(np.median(st,0),6); fl/=fl.mean()
        flats[a]=np.asarray(Image.fromarray(fl).resize((QW,QH),Image.BILINEAR),np.float32)
    return flats[a]
W=int((x1-x0)*P); H=int((y1-y0)*P)
acc=np.zeros((H,W),np.float32); wsum=np.zeros((H,W),np.float32)
yy,xx=np.mgrid[0:QH,0:QW]; feather=np.minimum(np.minimum(xx,QW-1-xx),np.minimum(yy,QH-1-yy)).astype(np.float32); feather=np.clip(feather/150,0,1)**2+1e-3
log=[]
for a in sorted(reg):
    for f in sorted(glob.glob(f'{G}/tiles86/q/a{a}/*.jpg')):
        i=int(os.path.basename(f)[1:4]); fx,fy=frame_pos(a,i)
        if fx>x1 or fx+QW/P<x0 or fy>y1 or fy+QH/P<y0: continue
        if POS is not None and f'{a},{i}' in POS: fx,fy=POS[f'{a},{i}']
        q=np.asarray(Image.open(f).convert('L'),np.float32)/flat(a)
        if FS!=1 or TH!=0:
            q=np.asarray(Image.fromarray(q).resize((int(QW*FS),int(QH*FS)),Image.BILINEAR),np.float32)
            if TH!=0:
                q=np.asarray(Image.fromarray(q).rotate(-np.degrees(TH),Image.BILINEAR,fillcolor=float(np.median(q))),np.float32)
                # rotation is about the image centre: move the placement so the frame's top-left stays where POS puts it
                cx,cy=QW*FS/2/P,QH*FS/2/P
                fx,fy=fx+(cx-TH*cy)-cx,fy+(cy+TH*cx)-cy
        if POS is not None and f'{a},{i}' in POS: snr=99      # solved position: no per-frame refit
        else:
            # refine against the metal image (g2 is metal/2): search +-40 metal px
            m=40; gx0=int((fx-m)/2); gy0=int((fy-m)/2); gx1=int((fx+QW/P+m)/2); gy1=int((fy+QH/P+m)/2)
            ref=np.asarray(g2[max(gy0,0):gy1,max(gx0,0):gx1],np.float32)
            ref=nd.zoom(ref,P,order=1)
            qs=nd.zoom(q,0.5,order=1)
            hp=lambda v: v-nd.gaussian_filter(v,8)
            R,Q=hp(ref),hp(qs); Q=(Q-Q.mean())/Q.std()
            c=fftconvolve(R,Q[::-1,::-1],mode='valid')
            if c.size==0: snr=0
            else:
                iy,ix=np.unravel_index(np.argmax(c),c.shape); snr=float((c.max()-c.mean())/c.std())
                fx2=max(gx0,0)*2+ix/(P*0.5); fy2=max(gy0,0)*2+iy/(P*0.5)
                if snr>2.5: fx,fy=fx2,fy2
        log.append((a,i,round(fx,1),round(fy,1),round(snr,1)))
        X=int(round((fx-x0)*P)); Y=int(round((fy-y0)*P))
        fh,fw=q.shape; fe=feather if (fh,fw)==feather.shape else np.asarray(Image.fromarray(feather).resize((fw,fh),Image.BILINEAR))
        fe=fe*min(max(SH.get(f'{a},{i}',1.0),0.05),1.5)**4
        if LOCSH:
            # local focus: fine-detail energy over mid-band energy (contrast-free), smoothed; a steep power
            # makes the sharpest overlapping frame win almost outright instead of blending with blurred ones
            qs_=nd.gaussian_filter(q,0.8); fine=(qs_-nd.gaussian_filter(q,2.0))**2; mid=(nd.gaussian_filter(q,2.0)-nd.gaussian_filter(q,6.0))**2
            F_,M_=nd.gaussian_filter(fine,25),nd.gaussian_filter(mid,25)
            ls=F_/(M_+np.median(M_))          # floor: featureless areas must not look sharp
            fe=fe*np.clip(ls/np.median(ls),0.2,4)**LOCSH
        sx0,sy0=max(0,-X),max(0,-Y); sx1,sy1=min(fw,W-X),min(fh,H-Y)
        if sx1<=sx0 or sy1<=sy0: continue
        acc[Y+sy0:Y+sy1,X+sx0:X+sx1]+=q[sy0:sy1,sx0:sx1]*fe[sy0:sy1,sx0:sx1]
        wsum[Y+sy0:Y+sy1,X+sx0:X+sx1]+=fe[sy0:sy1,sx0:sx1]
out=acc/np.maximum(wsum,1e-6); out[wsum==0]=0
lo,hi=np.percentile(out[wsum>0],[0.5,99.5]); out=np.clip((out-lo)/(hi-lo)*255,0,255).astype(np.uint8)
Image.fromarray(out).save(sys.argv[5]); json.dump(log,open(sys.argv[5]+'.json','w'))
print(len(log),'frames; low-snr',[l for l in log if l[4]<=6][:10]); print(out.shape)
