# longstrip.py out x y0 y1 [n [halfwidth]]: one vertical track over a long run, n panels, traced V segments listed
import sys,numpy as np;from PIL import Image,ImageDraw
o,x,y0,y1=sys.argv[1],*map(int,sys.argv[2:5]);n=int(sys.argv[5]) if len(sys.argv)>5 else 7;h=int(sys.argv[6]) if len(sys.argv)>6 else 70
g=np.load('tiles86/g2.npy',mmap_mode='r');st=(y1-y0)/n;I=[]
for i in range(n):
    a=int(y0+i*st);b=int(a+st+40);p=np.asarray(g[a//2:b//2,(x-h)//2:(x+h)//2],'uint8');k=1.15
    m=Image.fromarray(p).convert('RGB').resize((210,int((b-a)*k)),1);d=ImageDraw.Draw(m)
    for q in range((a+99)//100*100,b,100):d.text((0,(q-a)*k-6),str(q),fill=(255,0,0),stroke_width=1,stroke_fill=(255,255,255))
    d.line([(105,0),(105,8)],fill=(0,200,0),width=3);I.append(m)
O=Image.new('RGB',(215*n,max(i.height for i in I)));[O.paste(m,(215*i,0)) for i,m in enumerate(I)];O.save(o);print(O.size)
