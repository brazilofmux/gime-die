# hstrips86.py out.png y:x0:x1 ...: horizontal wires as strips (metal photo), to look for vias partway along them
import sys,numpy as np;from PIL import Image,ImageDraw
g=np.load('tiles86/g2.npy',mmap_mode='r');I=[]
for a in sys.argv[2:]:
    y,x0,x1=map(int,a.split(':'))
    for s in range(x0,x1,1100):
        e=min(s+1140,x1);m=Image.fromarray(np.asarray(g[(y-42)//2:(y+42)//2,s//2:e//2],'uint8')).convert('RGB');m=m.resize((int(m.width*3.4),int(m.height*3)),1);d=ImageDraw.Draw(m)
        for q in range((s+99)//100*100,e,100):d.text(((q-s)*1.7,0),str(q),fill=(255,0,0),stroke_width=2,stroke_fill=(255,255,255),font_size=12)
        d.text((2,60),f'y{y}',fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0),font_size=16);d.line([(0,64),(8,64)],fill=(0,220,0),width=3);I.append(m)
O=Image.new('RGB',(1945,sum(i.height+5 for i in I)),(0,0,160));t=0
for i in I:O.paste(i,(0,t));t+=i.height+5
O.save(sys.argv[1]);print(O.size)
