# 1986, first picture line: does the start address load let go before or after the row step arrives? Both start from the strobe V 7307 = V 17501.
# Lengths are metal px along the routes in NOTES (1 px is about 0.24 um: 6 mm die, some 25,000 px). Widths read from the transistor photo.
# Delay of a stage = load / driver width. Load = wire + gates; what one gate counts for in px of wire is swept, so no process value is needed.
from math import inf
def route(*p):                                            # corners x, y, x, y ... of a wire that runs in H and V pieces, main route only
    return sum(abs(a - b) for a, b in zip(p, p[2:]))
border = route(18177,9550, 18177,20439, 16597,20439, 16597,21203, 14245,21203, 14245,19600, 13674,19600, 13674,16456, 12408,16456, 12408,17186, 11530,17186,
               11530,17045, 10178,17045, 10178,14202, 7589,14202, 7589,13748, 5330,13748, 5330,15874, 4618,15874, 4618,10900)
strobe = route(7307,10265, 7307,10650, 10221,10650, 10221,10306, 12457,10306, 12457,10240, 13303,10240, 13303,9651, 14239,9651, 14239,10767, 15477,10767, 15477,14338, 17501,14338, 17501,9480)
# (wire px, gates driven, driver width as one N transistor in px: P counted at 0.4 of its width, series divided)
LOAD = [(border, 32, 70 / 2),                             # latch output falls through two N in series, 70 wide. Two gates in each of the 16 stages; branches and other users left out
        (1000, 2, 44)]                                    # the set or clear gate of a stage
STEP = [(0, 3, 30)] * 4 + [                               # flip-flop 16 9433 inside: two clock inverters, slave, output (generous: small drivers)
        (3782, 3, 44), (2589 + 7005, 6, 47),              # step V 6463; its inverse V 5224 = V 4527 (six clock gates)
        (2716, 2, 44),                                    # the longest stage clock, A4
        (0, 3, 30), (0, 3, 30)]                           # the stage's own clock inverter and first latch
if __name__ == '__main__':
    print(f'border wire, main route only: {border} px; step, all wires: {sum(w for w, _, _ in STEP)} px; strobe out to the latch: {strobe} px, one wire, same for both')
    for g in (0, 50, 100, 200, 400, 800):
        t = lambda P: sum((w + g * (n + 1)) / d for w, n, d in P)      # + 1 gate: the driver's own drains
        print(f'  one gate = {g:3d} px of wire: load {t(LOAD):6.0f}, step {t(STEP):6.0f}, ratio {t(LOAD) / t(STEP):.2f}')
