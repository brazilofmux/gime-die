# The 1986 timer as read from the die (gime_timer.v), one step per write or count-clock edge, run through the cases
# that Luc Dion measured on real chips (github.com/Frozenbeefpie/gime-measurements, section 1).
# Prints the first interrupt after each kind of write, in count clocks, for N = 6: 8 means N + 2, 7 means N + 1.
class T:
    def __init__(s,n=0): s.n=n; s.q=~n&4095; s.ev=1 if n==0 else 0
    def settle(s):
        if s.ev: s.q=~s.n&4095          # load held open: data latches seen straight through
    def w94(s,v): s.n=(s.n&255)|(v&15)<<8; s.q=~s.n&4095
    def w95(s,v): s.n=(s.n&0xf00)|v; s.settle()
    def edge(s):
        z=s.q==4095; old=s.ev
        if not old: s.q=(s.q+1)&4095    # an edge that finds load on is swallowed
        s.ev=int(z); s.settle(); return s.ev and not old
def first(t,lim=9000):
    for i in range(1,lim):
        if t.edge(): return i
    return None
N=6
t=T(0); t.w95(N); t.w94(0); print('stopped, FF95 then FF94:',first(t),'periods',first(t),first(t))
t=T(0); t.w95(N); t.edge(); t.w94(0); print('stopped, HS edge between:',first(t))
t=T(0); t.w94(0); t.w95(N); print('stopped, STD FF94:',first(t))
t=T(0); t.w95(N); print('stopped, FF95 alone:',first(t))
t=T(20); [t.edge() for _ in range(5)]; t.w95(N); t.w94(0); print('running, no reload pending, FF95 then FF94:',first(t))
t=T(3)
while not t.edge(): pass
t.w95(N); t.w94(0); print('running, reload pending:',first(t))
t=T(20); [t.edge() for _ in range(5)]; t.w95(0); t.w94(0); print('write 0 to running: event after edge',first(t),'then',first(t))
