# Simulation of the crystal-clock divider and the ring that restarts it, 1986 and 1987 (the same circuit on both).
# One step = HALF a 28.6 MHz crystal clock. Every flip-flop changes when CK falls. Between the first and the second flip-flop of
# the ring sit two latches: the first is open while CK is high, the second while CK is low, so together they add a whole clock.
#   (Until 2026-12-24 this file left them out. Their clock pins connect crosswise, see NOTES.md "LOAD PULSE AND DOT CLOCK, SOLVED".)
# Divider = a plain counter: F2 = CK/2, F1 = CK/4, T = CK/8, N = CK/16.  Start latch: NL=NAND(T,L);  L=NAND(NL,not s4)
#   delay line NL -> s1 (FF3) -> la -> lb -> s2 (FF0) -> s3 (FF2) -> s4 (FF1)
# LOAD PULSE = NOT s1 AND s2.  DOT CLOCK = F2 AND gate, gate = 1 / F1 / F1&T / F1&T&NOT N for 14.3 / 7.16 / 3.58 / 1.79 MHz.
# usage: clkring86.py
from itertools import product
NAMES=('F2','F1','T','N','L','s1','la','lb','s2','s3','s4')
def latch(T,s4,L):
    for _ in range(4): NL=1-(T&L); L=1-(NL&(1-s4))
    return L,NL
def fall(s):
    F2,F1,T,N,L,s1,la,lb,s2,s3,s4=s; _,NL=latch(T,s4,L)
    t=T^(F1&F2); L,_=latch(t,s3,L)
    return (1-F2,F1^F2,t,N^(F1&F2&T),L,NL,la,la,lb,s2,s3)     # CK low: second latch open, first one holds
def rise(s): return (*s[:6],s[5],*s[7:])                        # CK high: first latch open, second one holds
def step(s): return rise(fall(s))
def cycle(s):
    seen={};k=0
    while s not in seen: seen[s]=k;s=step(s);k+=1
    p=[s];q=step(s)
    while q!=s:p.append(q);q=step(q)
    return seen[s],p
def locked():
    """the 16 half-clock pairs after reset, starting at count 0 with N = 0: list of (after the fall, after the rise)"""
    s=(0,)*11; L,_=latch(0,0,0); s=(*s[:4],L,*s[5:])
    for _ in range(64): s=step(s)
    for _ in range(16):
        if s[:4]==(1,1,1,1): break
        s=step(s)
    else: raise SystemExit('the divider never reaches 15')
    o=[]
    for _ in range(16): a=fall(s); s=rise(a); o.append((a,s))
    return o
if __name__=='__main__':
    loops={}
    for s in product((0,1),repeat=11):
        L,_=latch(s[2],s[10],s[4]); s=(*s[:4],L,*s[5:]); t,p=cycle(s); e=loops.setdefault(min(p),[p,0,0]); e[1]+=1; e[2]=max(e[2],t)
    for p,n,t in loops.values():
        print(f'repeats every {len(p)} clocks; reached from {n} of 2048 start states, in at most {t} clocks')
        for i,name in enumerate(NAMES): print(f'  {name:4}',''.join(str(x[i]) for x in p))
    o=locked(); print('after reset, half clocks, counts 0-15 of crystal/16:'); print('  count',''.join(f'{i%8} ' for i in range(16)))
    for i,name in enumerate(NAMES): print(f'  {name:5}',''.join(str(a[i])+str(b[i]) for a,b in o))
    P=[[(1-x[5])&x[8] for x in ab] for ab in o]; print('  PULSE',''.join(str(x) for ab in P for x in ab))
    for r,g in (('14.3',lambda x:1),('7.16',lambda x:x[1]),('3.58',lambda x:x[1]&x[2]),('1.79',lambda x:x[1]&x[2]&(1-x[3]))):
        D=[x[0]&g(x) for ab in o for x in ab]; Q=[x for ab in P for x in ab]
        rises=[i//2 for i in range(32) if D[i] and not D[i-1]]; inside=[c for c in rises if Q[2*c] and Q[2*c-1]]
        print(f'  {r:5}',''.join(map(str,D)),' dot clock rises in counts',rises,'; with the pulse already up in',inside)
