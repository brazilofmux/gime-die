# stack transistor/metal views of several cells, compact: cells.py out.png k col:row[:half] ...
import sys,subprocess;from PIL import Image,ImageDraw
o,k=sys.argv[1],sys.argv[2];I=[]
P=[]
for n,a in enumerate(sys.argv[3:]):
    c,y,*h=a.split(':');h=int(h[0]) if h else 85;f=f'{o}.{n}.png';P.append((a,f,subprocess.Popen(['.venv/bin/python','-I','tools/acidmetal86.py',c,str(int(y)-h),str(int(y)+h),f,k],stdout=-3)))
for a,f,q in P:
    q.wait();i=Image.open(f);w=i.width;c=(w-60)//2;t=int(c*.13);J=Image.new('RGB',(2*(c-2*t)+60,i.height+16),(0,0,120))
    J.paste(i.crop((t,0,c-t,i.height)),(0,16));J.paste(i.crop((c-0,0,c+60,i.height)),(c-2*t,16));J.paste(i.crop((c+60+t,0,w-t,i.height)),(c-2*t+60,16));ImageDraw.Draw(J).text((4,2),a,fill=(255,255,255));I.append(J)
cols=2;R=[I[i:i+cols] for i in range(0,len(I),cols)];O=Image.new('RGB',(sum(i.width+8 for i in R[0]),sum(max(i.height for i in r)+4 for r in R)));y=0
for r in R:
    x=0
    for i in r:O.paste(i,(x,y));x+=i.width+8
    y+=max(i.height for i in r)+4
O.save(o);print(O.size)
