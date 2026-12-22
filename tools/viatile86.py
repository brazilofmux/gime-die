# side-by-side tiles at claimed vias: args label:x:y ...
import sys; sys.path[:0]=['tools']; import numpy as np, viapins86 as V
from PIL import Image,ImageDraw; Image.MAX_IMAGE_PIXELS=None
out=sys.argv[1]; P=[q.split(':') for q in sys.argv[2:]]; h=30;S=6;N=6; T=2*h*S; o=Image.new('RGB',(N*(T+8),-(-len(P)//N)*(T+20)));d=ImageDraw.Draw(o)
for i,(k,x,y) in enumerate(P):
    x,y=int(x),int(y); n,e=max(((n,e) for n,e in zip(V.ST,V.EXT)),key=lambda t:min(x-h-t[1][0],t[1][2]-x-h,y-h-t[1][1],t[1][3]-y-h))
    c=Image.open(f'tiles86/{n}.png').convert('L').crop([int(v*2.52) for v in (x-h-e[0],y-h-e[1],x+h-e[0],y+h-e[1])]).resize((T,T),3);a=np.asarray(c,float);a=(a-np.percentile(a,1))/(np.percentile(a,99)-np.percentile(a,1))*255
    X,Y=i%N*(T+8),i//N*(T+20);o.paste(Image.fromarray(a.clip(0,255).astype('uint8')),(X,Y+14));d.text((X+2,Y),f'{k} {x},{y}',fill=(255,255,0))
o.save(out)
