# Build rom/gime86raw.bin from the extracted scores, decode with Sean Riddle's mapping, compare to 1987 and VCC.
import sys, numpy as np, re
S=sys.argv[1]
ZL=np.load(S+'/Z86L.npy'); ZR=np.load(S+'/Z86R.npy')
Z=np.hstack([ZL,ZR]); sd=np.std(Z)
B=(Z>0).astype(np.uint8); B[:,48:][1::2]^=1          # R-up polarity flips (alignment result)
Zs=Z.copy(); Zs[:,48:][1::2]*=-1
conf=np.abs(Zs)/np.std(Zs)
open('rom/gime86raw.bin','wb').write(np.packbits(B.reshape(-1)).tobytes())
sub=[(0,4),(15,11),(1,2),(14,13),(6,3),(9,12),(7,5),(8,10)]
def cell(ch,r,c):
    s=sub[r][ch%2]; off=15-s if c in(1,3) else s
    b=(ch//2)*80+c*16+off; return b//80,b%80
def font(M):
    F=np.zeros((128,8),np.uint8)
    for ch in range(128):
        for r in range(8):
            v=0
            for c in range(5):
                R,C=cell(ch,r,c); v=v*2+int(M[R,C])
            F[ch,r]=v
    return F
F86=font(B); open('rom/gime86charset.bin','wb').write(F86.tobytes())
raw87=np.unpackbits(np.frombuffer(open('rom/gimeraw.bin','rb').read(),np.uint8)).reshape(64,80)
F87=np.frombuffer(open('rom/gimecharset.bin','rb').read(),np.uint8).reshape(128,8)
s=open(sys.argv[2]).read(); b=s[s.index('cc3Fontdata8x12'):]; b=b[:b.index('};')]
b=re.sub(r'/\*.*?\*/','',b,flags=re.S); b=re.sub(r'//.*','',b)
v=[int(x,16) for x in re.findall(r'0x[0-9A-Fa-f]{2}',b)]
FV=np.array([[(v[c*12+r]>>2)&31 for r in range(8)] for c in range(128)])
show=lambda x:''.join('#' if x>>(4-i)&1 else '.' for i in range(5))
diff=[c for c in range(128) if (F86[c]!=F87[c]).any()]
print('raw bits differing 86 vs 87:',int((B!=raw87).sum()),' glyphs differing:',len(diff))
print('86 vs VCC differing glyphs:',[hex(c) for c in range(128) if (F86[c]!=FV[c]).any()])
print('lowest-confidence cells (|z|/sd):',np.sort(conf.ravel())[:10].round(2))
for c in diff:
    lowc=min(conf[cell(c,r,k)] for r in range(8) for k in range(5) if F86[c,r]>>(4-k)&1 != F87[c,r]>>(4-k)&1)
    print(f'char {c:#04x}  (min confidence of differing pixels {lowc:.2f})   86 | 87 | VCC')
    for r in range(8): print('   ',show(F86[c,r]),' ',show(F87[c,r]),' ',show(FV[c,r]))
