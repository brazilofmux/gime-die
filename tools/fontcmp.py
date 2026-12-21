import re,sys
src=open(sys.argv[1]).read()
body=src[src.index('cc3Fontdata8x12'):]; body=body[:body.index('};')]
body=re.sub(r'/\*.*?\*/','',body,flags=re.S); body=re.sub(r'//.*','',body)
v=[int(x,16) for x in re.findall(r'0x[0-9A-Fa-f]{2}',body)]
nch=len(v)//12; print('vcc chars',nch)
rom=open(sys.argv[2],'rb').read()
R=[tuple(rom[c*8:c*8+8]) for c in range(128)]
V=[tuple(((v[c*12+r]>>2)&0x1f) for r in range(8)) for c in range(nch)]
extra=[c for c in range(nch) if any(v[c*12+r] for r in range(8,12)) or any(v[c*12+r]&0x83 for r in range(12))]
print('vcc chars using rows 8-11 or columns outside the 5:',extra)
same=[c for c in range(min(128,nch)) if R[c]==V[c]]; print('identical at same index:',len(same))
def show(t): return [''.join('#' if b>>(4-i)&1 else '.' for i in range(5)) for b in t]
for c in range(min(128,nch)):
    if R[c]!=V[c]:
        alt=[k for k in range(nch) if V[k]==R[c]]
        print(f'char {c} (0x{c:02x}) differs; rom matches vcc index {alt}')
        for a,b in zip(show(R[c]),show(V[c])): print('   rom',a,'  vcc',b)
