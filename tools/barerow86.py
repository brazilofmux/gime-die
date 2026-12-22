# barerow86.py out.png col y0 y1 row [minscore [maxcopies]]: is a row of a cell a pin or only a crossing?
# Finds every copy of the stretch (transistor photo, ffind86.py) and shows the metal at the same row in each. A copy with
# NO metal-2 on the row proves there is no pin there: real pins keep a capped stub even when unused.
import sys,subprocess,numpy as np;from PIL import Image,ImageDraw
out,c,y0,y1,row=sys.argv[1],*map(int,sys.argv[2:6]);ms=float(sys.argv[6]) if len(sys.argv)>6 else .65;mx=int(sys.argv[7]) if len(sys.argv)>7 else 16
C=[24802,23907,23013,22081,21099,20062,19050,17907,16784,15193,14031,12943,11813,10478,9368,8145,7044,5897,4972,3979]
g=np.load('tiles86/g2.npy',mmap_mode='r');I=[]
r=[l.split() for l in subprocess.run([sys.executable,'-I','tools/ffind86.py',str(c),str(y0),str(y1),'60'],capture_output=True,text=True).stdout.splitlines()]
r=[(float(a[0]),*map(int,a[1:5])) for a in r if len(a)==5 and a[1].isdigit()]
for s,k,a,b,f in [q for q in r if q[0]>=ms][:mx]:
    y=a+(row-y0) if not f else b-(row-y0);x=C[k];p=np.asarray(g[(y-90)//2:(y+90)//2,(x-240)//2:(x+240)//2])
    if f:p=p[::-1]
    p=p.astype(float);lo,hi=np.percentile(p,[1,99]);p=((p-lo)/(hi-lo)).clip(0,1)**.6*255
    m=Image.fromarray(p.astype('uint8')).convert('RGB').resize((480,360),3);d=ImageDraw.Draw(m)
    d.text((4,2),f'c{k} {y} f{f} {s:.2f}',fill=(255,255,0),stroke_width=2,stroke_fill=(0,0,0),font_size=18);d.line([(0,180),(12,180)],fill=(255,0,0),width=3);d.line([(468,180),(480,180)],fill=(255,0,0),width=3);I.append(m)
    print(s,k,y,f)
O=Image.new('RGB',(4*486,-(-len(I)//4)*366),(0,0,160))
for i,m in enumerate(I):O.paste(m,(i%4*486,i//4*366))
O.save(out);print(len(I),'copies',O.size)
