# Annotated map of the 1986 GIME die (metal image orientation), with pad -> pin labels and the main blocks.
import json, sys, os, numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from padmap86 import pin_of_pad, PINS, KIND
from PIL import Image, ImageDraw, ImageFont
S=sys.argv[1]
s=np.load(S+'/met6.npy'); P=json.load(open(os.path.join(os.path.dirname(__file__),'pads86_scaled6.json')))
k=2.5; im=Image.fromarray(s).resize((int(s.shape[1]/k),int(s.shape[0]/k)),Image.LANCZOS).convert('RGB')
pad=260; big=Image.new('RGB',(im.width+2*pad,im.height+2*pad),(255,255,255)); big.paste(im,(pad,pad)); d=ImageDraw.Draw(big)
try: f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',22); fb=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',30)
except Exception: f=fb=ImageFont.load_default()
col={'input':(0,90,200),'output':(200,60,0),'bidir':(130,0,160),'power':(0,140,0),'analog':(200,0,120),'osc':(120,90,0)}
for p,(side,x,y) in enumerate(P):
    pin=pin_of_pad(p); name=PINS[pin]; c=col[KIND[pin]]
    X=x/k+pad; Y=y/k+pad
    d.rectangle([X-22,Y-22,X+22,Y+22],outline=c,width=4)
    t=f'{name} ({pin})'; tw=d.textlength(t,font=f)
    if side=='T': tx,ty=X-tw/2,Y-22-150; img=Image.new('RGBA',(int(tw)+4,26),(255,255,255,0)); ImageDraw.Draw(img).text((2,0),t,font=f,fill=c); big.paste(img.rotate(90,expand=True),(int(X-13),int(pad-10-tw)),img.rotate(90,expand=True))
    elif side=='B': img=Image.new('RGBA',(int(tw)+4,26),(255,255,255,0)); ImageDraw.Draw(img).text((2,0),t,font=f,fill=c); r=img.rotate(90,expand=True); big.paste(r,(int(X-13),int(big.height-pad+10)),r)
    elif side=='L': d.text((pad-10-tw,Y-12),t,font=f,fill=c)
    else: d.text((big.width-pad+10,Y-12),t,font=f,fill=c)
def box(x0,y0,x1,y1,label,c=(255,40,40)):
    X0,Y0,X1,Y1=[v/6/k+pad for v in (x0,y0,x1,y1)]; d.rectangle([X0,Y0,X1,Y1],outline=c,width=5); d.multiline_text((X0+8,Y1+6) if c==(255,40,40) else (X0+8,Y0+6),label,font=fb,fill=c,stroke_width=3,stroke_fill=(0,0,0))
# blocks, in full-resolution metal coordinates (metal = acid1 rotated 180 degrees)
W,H=28708,24298
def from_acid1(x0,y0,x1,y1): return (W-x1,H-y1,W-x0,H-y0)
box(19760,3150,25100,8450,'font ROM 64x80')
box(16400,3100,19600,8500,'SRAM 2x16x6')
box(3600,3300,16300,22100,'standard-cell logic: 11 cols',(255,200,0))
box(16300,9300,25400,22100,'standard-cell logic: 9 cols',(255,200,0))
y=big.height-60
for kname,c in col.items(): d.text((pad+20+list(col).index(kname)*170,30),kname,font=fb,fill=c)
big.save(sys.argv[2]); print(big.size)
