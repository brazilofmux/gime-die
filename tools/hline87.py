# 1987 scan line: try every combination of the points that are inferred and not read, compare with Luc Dion's measurements.
# Read: gates 113 (h6 h5 h4 h0), 101 (h6 h5 NOTh4 NOTh3 h2 NOTh1 h0), 8 (NOTh6 NOTh5 NOTh4 h3); h0-h2 synchronous, h3-h6 ripple;
#       end-of-line flip-flop clears h1-h6 (not h0) from the strobe of one count to the strobe of the next.
# Not read, varied: sense of h0, h1, h2 at the gates; value the clear forces on h1, h2; whether it acts at once or on the
#       next count edge; the h2 edge that clocks h3; set or clear of the sync latch seen one count late.
# Wanted: line 114 counts, picture end to sync start 12, sync 9.
# CORRECTED 2026-12-23: the end gates' lowest input is h0 (joined at (17097,7086)), not h1; before that this gave sync 8.
import itertools
def run(inv,force,sync,edge,late):
    r=[0,0,0]; hi=0; clr=False; ev=[]; q=0; pend=None
    d=lambda: [b^i for b,i in zip(r,inv)]
    for t in range(700):
        old=r[2]
        # count edge
        c0=r[0]; c1=r[0]&r[1]
        r[2]^=c1; r[1]^=c0; r[0]^=1
        if clr: r[1]=r[2]=force
        if clr: hi=0
        elif (r[2]!=old) and r[2]==edge: hi=(hi+1)&15
        a=d(); gend=(hi>>1)==7 and a[0]; gpic=(hi>>1)==6 and not hi&1 and a[2] and not a[1] and a[0]; g8=hi==1
        # strobe, middle of the count
        if gpic: ev.append(('pic',t))
        if gend: ev.append(('set',t))
        if g8: ev.append(('clr',t))
        n=bool(gend)
        if n:
            hi=0
            if not sync:
                r[1]=r[2]=force
        clr=n
    return ev
def measure(ev,late):
    s=[t for k,t in ev if k=='set']; s=[t for i,t in enumerate(s) if i==0 or t-s[i-1]>1]
    if len(s)<4: return None
    a,b=s[-3],s[-2]; line=b-a
    c=[t for k,t in ev if k=='clr' and a<t<b]; p=[t for k,t in ev if k=='pic' and a<t<b]
    if not c or not p: return None
    return line,b+late[0]-p[0],c[0]+late[1]-a-late[0]
hits=[]
for inv in itertools.product((0,1),repeat=3):
  for force in (0,1):
    for sync in (0,1):
      for edge in (0,1):
        ev=run(inv,force,sync,edge,None)
        for late in ((0,0),(0,1),(1,0)):
            m=measure(ev,late)
            if m==(114,12,9): hits.append((inv,force,sync,edge,late))
            if inv==(0,0,0) and force==0 and edge==0 and late==(0,0): print('as read, clear',('at once','at the next edge')[sync],': line, picture end to sync, sync =',m)
print('combinations tried',8*2*2*2*3,' that give 114, 12, 9:',len(hits))
for h in hits: print('  inverted h0 h1 h2 %s, clear forces %d, clear on edge %d, h3 clocked when h2 becomes %d, set/clear late %s'%h)
