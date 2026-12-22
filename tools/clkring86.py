# Simulation of the 1986 GIME's crystal-clock divider and the ring that restarts it, from the gates read on the die.
# One step = one falling edge of the 28.6 MHz crystal clock CK (all these flip-flops change on it; see tffsim86.py).
#   F2 toggles every clock; F1 toggles while L=1; T (its output is NC; the text pixel enable C is the inverse) toggles when F1&F2;
#   N toggles when F1&F2&T;  NL=NAND(T,L);  L=NAND(NL,not s4);  delay line NL -> s1 (FF3) -> s2 (FF0) -> s3 (FF2) -> s4 (FF1)
# ASSUMED: the untraced second input of T's clock gate (wire B) is a crystal-rate clock. usage: clkring86.py
from itertools import product
def latch(T,s4,L):
    for _ in range(4): NL=1-(T&L); L=1-(NL&(1-s4))
    return L,NL
def step(s):
    F2,F1,T,N,L,a,b,c,d=s; _,NL=latch(T,d,L)
    n=(1-F2,F1^L,T^(F1&F2),N^(F1&F2&T),NL,a,b,c); L,_=latch(n[2],n[7],L)
    return (*n[:4],L,*n[4:])
def cycle(s):
    seen={};k=0
    while s not in seen: seen[s]=k;s=step(s);k+=1
    p=[s];q=step(s)
    while q!=s:p.append(q);q=step(q)
    return seen[s],p
if __name__=='__main__':
    loops={}
    for s in product((0,1),repeat=9):
        L,_=latch(s[2],s[8],s[4]); s=(*s[:4],L,*s[5:]); t,p=cycle(s); loops.setdefault(min(p),[p,0,0]); loops[min(p)][1]+=1; loops[min(p)][2]=max(loops[min(p)][2],t)
    for p,n,t in loops.values():
        print(f'repeats every {len(p)} clocks; reached from {n} of 512 start states, in at most {t} clocks')
        for i,name in enumerate(('F2','F1','T=NC','N','L','s1','s2','s3','s4')): print(f'  {name:4}',''.join(str(x[i]) for x in p[:64]))
    s=(0,)*9; L,_=latch(0,0,0); s=(0,0,0,0,L,0,0,0,0); o=[]
    for _ in range(60): o.append(s); s=step(s)
    print('from reset (all flip-flops 0):'); [print(f'  {n:4}',''.join(str(x[i]) for x in o)) for i,n in enumerate(('F2','F1','T=NC','N','L','s1','s2','s3','s4'))]
