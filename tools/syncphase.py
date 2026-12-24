# When horizontal sync leaves the chip, for each dot rate. Both chips: the sync latch, then two flip-flops on the dot clock.
# Unit: crystal clocks (28.6 MHz). 16 = one count of the line counter, 2 = one dot of 69.8 ns. NOTES.md: "THE SYNC PIN IS TWO DOT CLOCKS LATE".
# The divider f2, f1, t, n1 is a binary number, 0 when the line counter steps. The latch opens while n1 = 1 (from 8).
# Dot clock high = f2 and gate (verilog/gime_dotclock.v), so it rises at:
RATES = {'14.3 MHz': lambda s: s & 1, '7.16': lambda s: s & 3 == 3, '3.58': lambda s: s & 7 == 7, '1.79': lambda s: s & 15 == 7}

def pin(rate, opens=8):
    """Crystal clocks from the start of the sync count to the second dot clock after the latch opens."""
    edges = [s for s in range(opens + 1, 64) if RATES[rate](s)]
    return edges[1]

if __name__ == '__main__':
    ref = pin('3.58')
    shift = {r: (pin(r) - ref) // 2 for r in RATES}
    # Daniel Spears, gime-data (CC BY-SA 4.0), 1987: /HS shift against 128-pixel graphics, in dots
    spears = {'14.3 MHz': -6, '7.16': -4, '3.58': 0, '1.79': 8}
    for r in RATES: print('%-9s pin at %2d of 16, shift %+d dots, measured %+d' % (r, pin(r), shift[r], spears[r]))
    assert shift == spears
    for o in range(0, 16, 4):                       # which quarter of the count opens the latch?
        ok = all((pin(r, o) - pin('3.58', o)) // 2 == spears[r] for r in RATES)
        print('latch opens at %2d: %s' % (o, 'fits' if ok else 'does not fit'))
    # Sync to vertical border, whole counts. 1986: sync 112, count 0 twice, strobe at 27 or 19. 1987: sync 113, E at 17 (one after its decode).
    # Luc Dion, gime-measurements (CC BY 4.0), section 3: 64 / 56 and 53 / 53, minus one constant.
    d86 = {'narrow': 114 - 112 + 27 - 0, 'wide': 114 - 112 + 19}
    d87 = 114 - 113 + 17
    for w, m in (('narrow', 64 - 53), ('wide', 56 - 53)):
        print('1986 minus 1987, %s: die %d, measured %d' % (w, d86[w] - d87, m)); assert d86[w] - d87 == m
