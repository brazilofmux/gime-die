# plain 1986 metal crop. usage: metalcrop86.py scale ncols name:x0:x1:y0:y1 ...  -> metalcrop86.png in the current folder
import sys,numpy as np; from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
import os; G=os.environ.get('GIME_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=float(sys.argv[1]); N=int(sys.argv[2]); ims=[]
T={}
import glob
for f in glob.glob(G+'/tiles86/*_nets.npz'):
    n=os.path.basename(f)[:-9]
    if not os.path.exists(f'{G}/tiles86/{n}.png'): continue
    o=np.load(f)['origin']; i=Image.open(f'{G}/tiles86/{n}.png'); T[n]=(o[0],o[1],i)
for a in sys.argv[3:]:
    n,x0,x1,y0,y1=a.split(':'); x0,x1,y0,y1=map(int,(x0,x1,y0,y1)); best=None
    for k,(ox,oy,i) in T.items():
        m=min(x0-ox,ox+i.width/2.52-x1,y0-oy,oy+i.height/2.52-y1)
        if best is None or m>best[0]: best=(m,k)
    ox,oy,i=T[best[1]]; print(a,best)
    c=i.crop([int(q*2.52) for q in (x0-ox,y0-oy,x1-ox,y1-oy)]).convert('RGB').resize((int((x1-x0)*S),int((y1-y0)*S)),Image.LANCZOS); d=ImageDraw.Draw(c)
    for x in range(x0//50*50+50,x1,50): d.line(((x-x0)*S,0,(x-x0)*S,8),fill=(255,0,0)); d.text(((x-x0)*S+2,1),str(x),fill=(255,0,0))
    for y in range(y0//50*50+50,y1,50): d.line((0,(y-y0)*S,8,(y-y0)*S),fill=(255,0,0)); d.text((2,(y-y0)*S+1),str(y),fill=(255,0,0))
    d.text((60,14),n,fill=(0,0,255)); ims.append(c)
w=max(i.width for i in ims)+6;h=max(i.height for i in ims)+6; o=Image.new('RGB',(w*N,h*-(-len(ims)//N)),(0,0,255))
for k,i in enumerate(ims): o.paste(i,(k%N*w,k//N*h))
o.save('metalcrop86.png'); print(o.size)
