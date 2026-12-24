# average of the eight 1987 data port slices, metal and acid, coordinates of the first slice (y 8635-9035). usage: port87.py dir
import numpy as np,sys
from PIL import Image,ImageDraw
M=np.load(sys.argv[1]+'/m1.npy',mmap_mode='r'); A=np.load(sys.argv[1]+'/a3.npy',mmap_mode='r')
X0,X1,Y0,H=2990,3650,8630,400
def n(g): g=np.array(g,float); g-=g.mean(); return g/g.std()
O=[]
for P,nm,ox,oy in ((M,'metal',0,0),(A,'acid',-3,-12)):
    ref=n(P[Y0+oy:Y0+oy+H,X0+ox:X1+ox]); acc=[]
    y=Y0
    for i in range(8):
        y=[8840,9217,9598,9975,10355,10738,11118,11495][i]-8840+Y0; b=(-9,)
        for dy in range(-14,15,2):
            for dx in range(-8,9,2):
                g=n(P[y+oy+dy:y+oy+dy+H,X0+ox+dx:X1+ox+dx]); c=(g[::4,::4]*ref[::4,::4]).mean()
                if c>b[0]: b=(c,dx,dy)
        print(nm,i,b); g=n(P[y+oy+b[2]:y+oy+b[2]+H,X0+ox+b[1]:X1+ox+b[1]])
        if b[0]>.6: acc.append(g)
    O.append(np.mean(acc,0))
s=2.6
for g,nm in zip(O,('pm','pa')):
    a,b=np.percentile(g,[1,99]); im=Image.fromarray((np.clip((g-a)/(b-a),0,1)*255).astype('u1')).resize((int((X1-X0)*s),int(H*s)),1).convert('RGB'); d=ImageDraw.Draw(im)
    for x in range(X0+10,X1,50): d.line([((x-X0)*s,0),((x-X0)*s,8)],fill=(255,0,0)); d.text(((x-X0)*s+2,0),str(x),fill=(255,0,0))
    for y in range(Y0+20,Y0+H,50): d.line([(0,(y-Y0)*s),(8,(y-Y0)*s)],fill=(255,0,0)); d.text((0,(y-Y0)*s),str(y),fill=(255,0,0))
    im.save(sys.argv[1]+"/"+nm+'.png')
