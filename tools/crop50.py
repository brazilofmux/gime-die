# crop50.py out.png cx cy [half_w half_h k]: 1986 50x metal frame around metal position (cx,cy), registered against tiles86/g2.npy.
# Uses frames already unpacked in tiles86/full/aN/fNNN.tif; prints the frames it would need if none fits. Prints NCC, position found and the runner-up score.
import sys,os,numpy as np;from PIL import Image,ImageDraw
from scipy.signal import fftconvolve
sys.path.insert(0,'tools');from tiles86 import frames_for,frame_rect
out,cx,cy=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);hw,hh,k=[float(v) for v in (sys.argv[4:7] or (170,60,6))]
g=np.load('tiles86/g2.npy',mmap_mode='r');Q=8;PX=10.08
def small(im):
    q=Q if im.width>4000 else Q//4
    im=im.resize((im.width//q,im.height//q),Image.BOX);return np.asarray(im,float)     # 1.26 px per metal px
best=[]
need=[]
for a,i,R,c in frames_for(cx-700,cy-900,cx+700,cy+400):
    f=f'tiles86/full/a{a}/f{i:03d}.tif'
    if not os.path.exists(f):
        need.append((a,i));f=f'tiles86/q/a{a}/f{i:03d}.jpg'                              # quarter-size copy: good enough to follow wires
        if not os.path.exists(f):continue
    x,y,_,_=frame_rect(R,c)
    t=small(Image.open(f).convert('L'));h,w=t.shape;t=t[h//4:3*h//4,w//4:3*w//4];s=1/1.26
    T=np.asarray(Image.fromarray(t.astype('float32')).resize((int(t.shape[1]*s/2),int(t.shape[0]*s/2)),Image.BOX),float)
    ox,oy=w/4*s,h/4*s                                                                 # crop offset in metal px
    gx,gy=int(x+ox-350),int(y+oy-250);W=T.shape[1]+350+350;H=T.shape[0]+250+500
    A=np.asarray(g[max(gy,0)//2:max(gy,0)//2+H,max(gx,0)//2:max(gx,0)//2+W],float)
    if A.shape[0]<=T.shape[0] or A.shape[1]<=T.shape[1]:continue
    t0=T-T.mean();n=t0.size;o=np.ones_like(t0)
    num=fftconvolve(A,t0[::-1,::-1],'valid');m=fftconvolve(A,o,'valid')/n;v=np.maximum(fftconvolve(A*A,o,'valid')/n-m*m,1)
    N=num/n/np.sqrt(v)/t0.std();p=np.unravel_index(N.argmax(),N.shape);q=N[p];M=N.copy();M[max(0,p[0]-15):p[0]+16,max(0,p[1]-15):p[1]+16]=-1
    fx=max(gx,0)//2*2+p[1]*2-ox;fy=max(gy,0)//2*2+p[0]*2-oy                            # metal position of frame corner
    mx=min(cx-hw-fx,fx+780/1.26-cx-hw,cy-hh-fy,fy+520/1.26-cy-hh)
    best.append((q>.45 and mx>0,q,M.max(),f,fx,fy,mx))
best.sort(reverse=True)
for b in best[:5]:print('ok ' if b[0] else 'no ',f'{b[1]:.2f} next {b[2]:.2f} {b[3]} at {b[4]:.0f},{b[5]:.0f} margin {b[6]:.0f}')
if not best or not best[0][0]:print('missing frames:',need);sys.exit(1)
_,_,_,f,fx,fy,_=best[0];I=Image.open(f).convert('L');PX/=1 if I.width>4000 else 4
b=[(cx-hw-fx)*PX,(cy-hh-fy)*PX,(cx+hw-fx)*PX,(cy+hh-fy)*PX]
q=np.asarray(I.crop([int(v) for v in b]).resize((int(2*hw*k),int(2*hh*k)),1),float);lo,hi=np.percentile(q,[.5,99.7])
O=Image.fromarray((((q-lo)/(hi-lo)).clip(0,1)**.6*255).astype('uint8')).convert('RGB');d=ImageDraw.Draw(O)
for x in range(-(-int(cx-hw)//50)*50,int(cx+hw),50):d.text(((x-cx+hw)*k,0),str(x),fill=(255,90,0),stroke_width=2,stroke_fill=(0,0,0))
for y in range(-(-int(cy-hh)//20)*20,int(cy+hh),20):d.text((0,(y-cy+hh)*k-6),str(y),fill=(255,220,0),stroke_width=2,stroke_fill=(0,0,0))
O.save(out)
