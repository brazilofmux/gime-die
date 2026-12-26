# The blocks of the 1986 netlist as ONE circuit (twenty-two now): clock86 (divider, ring, resets, strobe), hcount86, hline86, vcount86, row86 (row counter, row step), dot86 (mode gates, dot clock), vlow86 and vhigh86 (video address: row start A3-A18, FF9F counter, adder, refresh), regsel86 and regs86 (registers with their decoders), ram86 (RAM address pins, RAS, CAS, write enables, address pin buffers), mmu86. Run from power-on, half a crystal clock at a time.
# Outside wires: the crystal, RESET, TEST and the processor (address, data, E, R/W). mmu86 = the memory mapper with "is it RAM"; its memory, 16 words of 6 bits, is not made of library cells and is a model here, written over the data bus. timer86 = the interval timer; irq86 = the interrupts; rgb86 = palette address, border colour, blanking and the way to the RGB pin drivers. The palette memory is a model like the mapper's. colour86 = the colour number of a dot. fetch86 = the slots that take screen memory, the two registers behind the RAM data pins, the load pulse, the character on the screen and its left / right half. The RAM on the board is a model: every byte a scrambled function of its address. font86 = from the screen byte to the dot: letter for the font ROM, inverse letters, text and graphics shift registers, underline, blink. The font ROM is a model of the same kind, so nothing on the way from the RAM to the RGB pins is random any more.
# video86 = composite video and the sync pins. bus86 = E and Q, when the chip answers a read, the byte from RAM for the processor, all switchable drivers of the inner data bus. select86 = ROM and device select to the pins S0-S2. In this run E at the registers still comes from the test, at fixed times; the chip's own E is looked at beside it.
# 1. every wire named in two blocks is the same metal, and no two different ones are; 2. simulation of 64 cases at once: all 16 settings x 4 random power-on states and moments of RESET, each with another text or graphics mode;
# 3. compared with what the chip's owners measured and what the hand-read model says. Broken copies must fail. The cell behaviours (flip-flops, ring latches, dec8) are those in NOTES.md.
# usage: check_joined86.py [show]
import contextlib, io, os, random, re, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
here = os.path.dirname(os.path.abspath(__file__)); BL = ('clock86', 'hcount86', 'hline86', 'vcount86', 'row86', 'dot86', 'vlow86', 'vhigh86', 'regsel86', 'regs86', 'ram86', 'mmu86', 'timer86', 'irq86', 'rgb86', 'colour86', 'fetch86', 'font86', 'video86', 'bus86', 'select86', 'rest86'); M = {}; show = sys.argv[1:] == ['show']
for b in BL:
    old, sys.argv = sys.argv, ['x', f'{here}/{b}.cells', f'{here}/{"chip86" if b in ("dot86", "vlow86", "vhigh86", "regsel86", "regs86", "ram86", "mmu86", "timer86", "irq86", "rgb86", "colour86", "fetch86", "font86", "video86", "bus86", "select86", "rest86") else b}_wires.csv']
    with contextlib.redirect_stdout(io.StringIO()): M[b] = runpy.run_path(here + '/../tools/extract86.py')
    sys.argv = old
key = lambda b, n: (b, M[b]['fd'](n)); seg = {}
for b in BL:
    for n, v in M[b]['SEG'].items(): seg.setdefault(key(b, n), set()).update(tuple(s) for s in v if s[2] - s[1] > 40)
seg[key('ram86', 'V7507')] -= {(17098.0, 7154.0, 7994.0, 'H')}              # a piece of the reset wire (NOTES.md) that the tracer has on NOT crystal/16
LINK = '''clock86 V22535 hline86 V22535 | clock86 V22837 hline86 V22837 | clock86 H14485_2 hline86 H14485 | clock86 V5324 hcount86 V5324 | clock86 V17515 vcount86 V17515 | clock86 V18674 vcount86 V18674
 clock86 V18816 vcount86 V18816 | hcount86 V7507 hline86 V7507 | hcount86 V4160 hline86 H13404 | hcount86 V6821 hline86 V8451b | hcount86 H17275_2 hline86 H17275_2 | hcount86 V6186 hline86 V6186
 hcount86 V5324 hline86 V5324 | hcount86 V5628 hline86 V5628 | hcount86 V5205 hline86 V5205 | hcount86 V6758 hline86 V6758 | hcount86 H18320 hline86 V17536 | hcount86 V9150 hline86 V9150
 hcount86 H16713 hline86 H16713 | hcount86 H16717 hline86 H16717
 clock86 V7307 row86 V7307 | hline86 V9596 row86 V9596 | vcount86 V18177 row86 V11530 | clock86 V15637 row86 V9021
 clock86 V23452 dot86 V23452 | clock86 V23692 dot86 V23692 | clock86 V24621 dot86 V24621 | clock86 V22535 dot86 V22535 | row86 V6725 dot86 V9206 | row86 V7569 dot86 V7569 | row86 V7311 dot86 V7311 | row86 V7464 dot86 V7464 | row86 V7860 dot86 V7860
 dot86 V11453 row86 V11453
 dot86 V6725 vhigh86 V11514 | dot86 V23413 vlow86 V23413 | dot86 V23530 vlow86 V23530 | dot86 V24638 vlow86 V24638 | dot86 V24638 vlow86 V23629 | dot86 V23501 vlow86 V23501 | dot86 V24243 vlow86 V24243 | dot86 V23740 vlow86 V24574 | dot86 V22551 vlow86 V24458
 clock86 V22645 vlow86 V22645 | clock86 V23238 vlow86 V23238 | clock86 V22732 vlow86 V22732_2 | clock86 V6323 vlow86 V4362 | row86 V6463 vlow86 V6463 | row86 V11530 vhigh86 V13681 | hline86 V6517 vhigh86 V6517
 vlow86 V5504 vhigh86 V5504 | vlow86 V4400 vhigh86 V4400 | vlow86 V4761 vhigh86 V5423
 clock86 V20591 regs86 V9021 | dot86 H10374_3 regs86 H10937 | dot86 H11456 regs86 H11456 | dot86 V13156 regs86 V9206 | dot86 V7860 regsel86 V7860 | dot86 V7885 regsel86 V7885
 dot86 V7888 regs86 V7888 | dot86 V8634 regs86 V8634 | dot86 V9081 regs86 V9081 | dot86 V9767 regs86 V9767 | dot86 V9950 regs86 V9950 | regsel86 H4846 regs86 V3715
 regsel86 H9994 regs86 H9994 | regsel86 V10133 regs86 V10133 | regsel86 V10255 regs86 V10255 | regsel86 V10749 regs86 V10749 | regsel86 V10889 regs86 V10889 | regsel86 V11002 regs86 V11002
 regsel86 V11629 regs86 V11629 | regsel86 V12048 regs86 V12048 | regsel86 V12135 regs86 V12135 | regsel86 V13252 regs86 V13252 | regsel86 V13352 regs86 V13352 | regsel86 V13449 regs86 V13449
 regsel86 V13483 regs86 V13483 | regsel86 V14447 regs86 V14447 | regsel86 V14507 regs86 V14507 | regsel86 V3749 regs86 V3749 | regsel86 V5590 regs86 V5590 | regsel86 V5620 regs86 V5620
 regsel86 V5677 regs86 V5677 | regsel86 V6556 regs86 V5646 | regsel86 V7348 regs86 V7348 | regsel86 V8767 regs86 V8767 | regsel86 V8894 regs86 V8894 | regsel86 V8922 regs86 V8922
 regsel86 V9021 regs86 V9021 | regsel86 V9146 regs86 V9146 | regsel86 V9176 regs86 V9176 | regsel86 V9889 regs86 V9889 | row86 H5061 regs86 H5061 | row86 H5549_2 regs86 H5549_2
 row86 V7339 regsel86 V7339 | row86 V3811 regs86 V3811 | row86 V4186 regs86 V4186 | row86 V4479 regs86 V4479 | row86 V4730 regs86 V4730 | row86 V9021 regs86 V9021
 row86 V9021 regsel86 V9021 | row86 V6725 regs86 V9206 | row86 V7250 regs86 H7265 | row86 V7860 regsel86 V7860 | row86 V9112 regsel86 V9112 | vcount86 H14768 regs86 H14768
 vcount86 V18674 regs86 V9021 | vcount86 V20404 regs86 V20404 | vhigh86 H14169_4 regs86 H14169_4 | vhigh86 H15338_2 regsel86 H15338_2 | vhigh86 H16593 regs86 H16593 | vhigh86 H17850 regs86 H17850
 vhigh86 H18465_2 regsel86 H18465_2 | vhigh86 V11254 regsel86 V11254 | vhigh86 V12140 regs86 V12140 | vhigh86 V12443 regs86 V12443 | vhigh86 V12616 regs86 V12616 | vhigh86 V12673 regsel86 V12673
 vhigh86 V13813_2 regs86 V13813_2 | vhigh86 V13822_2 regs86 V13822_2 | vhigh86 V13844_2 regs86 V13844_2 | vhigh86 V9713 regsel86 V9713 | vhigh86 V9965 regsel86 V9965 | vlow86 H16679_3 regs86 H16679_3
 vlow86 H18001_2 regs86 H18001_2 | vlow86 H18948 regs86 H18948 | vlow86 H6734 regs86 H6734 | vlow86 H7017 regs86 H7017 | vlow86 V5260 regs86 V5260 | vlow86 V5300 regs86 V5300
 vlow86 V5319 regs86 V5319 | vlow86 V5437 regs86 V5437 | vlow86 V5487 regs86 V5487 | vlow86 V5527_2 regs86 V5527_2 | vlow86 V5631 regs86 V5631 | vlow86 V5659 regs86 V5659
 vlow86 V5697 regs86 V5697 | vlow86 V5715 regs86 V5715
 clock86 V24682 ram86 V24682 | clock86 V21354 ram86 V21354 | clock86 V21919 ram86 V21919 | clock86 V23210 ram86 V23210 | clock86 V23244 ram86 V23244 | clock86 V23325 ram86 V23325
 clock86 V23752 ram86 V23752_2 | hcount86 V7507 ram86 V7507 | hline86 V7507 ram86 V7507 | regsel86 V5381 ram86 V5381 | regsel86 V5183 ram86 V5183 | regsel86 V5478 ram86 V5478
 regsel86 V6360 ram86 V6360 | regsel86 V6842 ram86 V6842 | regsel86 V6874 ram86 V6874 | regsel86 V7925 ram86 V7925 | vhigh86 H18950_3 ram86 H18950_3 | vhigh86 V6677 ram86 V6677
 vhigh86 V6794 ram86 V6794 | vhigh86 V8393 ram86 V8393 | vhigh86 V8778 ram86 V8778 | vlow86 V22673 ram86 V22673 | vlow86 V5268 ram86 V5268
 ram86 V8811 mmu86 V8811 | ram86 V8840 mmu86 V8840 | ram86 V8867 mmu86 V8867 | ram86 V9056 mmu86 V9056 | ram86 H20844 mmu86 V14627 | ram86 V14220 mmu86 V14220
 ram86 V14408 mmu86 V14408 | ram86 V14919 mmu86 V9742 | ram86 V6209 mmu86 V8740 | ram86 V8416 mmu86 H21567_2 | ram86 V8927 mmu86 V8927 | ram86 V9182 mmu86 V9182
 regs86 H11216 mmu86 H11216 | regs86 V6754 mmu86 V6754 | regsel86 V10729 mmu86 V10729 | regsel86 V10919 mmu86 V10919 | regsel86 V11339 mmu86 V11339 | regsel86 V11407 mmu86 V9902
 regsel86 V5381 mmu86 V14639
 clock86 V20591 timer86 V15637 | regs86 H13187 timer86 H13187 | regs86 V9021 timer86 V15637 | regs86 V10206 timer86 V10206 | regs86 V10319 timer86 V10319 | regs86 V10785 timer86 V10785
 regs86 V11622 timer86 H4965 | regs86 V11652 timer86 V11652 | regs86 V17323 timer86 V17323 | regs86 V18271 timer86 V18271 | regs86 V18456 timer86 V18456 | regs86 V7255 timer86 V7255
 regs86 V7927 timer86 V7927 | regs86 V7955 timer86 V7955 | regs86 V8981 timer86 V8981 | regsel86 V10284 timer86 V10878 | row86 V9021 timer86 V15637 | row86 V9888 timer86 H10446
 clock86 V20591 irq86 V15637 | dot86 V11453 irq86 V11453 | mmu86 V14790 irq86 V14790 | mmu86 V5508 irq86 V7680 | ram86 V5411 irq86 V5411
 ram86 V5183 irq86 V5183 | ram86 V5381 irq86 V5381 | ram86 V6360 irq86 V6360 | regs86 V9021 irq86 V15637 | regs86 H15931 irq86 H15931 | regs86 H16384 irq86 H16384
 regs86 H17715 irq86 H17715 | regs86 H17956_2 irq86 H17956_2 | regs86 H7579 irq86 H7579 | regs86 V10670 irq86 V10670 | regs86 V14602 irq86 V14602 | regs86 V7437 irq86 V7437
 regsel86 H12325 irq86 H12325 | regsel86 V5381 irq86 V5381 | regsel86 V5183 irq86 V5183 | regsel86 V6360 irq86 V6360 | regsel86 V6765 irq86 V6765 | regsel86 V7680 irq86 V7680
 regsel86 V8785 irq86 V8785 | row86 V11453 irq86 V11453 | row86 V11530 irq86 V13681 | row86 V9021 irq86 V15637 | timer86 V12175 irq86 V12175 | timer86 V15637 irq86 V15637
 vhigh86 V11530 irq86 V13681
 clock86 V20591 rgb86 V15637 | regs86 V9021 rgb86 V13668 | regs86 V9021 rgb86 V15637 | dot86 V11453 rgb86 V13804 | dot86 V13156 rgb86 V11514 | vhigh86 V11514 rgb86 V11514 | hcount86 V6186 rgb86 V11310 | hline86 V6186 rgb86 V11310
 irq86 V11469 rgb86 V11469 | row86 V11530 rgb86 V11530 | mmu86 V11065 rgb86 V11065 | regs86 H13972 rgb86 H13972 | regs86 V12025 rgb86 V12025 | regs86 V12085 rgb86 V12085 | regs86 V12112 rgb86 V12112 | regs86 V12146 rgb86 V12146
 regs86 V12785 rgb86 V12785 | regs86 V8634 rgb86 V8634 | regs86 V9081 rgb86 V9081 | regs86 V9589 rgb86 V9589 | regs86 V9767 rgb86 V9767 | regsel86 H11461 rgb86 V15452 | regsel86 V11225 rgb86 V11225 | regsel86 V11339 rgb86 H19114 | regsel86 V17125 rgb86 V17125
 clock86 V20591 colour86 V18674 | vcount86 V18674 colour86 V18674 | regs86 V9021 colour86 V18674 | dot86 V11453 colour86 V18616 | dot86 V21875 colour86 V20371 | dot86 V22551 colour86 V22551 | dot86 V23376 colour86 V23376 | dot86 V14286 colour86 V14286 | vlow86 V23501 colour86 V14286
 regs86 V16414 colour86 V21551 | regs86 V9589 colour86 V9589 | rgb86 V9589 colour86 V9589 | rgb86 H14758 colour86 H14758 | rgb86 H18663 colour86 H18663 | row86 V6665 colour86 V6665 | row86 H8554_2 colour86 H8554_2
 clock86 V24682 fetch86 V24682 | clock86 H13444 fetch86 H13444 | clock86 V24124 fetch86 V24124 | clock86 V20591 fetch86 V20591 | clock86 V21354 fetch86 V21354 | clock86 V22490 fetch86 V22490 | clock86 V22535 fetch86 V22535 | clock86 V22583 fetch86 V22583 | clock86 V22645 fetch86 V22645
 clock86 V23204 fetch86 V23204 | clock86 V23210 fetch86 V23210 | clock86 V23325 fetch86 V23325 | clock86 V23665 fetch86 V23665 | clock86 V24219 fetch86 V24219 | clock86 V23752 fetch86 V23752_2 | colour86 V18616 fetch86 V18616 | colour86 V17213 fetch86 V17213 | colour86 V17386 fetch86 V17386
 colour86 H18393 fetch86 H18393 | colour86 V18674 fetch86 V20591 | colour86 H19149 fetch86 V18755 | colour86 V21905 fetch86 V21905 | colour86 V16000 fetch86 V18146 | colour86 H21192 fetch86 H21192 | colour86 V14286 fetch86 V23501 | colour86 V23285 fetch86 V23285 | colour86 V22551 fetch86 V22551 | colour86 V22340 fetch86 V22340
 dot86 V11453 fetch86 V18616 | dot86 V21316 fetch86 V23713 | dot86 V22535 fetch86 V22535 | dot86 V22551 fetch86 V22551 | dot86 V23413 fetch86 V23413 | dot86 V14286 fetch86 V23501 | dot86 V23530 fetch86 V23530 | dot86 V24574 fetch86 V24574 | dot86 V24243 fetch86 V24243 | dot86 V21666 fetch86 V21666
 hline86 V22535 fetch86 V22535 | ram86 V21354 fetch86 V21354 | ram86 V23210 fetch86 V23210 | ram86 V23325 fetch86 V23325 | ram86 V23752_2 fetch86 V23752_2 | ram86 V24682 fetch86 V24682 | regs86 V9021 fetch86 V20591 | vcount86 V18674 fetch86 V20591 | vlow86 V22645 fetch86 V22645 | vlow86 V23231 fetch86 V23231
 vlow86 V23413 fetch86 V23413 | vlow86 V23501 fetch86 V23501 | vlow86 V23530 fetch86 V23530 | vlow86 V23568 fetch86 V23568 | vlow86 V23629 fetch86 V21666 | vlow86 V24243 fetch86 V24243 | vlow86 V24458 fetch86 V22551 | vlow86 V24574 fetch86 V24574 | vlow86 V24638 fetch86 V21666
 colour86 V17500 fetch86 V17500 | colour86 V16058 fetch86 V18824 | colour86 V14856_2 fetch86 V14856_2 | colour86 H15735_2 fetch86 H15735_2 | colour86 H18137 fetch86 H18137 | colour86 V17005 fetch86 V17005
 clock86 V20591 font86 V20591 | clock86 V22535 font86 V22535 | colour86 V20395 font86 V20395 | colour86 V17062 font86 V17062 | colour86 V18235 font86 V15877 | colour86 V18571 font86 V18571 | colour86 V20422 font86 V20422 | colour86 H20769_3 font86 H20769_3 | colour86 V14286 font86 V14286 | colour86 V19369 font86 V19369
 colour86 V22551 font86 V22551 | colour86 V16480 font86 V16480 | dot86 V11453 font86 V13804 | dot86 V21316 font86 V21316 | dot86 V22535 font86 V22535 | dot86 V22551 font86 V22551 | dot86 V23376 font86 V12749 | dot86 V23413 font86 V23413 | dot86 V14286 font86 V14286 | fetch86 H16366_2 font86 H16366_2
 fetch86 H16676 font86 H16676 | fetch86 V22558 font86 V22558 | fetch86 V20254 font86 V20254 | fetch86 V22535 font86 V22535 | fetch86 V20591 font86 V20591 | fetch86 H17862_2 font86 H17862_2 | fetch86 V23501 font86 V14286 | fetch86 V18755 font86 V18755 | fetch86 V23413 font86 V23413 | fetch86 V20268 font86 V21616
 fetch86 V20934 font86 V18701 | fetch86 V22318 font86 V22318 | fetch86 V19498 font86 V19498 | fetch86 H18464_2 font86 H18464_2 | fetch86 V22551 font86 V22551 | hline86 V22535 font86 V22535 | irq86 V15637 font86 V20591 | regs86 V9021 font86 V20591 | rgb86 V13804 font86 V13804 | rgb86 V15637 font86 V20591
 row86 V9021 font86 V20591 | timer86 V15637 font86 V20591 | vlow86 V23413 font86 V23413 | vlow86 V23501 font86 V14286
 hline86 V9931 video86 V9931 | regs86 V10316 video86 V10316 | rgb86 V14590 video86 V14590 | rgb86 V14784 video86 V14784 | rgb86 V14331 video86 V14331 | rgb86 V13844 video86 V13844 | rgb86 H8176 video86 H8176 | rgb86 V10229 video86 V10229 | rgb86 H7481 video86 H7481 | vcount86 V19349 video86 V19349
 clock86 H12394 bus86 H12394 | clock86 H14978 bus86 H14978 | clock86 V20591 bus86 V20591 | clock86 V21919 bus86 V21919 | clock86 V21590 bus86 V21590 | clock86 V23665 bus86 V22673 | clock86 V23692 bus86 V23692 | clock86 H14941 bus86 H14941 | clock86 V24621 bus86 V24621 | colour86 V18674 bus86 V20591 | dot86 V23692 bus86 V23692 | dot86 V24621 bus86 V24621
 fetch86 V20344 bus86 V20344 | fetch86 H17306 bus86 H17306 | fetch86 V20591 bus86 V20591 | fetch86 H18671 bus86 H18456 | fetch86 V20866 bus86 V20866 | fetch86 V23665 bus86 V22673 | font86 H10325 bus86 H10635 | font86 V20591 bus86 V20591 | font86 V16043 bus86 V16043 | font86 V16989 bus86 V16989 | font86 V17081 bus86 V17081 | irq86 H18166 bus86 H18166
 irq86 H4780_3 bus86 H4780_3 | irq86 H5024 bus86 H5024 | irq86 V10143 bus86 V10143 | irq86 V12640 bus86 V12640 | irq86 V12667 bus86 V12667 | irq86 V14315 bus86 V14315 | irq86 V14726 bus86 V14726 | irq86 V13519 bus86 V13519 | irq86 V6360 bus86 V6360 | irq86 V7680 bus86 V7680 | irq86 V8614 bus86 V8614 | mmu86 V11065 bus86 V9621
 mmu86 V7225 bus86 V7225 | ram86 H14384_2 bus86 H14384_2 | ram86 V21919 bus86 V21919 | ram86 V22673 bus86 V22673 | ram86 V5478 bus86 V5478 | ram86 V6360 bus86 V6360 | ram86 V7925 bus86 V7925 | regs86 V9021 bus86 V20591 | regs86 H4814 bus86 V19473 | regs86 H9782 bus86 H9782 | regs86 H9783_2 bus86 H9783_2 | regs86 V10252 bus86 V10252
 regs86 V4700 bus86 V4700 | regs86 V11578 bus86 V20876 | regs86 V10844 bus86 V10844 | regs86 V16278 bus86 V16278 | regs86 V16449 bus86 V4700 | regs86 V17729 bus86 V19473 | regs86 V18717 bus86 V20876 | regs86 V19843 bus86 V19843 | regs86 V20806 bus86 V20806 | regs86 V20876 bus86 V20876 | regs86 V6068 bus86 V16278 | regs86 V8570 bus86 V8570
 regsel86 V5478 bus86 V5478 | regsel86 V6360 bus86 V6360 | regsel86 V7680 bus86 V7680 | regsel86 V7925 bus86 V7925 | regsel86 V8617 bus86 V6360 | rgb86 V11065 bus86 V9621 | rgb86 V12720 bus86 V12720 | vcount86 V18674 bus86 V20591 | vlow86 V22673 bus86 V22673
 bus86 V6360 select86 V6360 | bus86 V7546 select86 V7546 | bus86 V7680 select86 V7680 | bus86 H16261 select86 H16261 | bus86 V7925 select86 V7925 | bus86 V5478 select86 V5478 | bus86 V7225 select86 V7225 | clock86 V6496 select86 V6496 | irq86 V6242 select86 V6242 | irq86 V6360 select86 V6360 | irq86 V7680 select86 V7680 | mmu86 V9087 select86 V9087
 mmu86 V14627 select86 H21113 | mmu86 H21567_2 select86 H21567_2 | mmu86 V8927 select86 H21218 | mmu86 V7225 select86 V7225 | mmu86 V5508 select86 V7680 | mmu86 V5532 select86 V6117 | mmu86 V8740 select86 V8740 | mmu86 V6637 select86 V6637 | mmu86 V6754 select86 V6754 | ram86 H20628 select86 H20628 | ram86 V5478 select86 V5478 | ram86 V6209 select86 V8740
 ram86 V6360 select86 V6360 | ram86 V6874 select86 V6874 | ram86 V7925 select86 V7925 | regs86 H13572_2 select86 H13572_2 | regs86 H20069_3 select86 H20069_3 | regs86 V6477 select86 V6477 | regs86 V6754 select86 V6754 | regs86 V6790 select86 V6790 | regsel86 V11225 select86 V11225 | regsel86 V5478 select86 V5478 | regsel86 V6360 select86 V6360 | regsel86 V6874 select86 V6874
 regsel86 V7680 select86 V7680 | regsel86 V7925 select86 V7925 | regsel86 V7950_2 select86 V6637 | rgb86 V11225 select86 V11225 | video86 V24648 select86 V8411 | video86 V15750 select86 V12075'''.replace('\n', '|')
# followed by eye, NOTES.md has the way of each: crystal/16; blanking; x5; border (the load); reset (two branches); scan line b0-b3; counter bits 3, 5, 6; row start A4-A8
EYE = '''clock86 V23665 vlow86 V22673 | hline86 V6517 vlow86 V21815 | hline86 V8451b vlow86 V4286 | row86 V11530 vlow86 W4492 | clock86 V18816 vlow86 V6206 | clock86 V18816 vhigh86 V14442
 vcount86 V20409 vhigh86 H15651 | vcount86 V19662 vhigh86 H13542_2 | vcount86 V19817 vhigh86 V11374 | vcount86 V19879 vhigh86 V12002
 vlow86 H7327 vhigh86 V10021 | vlow86 H7746_2 vhigh86 V10904 | vlow86 H7992_2 vhigh86 W9980
 vlow86 V4374 vhigh86 H15162 | vlow86 V4335 vhigh86 H3280_2 | vlow86 V4494 vhigh86 H12926 | vlow86 V4792 vhigh86 H12874 | vlow86 H12458 vhigh86 V10238
 regsel86 W12556 regs86 W12556 | regs86 H6882 vcount86 V20948 | regs86 V9767 row86 V7894 | regs86 W14861 dot86 V23413 | regs86 H12961 dot86 H12124 | regs86 H12686 dot86 V13197 | regs86 H12927 dot86 H12686_2 | regs86 W18693 hline86 H18329 | regs86 V16414 row86 V6725
 regs86 H17793 vlow86 H18176 | regs86 V5652 vlow86 H6244 | regs86 H6875 vlow86 H6804 | regs86 V6618 vlow86 V4713 | regs86 W15735 vlow86 W15733 | regs86 V11623_2 vhigh86 H18644 | regsel86 H18066 vhigh86 H18551_2
 regsel86 H14362 ram86 H14384_2 | ram86 V5381 ram86 V23576 | vlow86 H17725 ram86 V6123 | vhigh86 V8421_2 ram86 H16503 | vhigh86 V12373 ram86 H21470 | vhigh86 V10949 ram86 H18915_2 | vhigh86 V11133 ram86 V10257
 vhigh86 V9592 ram86 H17415 | vhigh86 H18601 ram86 V7803 | vhigh86 V7314 ram86 H16367_3 | vhigh86 H20596 ram86 V7891 | vhigh86 V12724 ram86 H19619_3 | vhigh86 H21516 ram86 H21273_3 | vhigh86 V13157 ram86 H21238
 regsel86 H19369_2 mmu86 V5442 | regsel86 V7950_2 mmu86 V6637 | regs86 H20910 mmu86 H20944 | mmu86 V5508 regsel86 V7680 | ram86 V5411 mmu86 V10919 | ram86 V6842 mmu86 V9902 | ram86 V6874 mmu86 V11339 | mmu86 H16880 ram86 W19715 | mmu86 W15935 ram86 H16052_2 | mmu86 H21101_2 ram86 H20628 | dot86 V20319 timer86 H10756
 hline86 H17275_2 irq86 V10994 | regs86 H6108 irq86 V9154 | regs86 H5894 irq86 H5687 | regs86 H3972 irq86 H3938 | regs86 V12060 irq86 H15580_2 | regs86 H16179 irq86 V12207 | regs86 W17608 irq86 W12759 | dot86 H14557_2 irq86 H15346 | regsel86 V7807 irq86 V7807 | regsel86 V7644 irq86 H11416_3
 regs86 V7888 rgb86 H7473 | vcount86 H8961 rgb86 V12695 | regsel86 V16206 rgb86 H17301 | regsel86 V16235 rgb86 H18768
 regs86 V9767 colour86 V17062 | regs86 H10937 colour86 V18571 | row86 W9316 colour86 H8958 | row86 V6353 colour86 H8980 | row86 H8799 colour86 H9132 | rgb86 H17196 colour86 V18539 | rgb86 V18384 colour86 H19813
 clock86 H13964 fetch86 H13928 | fetch86 H19931 colour86 V18357 | fetch86 H19690 colour86 H19510 | fetch86 H18381 colour86 H18207 | fetch86 V19521 colour86 H21558
 colour86 V21551 font86 H16084 | regs86 V9081 font86 H21679 | row86 H9325 font86 Wunder | timer86 V12175 font86 H12104 | row86 V6353 font86 V16314 | fetch86 V21758 font86 H16329 | fetch86 H19338 font86 H18317 | fetch86 V22666 font86 H17234 | fetch86 V21605 font86 H18280
 fetch86 V21311 font86 H16819_2 | fetch86 V21345 font86 H16780 | fetch86 V19866 font86 Wt2 | fetch86 V19861 font86 Wt5 | fetch86 H20908 font86 V18477 | fetch86 H20416 font86 H20757 | fetch86 V19521 font86 H21324 | rest86 Wnb7 font86 V22346 | rest86 Wb7 fetch86 Wa7 | fetch86 Wa7 font86 Wa7
 font86 H12758 colour86 V19594 | font86 V13701 colour86 V18324 | font86 V13801 colour86 V16387 | font86 H11080 colour86 V16512
 clock86 V22383 video86 H6473_2 | dot86 V20319 video86 V12662 | row86 V9888 video86 H15175 | regs86 H6115 video86 H6014
 irq86 W15017 bus86 V5201 | irq86 W5720 bus86 WI2 | irq86 W10110 bus86 H16477_2 | irq86 V13684 bus86 H16422 | fetch86 H19369 bus86 H19400 | fetch86 H20694_2 bus86 H20699 | fetch86 H19052 bus86 V20331 | fetch86 H20627 bus86 V21370 | mmu86 V14973 bus86 Wrwn2 | mmu86 H16880 bus86 H17455 | ram86 V23576 bus86 H14036
 regs86 H19822_2 select86 H20344_2 | regs86 H19752 select86 V6440 | regs86 H13572_2 select86 H13572_2 | ram86 V5183 select86 H16296 | video86 V19848 select86 Wc | regs86 H13294 select86 Wnd2
 rest86 Wck clock86 V22383 | rest86 Wck video86 H6473_2 | rest86 Wtest clock86 H9765 | rest86 Wtest clock86 V6496 | rest86 Wtest row86 H10510 | rest86 Wtest select86 H11180 | rest86 Wtest bus86 H11148 | rest86 Wrw ram86 V24166 | rest86 Wrw bus86 H9609 | rest86 Wrw select86 V7308_2 | rest86 Wrw regsel86 H12805_2 | rest86 Wrw mmu86 V11065 | rest86 Wrw irq86 V6242 | rest86 Wrst clock86 V20591 | rest86 Wrst bus86 H18352 | rest86 Wr0 fetch86 V22492 | rest86 Wr0 bus86 H19402 | rest86 Wr1 fetch86 V22825 | rest86 Wr1 bus86 H20209 | rest86 Wr2 fetch86 V21340 | rest86 Wr2 bus86 H18144 | rest86 Wr3 fetch86 H17171 | rest86 Wr3 bus86 H17306 | rest86 Wr4 fetch86 H18673 | rest86 Wr4 bus86 H18456_2 | rest86 Wr5 fetch86 H19198 | rest86 Wr5 bus86 H19231_2 | rest86 Wr6 fetch86 V22489 | rest86 Wr6 bus86 H18810 | rest86 Wr7 fetch86 H18812 | rest86 Wr7 bus86 V20344 | rest86 Wtestp clock86 H10233 | rest86 Wtestl row86 H10718 | rest86 Wna7 regsel86 H12775 | rest86 Wna5 irq86 V7807 | rest86 Wa7 ram86 V6360 | rest86 Wa5 ram86 V5478 | rest86 Wt timer86 H10756 | rest86 Wd3 bus86 H16506 | rest86 Winv font86 H20769_3 | rest86 Wclr clock86 V20591 | rest86 Wload fetch86 V19498
 regsel86 V16030 regsel86 V8363 | irq86 H11940_3 regsel86 V8363 | regsel86 H15179 regsel86 V7320 | regsel86 H15179 regsel86 H14869 | irq86 H12325 regsel86 V8585 | regsel86 V15559 regsel86 V8785 | regsel86 H10964 ram86 V5381 | regsel86 W15951 ram86 V5381 | regsel86 V17125 ram86 V5381 | regsel86 V16206 regsel86 V10919 | regsel86 V16235 regsel86 V11407'''.replace('\n', '|')
# V18177 = V11530 (border) by eye: row 20438 runs unbroken over column 7 from via (18172,20441) to via (17240,20438); each block's photos show one half of it
par = {}
def root(k):
    while par.get(k, k) != k: k = par[k]
    return k
for l in (LINK + '|' + EYE).split('|'):
    a, x, b, y = l.split(); p, q = key(a, x), key(b, y); assert seg.get(p, set()) & seg.get(q, set()) or l in EYE or (x, y) == ('V18177', 'V11530'), ('no common metal', l); par[root(p)] = root(q)
pins = {key(b, n) for b in BL for k, c, r, P in M[b]['P'] for n, v in P}
mix = [(p, q, sorted(seg[p] & seg[q])) for p in pins for q in pins if p[0] < q[0] and root(p) != root(q) and seg.get(p, set()) & seg.get(q, set())]; assert not mix, ('same metal, not joined', mix)
cells = [(k, b, c, r[0], [root(key(b, n)) for n, v in P]) for b in BL for k, c, r, P in M[b]['P']]
NO = M['clock86']['NO']; drv = [p for k, b, c, r, P in cells for p in (P[i] for i in NO(k))]; assert len(drv) == len(set(drv)), 'two drivers'
at = lambda b, n: root(key(b, n))
IN = {at('clock86', 'V22383'): 'ck', at('clock86', 'V20591'): 'rst', at('vhigh86', 'V4780'): '0', at('vhigh86', 'W17062'): '0'}
# the processor's side: address (some wires inverted), R/W, E, data. Which wire is which: regsel86 is proved against the addresses, regs86 against the data bus
ADR = {'V6842': 'ab[2]', 'V10919': 'ab[1]', 'V5183': 'ab[4]', 'H12805_2': 'rw', 'V7925': 'ab[6]', 'V11225': 'e', 'V11339': 'ab[3]', 'V17125': 'ab[0]', 'V8785': '~ab[3]', 'V7320': '~ab[1]', 'V8363': '~ab[0]', 'V5381': 'ab[0]', 'V8585': '~ab[2]', 'H10964': 'ab[0]', 'V16206': 'ab[1]', 'V16235': 'ab[2]',
       'H14869': '~ab[1]', 'W15951': 'ab[0]', 'V6874': 'ab[3]', 'V11407': 'ab[2]', 'V7807': '~ab[5]', 'V7680': 'ff', 'V6360': 'ab[7]', 'V5478': 'ab[5]', 'H12775': '~ab[7]', 'V8617': 'ab[7]'}
for n in 'V5381 V5183 V5478 V6360 V6842 V6874 V7925'.split(): del ADR[n]     # these come out of the address pins' buffers now
for n in 'V10919 V11339 V11407 V7680 V8617'.split(): del ADR[n]                # and these come by the mapper's block: A1, A3, A2, page FF; A7 by the block of the data bus
for n in 'V8785 V7320 V8363 V8585 H10964 H14869 W15951 V17125 V16206 V16235 V7807 H12775'.split(): del ADR[n]      # NOT A0-A3, A5, A7 and the far ends of A0-A2: followed to their drivers, see NOTES.md, the twenty-second block
IN |= {at('regsel86', n): f'({v})' for n, v in ADR.items()}
R86 = runpy.run_path(here + '/check_ram86.py', run_name='names')         # names of the pins A0-A15 and of the drivers of Z0-Z8
IN |= {at('ram86', n): f'ab[{i}]' for i, n in enumerate(R86['PAD'])} | {at('ram86', 'V24166'): 'rw', at('mmu86', 'V11065'): 'rw', at('mmu86', 'H12654'): 'e'}
MM = runpy.run_path(here + '/check_mmu86.py', run_name='names'); IN |= {at('mmu86', n): f'md[{i}]' for i, n in enumerate(MM['MEM'])} | {at('mmu86', n): '(~0ull)' for n in MM['TIE']}      # the memory itself (16 words of 6 bits) is a model here, its cells are not library cells
NUM = [at('mmu86', next(P[0][0] for k, c, q, P in M['mmu86']['P'] if (c, q[0]) == x)) for x in ((9, '12793'), (13, '12458'), (13, '16266'), (13, '11181'))]
IRQ = runpy.run_path(here + '/check_irq86.py', run_name='names'); IN |= {at('irq86', n): '(~0ull)' for n in IRQ['TIE'] if at('irq86', n) not in IN} | {at('irq86', n): f'il[{i}]' for i, n in enumerate(IRQ['PAD'])} | {at('irq86', 'V6242'): 'rw'}
RGB = runpy.run_path(here + '/check_rgb86.py', run_name='names'); IN |= {at('rgb86', n): f'pm[{i}]' for i, n in enumerate(RGB['MEM'])}      # the palette memory, a model too
FET = runpy.run_path(here + '/check_fetch86.py', run_name='names'); IN |= {at('fetch86', n): f'rb[{i & 7}]' for i, n in enumerate(FET['RAMD'])}      # RAM data D0-D7 at both screen registers
FON = runpy.run_path(here + '/check_font86.py', run_name='names'); IN |= {at('font86', n): f'fp[{i}]' for i, n in enumerate(FON['DOTS'])} | {at('font86', FON['TIE']): '0'} | {at('bus86', 'H11148'): 'test'}      # five dots of the font ROM; the tie to ground; the TEST pin
VID = [root(key('video86', n)) for n in ('H19254_2', 'V25058_2', 'H14029', 'V18504', 'V19743')]; IN[at('video86', 'Wtie')] = '(~0ull)'      # drivers of level wires a, b, c (inverted), HSYNC and VSYNC; the tied clear of the colour clock's latches: off
SCR = {i: at('fetch86', n) for i, n in enumerate(FET['OUTQ']['r'] + FET['OUTQ']['a'][:6])} | {19: at('fetch86', 'H19931')} | {i: at('font86', n) for i, n in zip((14, 15, 16, 17, 18, 20), ('H12758', 'V13701', 'V13801', 'H11080', 'V20422', 'H20769_3'))}; AT7 = [at('fetch86', q[0]) for q in FET['ATTR']]      # the character on the screen, its attributes; left half; graphics pixel 0-3, dot of the letter, inverse letter
BLK = at('font86', FON['BLINK']); FA = [at('fetch86', n) for n in FET['OUTQ']['t'][:5]] + [at('font86', n) for n in ('H17687', 'H14793')]      # address of the font ROM: the row, then letter bits 0-6 (this list)
rnd2 = random.Random(8); MASK = [rnd2.getrandbits(19) | 1 << b % 3 for b in range(8)]; PAIR = [rnd2.sample(range(19), 2) for b in range(8)]      # contents of the RAM: bit b of the byte at A = parity(A & MASK) ^ two address bits multiplied
FM = [rnd2.getrandbits(10) | 9 << b for b in range(5)]; FQ = [rnd2.sample(range(10), 2) for b in range(5)]      # contents of the font ROM, the same way: address = letter * 8 + row
PN = [at('rgb86', RGB['out'](c, q)[2:]) for c, q in ((8, 15243), (8, 17160), (7, 18627), (7, 19011), (11, 8599))]; RP = [at('rgb86', n) for n in (RGB['out'](c, q)[2:] if n is None else n for n, c, q in ((None, 3, 12251), (None, 5, 15631), (None, 5, 14270), (None, 5, 15387), (None, 10, 8043), (None, 4, 14553)))]
LB = [re.search(r'# (FF\w\w) D(.)', l).groups() for l in open(here + '/regs86.cells') if l.startswith('LAT')]; LT = [P for k, c, r, P in M['regs86']['P'] if k == 'LAT']
for (reg, b), P in zip(LB, LT):
    if reg != 'FF91' or b not in '12': assert IN.get(at('regs86', P[5][0]), f'bu[{b}]') == f'bu[{b}]', (reg, b, IN[at('regs86', P[5][0])]); IN[at('regs86', P[5][0])] = f'bu[{b}]'
for n, b in (('V11364', 1), ('V8922', 2)): assert IN[at('regs86', n)] == f'bu[{b}]'
BUS = runpy.run_path(here + '/check_bus86.py', run_name='names')['D']      # the inner data bus: eight wires with several switchable drivers each (kind TRI), the memories' (models) and the pin slice's (gime_cpuport.v). With none on, a wire keeps its level
for b, n in enumerate(BUS): assert IN.get(at('bus86', n), f'bu[{b}]') == f'bu[{b}]', (b, n); IN[at('bus86', n)] = f'bu[{b}]'
SPIN = lambda c, q: runpy.run_path(here + '/check_select86.py', run_name='names')['out'](c, q)[2:]
MODE = [dict(coco3=1, ag=0, v=0, lpr=c, f=f) for f in (0, 3, 15, 9) for c in range(8)] + [dict(coco3=0, ag=0, v=0, lpr=5, f=f) for f in (15, 0, 5, 12, 8, 11, 10, 3)] + [dict(coco3=0, ag=1, v=v, lpr=2, f=f) for f in (15, 0, 6) for v in range(8)]
def more(i, m):                                                        # FF99, FF98 bit 7 and the FF22 copy: every documented graphics mode, text of 32/40 and 64/80 columns with and without attributes, the CoCo 1/2 modes; px = dots per line as documented (1024 and 1280 are not: dots = 0, not judged)
    if m['coco3']:
        bp = i < 24; hr, cr = (i & 7, i >> 3) if bp else ((i & 1) << 2 | i & 2, i >> 2 & 1); px = (128, 160, 256, 320, 512, 640, 1024, 1280)[hr] >> cr if bp else 512 if hr & 4 else 256; gm = i * 5 & 7
    else:                                                              # FF99 bits 0, 1, 3 must not count here: they get any value
        bp, cr, hr = i & 1, i & 3, i >> 1 & 2; v0 = m['v'] & 1; gm = ((2, 4, 6, 7), (0, 1, 3, 5))[v0][i >> 1 & 3]; px = 256 if not m['ag'] or gm == 7 else 64 if gm == 0 else 128
    return m | dict(dots=0 if px > 640 else 912 if px >= 512 else 456 if px >= 256 else 228 if px >= 128 else 114, nag=1 - m['ag'], hr2=hr >> 2, hr1=hr >> 1 & 1, cr1=cr >> 1, ncr0=1 - (cr & 1), nbp=1 - bp, dag=m['ag'], dnag=1 - m['ag'], ngm2=1 - (gm >> 2), ngm1=1 - (gm >> 1 & 1), ngm0=1 - (gm & 1), nv0=1 - (m['v'] & 1), coco=1 - m['coco3'])
def video(i, m):                                                       # row length as documented (bytes, without the 5/4 of the wide rows), FF9D-FF9F and SAM F0-F6 at random
    q = random.Random(i); at, tx = 1 - m['ncr0'], m['nbp']; m['base'] = (32 << m['hr2'] << at if tx else 16 << (m['hr2'] << 1 | m['hr1'])) if m['coco3'] else 16 if m['ag'] and m['v'] & 1 else 32
    m |= dict(d=q.getrandbits(7), hven=int(q.random() < .2), e=q.getrandbits(8), g=q.getrandbits(8), sam=q.getrandbits(7))
    m['start'] = m['g'] >> 5 << 16 | (((m['g'] & 31) << 2 | m['e'] >> 6) if m['coco3'] else m['sam']) << 9 | (m['e'] & 63) << 3; return m
MODE = [video(i, more(i, m)) for i, m in enumerate(MODE)]
def PXL(l):                                                            # graphics: bits per pixel, half crystal clocks per pixel, pixels in a row; 0 = text, or 32, 40, 1024, 1280 pixels, for which the chip has no dot clock
    m = mode(l)
    if (m['nbp'] if m['coco3'] else m['nag']) or not m['dots']: return 0, 1, 0
    b = 1 << (m['cr1'] << 1 | 1 - m['ncr0']) if m['coco3'] else 1 + m['ngm0']; n = m['base'] * 8 // b; return (b, 2048 // n, n * (5 - NAR(l)) // 4) if n >= 64 else (0, 1, 0)
NAR = lambda lane: lane >> 3 & 1 | 1 - mode(lane)['coco3']                # HRES0 = 0, or an old mode
KEYS = ['coco3', 'nag', 'v0', 'v1', 'v2', 'lpr0', 'lpr1', 'lpr2', 'f0', 'f1', 'f2', 'f3', 'hr2', 'hr1', 'cr1', 'ncr0', 'nbp', 'dag', 'ngm2', 'ngm1', 'ngm0', 'coco', 'hven'] + [f'd{i}' for i in range(7)] + [f'e{i}' for i in range(8)] + [f'g{i}' for i in range(8)] + [f'sam{i}' for i in range(7)]
# what the program writes into each register: bit -> value; a bit not named here gets any value
REGS = {0x90: {7: 'coco'}, 0x91: {}, 0x92: {}, 0x93: {}, 0x94: {}, 0x95: {}, 0x98: {0: 'lpr0', 1: 'lpr1', 2: 'lpr2', 3: 'h50', 7: '~nbp'}, 0x99: {0: '~ncr0', 1: 'cr1', 2: '~narrow', 3: 'hr1', 4: 'hr2', 5: 'lpf0', 6: 'lpf1'}, 0x9A: {}, 0x9C: {i: f'f{i}' for i in range(4)},
        0x9D: {i: f'g{i}' for i in range(8)}, 0x9E: {i: f'e{i}' for i in range(8)}, 0x9F: {i: f'd{i}' for i in range(7)} | {7: 'hven'}, 0x22: {4: '~ngm0', 5: '~ngm1', 6: '~ngm2', 7: 'dag'}}
SAMB = ('v0', 'v1', 'v2') + tuple(f'sam{i}' for i in range(7)) + (None, None, 'sr1', None, None, 'sty'); rnd0 = random.Random(1990); VAL = {(r, b): rnd0.getrandbits(64) for r in REGS for b in range(8)}; VS = {k: rnd0.getrandbits(64) for k in ('sr1', 'sty')}
# the timer: the cases that count lines (FF91 D5 = 0) get 8 bits, or they would run too long; cases 5 and 6 get N = 0
for b in range(8): VAL[0x94, b] &= VAL[0x91, 5] if b < 4 else -1; VAL[0x94, b] &= ~96; VAL[0x95, b] &= ~96
TN = [sum((VAL[0x95, b] >> l & 1) << b for b in range(8)) | sum((VAL[0x94, b] >> l & 1) << b + 8 for b in range(4)) for l in range(64)]; TP = [(n + 2) * (16 if VAL[0x91, 5] >> l & 1 else 3648) for l, n in enumerate(TN)]      # N + 2 clocks of crystal/8 or of the line, in half crystal clocks; measured by Luc Dion on 1986 chips
val = lambda r, b: REGS[r].get(b) or f'{VAL[r, b]}ull'
PROG = [(0x20 + 2, None), (0x23, 4)] + [(r, 'v') for r in REGS if r != 0x22] + [(0x22, 'v')] + [(0xC0 + 2 * i, 's' + k) for i, k in enumerate(SAMB) if k] + [(0x23, 0), (0x22, None), (0x32, None), (0x33, 4), (0x9B, None), (0x96, None), (0x97, None), (0xA0, None), (0xB9, None), (0x80, None), (0x1F9C, None), (0x99, 'read')] + [(0xA0 + i, 'm') for i in range(16)] + [(0xA5, 'read')] + [(0xB0 + i, 'p') for i in range(16)] + [(0xB6, 'read'), (0x1FB3, None)]
rnd1 = random.Random(256); MX = [[rnd1.getrandbits(64) for b in range(8)] for i in range(16)]; PX = [[rnd1.getrandbits(64) for b in range(8)] for i in range(16)]     # what goes into the 16 mapper and the 16 palette registers
def bus():                                                             # one access = 64 half clocks, E high in the middle. The first write to FF22 comes before FF23 bit 2 is set, the last ones must change nothing
    o = []
    for i, (r, w) in enumerate(PROG):
        ad = 0xFF00 | r if r < 256 else r; x = [f'ab[{j}]={"~0ull" if ad >> j & 1 else "0"};' for j in range(16)] + ['rw=' + ('~0ull;' if w == 'read' else '0;')]
        if w == 'm': x += [f'db[{b}]={MX[r & 15][b]}ull;' for b in range(8)]
        elif w == 'p': x += [f'db[{b}]={PX[r & 15][b]}ull;' for b in range(8)]
        elif isinstance(w, str) and w[0] == 's': x += [f'ab[0]={w[1:]};'] + [f'db[{b}]={rnd0.getrandbits(64)}ull;' for b in range(8)]
        else: x += [f'db[{b}]=' + (val(r, b) if w == 'v' else f'{VAL[0x22, b] ^ (1 << 64) - 1}ull' if w in (None, 'read') else '~0ull' if w >> b & 1 else '0') + ';' for b in range(8)]
        o.append(f'if(t=={5000 + 64 * i}){{{"".join(x)}}} if(t=={5016 + 64 * i})e=~0ull; if(t=={5048 + 64 * i})e=0;')
    return ' '.join(o) + ' ff=ab[8]&ab[9]&ab[10]&ab[11]&ab[12]&ab[13]&ab[14]&ab[15];'
mode = lambda lane: MODE[lane * 37 % 64]; bit = lambda k, m: m[k] if k in m else m[k[:-1]] >> int(k[-1]) & 1; word = lambda k: sum(bit(k, mode(l)) << l for l in range(64))
def ends(m, r):                                                        # on which line of the row the row ends: the documented lines per row; CoCo 1/2: lines per row MEASURED by Luc Dion (gime-measurements)
    c = m['lpr'] if m['coco3'] else 6 if not m['ag'] else (2, 2, 2, 1, 1, 0, 0, 0)[m['v']]
    return (1, r & 1, r >> 1 & 1, r >> 3, r >> 3 & r, r >> 3 & r >> 1, r >> 3 & r >> 1 & r, 0)[c] & 1
at_ = lambda n: at('rest86', n); IN |= {at_('Pck'): 'ck', at_('Ptest'): 'test', at_('Prw'): 'rw', at_('Prst'): 'rst'} | {at_(f'Pr{i}'): f'rb[{i}]' for i in range(8)}      # the pins themselves
for n in ('Wck', 'Wtest', 'Wrw', 'Wrst', *(f'Wr{i}' for i in range(8))): IN.pop(at_(n), None)      # behind the input buffers and inverters: cells drive these now
both = {p: IN[p] for p in drv if p in IN}; assert not both, ('driven, and given from outside', both)
free = {p for k, b, c, r, P in cells for p in P} - set(drv) - set(IN); assert not free, free
print(f'ok: {len(cells)} cells, {len(LINK.split("|"))} wires shared between blocks, each the same metal in both, {len(EYE.split("|")) + 1} more by eye, no other metal shared; one driver per wire; outside only: crystal, RESET, TEST, the processor (address, data, E, R/W); the RAM and the font ROM; the 16 x 6 bits of the mapper and of the palette are models')
OUT = dict(ck16=('clock86', 'V22535', 1), ck32=('clock86', 'V22645', 0), load=('clock86', 'V22583', 1), ck64=('clock86', 'V22732', 0), ck128=('clock86', 'V23204', 0), strobe=('vcount86', 'V17515', 0), hsync=('hline86', 'V9596', 0), vsync=('vcount86', 'V19349', 0), border=('vcount86', 'V18177', 0), vblank=('vcount86', 'H8961', 0))
SF = {b: [[at(b, n) for n, v in P] for k, c, r, P in M[b]['P'] if k == 'SFF'] for b in ('vlow86', 'vhigh86')}
A = [q[1] for q in SF['vlow86'][7:] + SF['vhigh86']]; X = [q[1] for q in SF['vlow86'][:7]]; assert len(A) == 16                                    # Q of row start A3-A18 and of the FF9F counter
PIN = [at('vhigh86', n) for n in 'V6794 V8421_2 V6677 V12373 V10949 V11133 V8393 V9592 V8778 H18601 V7314 H20596 H18950_3 V12724 H21516 V13157'.split()]; VIS = at('hline86', 'V6517')
ROW = [at('row86', n) for n in ('V6665', 'H8554_2', 'W9316', 'V6353')]
LOAD = at('row86', 'V11530')                                            # the load of the start address (border). At the first picture line it must let go AFTER the row step, a race that the wire delays decide (NOTES.md, "A RACE at the first picture line"); this run has no delays, so here it holds half a crystal clock longer
def no_such_wire(p): raise KeyError(p)
def code(cells):
    NET = {p for c in cells for p in c[4]}
    ids = {}; I = lambda p: IN.get(p) or f'v[{ids.setdefault(p, len(ids)) if p in NET else no_such_wire(p)}]'; J = lambda op, a: '(' + op.join(a) + ')'; G = ([], []); Q2 = ([], []); ns = 0
    last = lambda b, c, r: b == 'video86' or b == 'select86' and (c, r) in ((16, '11102'), (12, '11004'), (14, '10095'), (19, '9627'), (14, '6355'), (14, '4083'))
    leaf = {p for k, b, c, r, P in cells if last(b, c, r) for p in (P[i] for i in NO(k))}; assert not any(p in leaf for k, b, c, r, P in cells if not last(b, c, r) for p in P)      # only the TEST switches of S0-S2 read the composite block, and nothing reads those, so all this settles by itself after the rest
    for k, b, c, r, P in cells:
        if k == 'TRI': continue
        g, q = G[last(b, c, r)], Q2[last(b, c, r)]
        a = ['(' + I(p) + '|late)' if p == LOAD and b in ('vlow86', 'vhigh86') else I(p) for p in P]; o = lambda i: int(I(P[i])[2:-1])
        if k in ('FF', 'TFF', 'DFF', 'RFF', 'LAT', 'SFF'):
            s = ns; ns += 2                                             # s[] = value held, s[+1] = clock before (or first half)
            if k in ('FF', 'TFF', 'DFF'):
                ck, clr, d = a[-1], '~0ull' if k == 'DFF' else a[2], a[3] if k == 'FF' else a[2] if k == 'DFF' else f'~s[{s}]'
                q.append(f'{{u64 r={ck}&~s[{s+1}]; s[{s+1}]={ck}; s[{s}]=((s[{s}]&~r)|(({d})&r))&{clr};}}'); Q = f's[{s}]'
            elif k == 'SFF': q.append(f'{{u64 r={a[4]}&~s[{s+1}]; s[{s+1}]={a[4]}; s[{s}]=((s[{s}]^r)|~{a[2]})&{a[3]};}}'); Q = f's[{s}]'        # clear wins over set
            elif k == 'RFF': q.append(f's[{s+1}]=((s[{s+1}]&~{a[3]})|({a[5]}&{a[3]}))&{a[2]}; s[{s}]=((s[{s}]&~{a[4]})|(s[{s+1}]&{a[4]}))&{a[2]};'); Q = f's[{s}]'
            else: q.append(f's[{s}]=((s[{s}]&~{a[3]})|({a[5]}&{a[3]}))&{a[2]};'); Q = f's[{s}]'
            t = (1, 0) if k == 'LAT' else (0, 1); g += [(o(t[0]), '~' + Q), (o(t[1]), Q)]; continue
        if k == 'DLA': q.append(f's[{ns}]=(s[{ns}]&~{a[2]})|({a[1]}&{a[2]});'); g.append((o(0), f's[{ns}]')); ns += 1; continue
        if k == 'CKB': g += [(o(0), '~' + a[2]), (o(1), a[2])]; continue
        if k == 'DEC8':
            for i in range(8): g.append((o(3 + i), '~' + J('&', [x if i >> (2 - j) & 1 else '~' + x for j, x in enumerate(a[:3])])))
            continue
        g.append((o(0), {'NAND': lambda: '~' + J('&', a[1:]), 'AND': lambda: J('&', a[1:]), 'OR': lambda: J('|', a[1:]), 'NOR': lambda: '~' + J('|', a[1:]), 'INV': lambda: '~' + a[1], 'XOR': lambda: J('^', a[1:]), 'BUF': lambda: a[1], 'MUX': lambda: f'(({a[1]}&{a[3]})|(~{a[1]}&{a[2]}))', 'MUX4': lambda: f'(({a[2]}&(({a[1]}&{a[3]})|(~{a[1]}&{a[4]})))|(~{a[2]}&(({a[1]}&{a[5]})|(~{a[1]}&{a[6]}))))',
            'AOI21': lambda: f'~({a[1]}|({a[2]}&{a[3]}))', 'AOI22': lambda: f'~(({a[1]}&{a[2]})|({a[3]}&{a[4]}))' if k == 'AOI22' else '', 'AOI211': lambda: f'~(({a[1]}&{a[2]})|{a[3]}|{a[4]})', 'OAI21': lambda: f'~({a[1]}&({a[2]}|{a[3]}))', 'OAI211': lambda: f'~(({a[1]}|{a[2]})&{a[3]}&{a[4]})'}[k]()))
    tri = lambda b: [(I(P[1]), I(P[2])) for k, m, c, r, P in cells if k == 'TRI' and P[0] == at('bus86', BUS[b])] + [(PRD, f'pm[{b}]'), (I(next(P[0] for k, m, c, r, P in cells if (m, c, r) == ('mmu86', 9, '10000'))), f'md[{b}]')] * (b < 6)
    PRD, S = I(at('bus86', 'Wpalrd')), I(at('bus86', 'H3857')); tri = [tri(b) for b in range(8)]; bus1 = ' '.join(f'y[{b}]=(~{S}&db[{b}])|({S}&({"|".join(f"({e}&{d})" for e, d in q)}|(~({"|".join(e for e, d in q)})&bu[{b}])));' for b, q in enumerate(tri))
    g, q = G[0], Q2[0]; n = len(ids); w = [('~' if inv else '') + I(root(key(b, x))) for b, x, inv in OUT.values()]; rnd = random.Random(1986); nl = '\n'
    chk = ''.join(f'if({I(at("regs86", P[0][0]))}!=({val(int(reg[2:], 16), int(b)) if (reg, b) not in (("FF91", "1"), ("FF91", "2")) else "0"})||{I(at("regs86", P[1][0]))}!=~{I(at("regs86", P[0][0]))})printf("P {reg} D{b}\\n");' for (reg, b), P in zip(LB, LT)) + f'if({I(at("regsel86", "H14362"))}!=sr1||{I(at("regsel86", "H19369_2"))}!=sty)printf("P SAM R1 TY\\n");'
    init = nl.join(f's[{i}]={rnd.getrandbits(64)}ull;' for i in range(ns)); rel = [0, 0, 0, 0]
    for i in range(64): rel[i >> 4] |= 1 << i
    return f'''#include <stdio.h>\n#include <stdlib.h>
#include <string.h>
typedef unsigned long long u64; static u64 v[{n}],w[{n}],s[{ns}],ck,rst,test=~0ull,dc[10],od,oh,ld[64]; 
{"".join(f"static const u64 {k}={word(k)}ull;" for k in KEYS)}{"".join(f"static const u64 {k}={v}ull;" for k, v in VS.items())}
static const u64 h50=0xAAAAAAAAAAAAAAAAull,lpf0=0xCCCCCCCCCCCCCCCCull,lpf1=0xF0F0F0F0F0F0F0F0ull,narrow=0xFF00FF00FF00FF00ull; static long vk[6]; static u64 il[3]={{~0ull,~0ull,~0ull}},IF[12],IK[12],IE[12],IS[2],ich,ich1; static long te[12][64],tc[2][64]; static long icn[2][2]; static u64 ibad; static u64 ab[16],db[8],bu[8],b0[8],oE,oQ,Er,xb; static long bc8[8],tE[64],tF[64],tQ[64],bs[8]; static u64 e,rw=~0ull,ff,am[6],nram,md[6],mm[16][6],mo[11],oR,oC,rd,pw,zb[4],rh[12]; static int nr[64][2]; static u64 cn[4],nx[4],sg[21],lh,rb[8],fp[5],ad[19],late,vbad,sbad,zr[9],pR,pC,pm[6],pp[16][6],po[11],qe[6],qk,odt,opal[5],rbad,bw[2],bseen; static long bt[2][64],rl[3]; static const u64 px[16][6]={{ {",".join("{" + ",".join(f"{x}ull" for x in q[:6]) + "}" for q in PX)} }}; static const int tn[64]={{ {",".join(map(str, TN))} }}, tp[64]={{ {",".join(map(str, TP))} }}; static long tl[64],ns[4],nt[2],ng[3]; static int bk[64],be[64]; static u64 oB,oT; static int ts[64]; static u64 oe; static const u64 mx[16][6]={{ {",".join("{" + ",".join(f"{x}ull" for x in q[:6]) + "}" for q in MX)} }}; static u64 rs=88172645463325252ull; static u64 rn(void){{rs^=rs<<13; rs^=rs>>7; rs^=rs<<17; return rs*2685821657736338717ull;}} static int worst; static u64 va[16],vx[7],vp[16],vl[4],vis,bad,ox;
static int settle(int first){{int k; for(k=0;k<200;k++){{ {nl.join(q)}
{{ u64 z[11]={{ {",".join(I(p) for p in NUM)},{I(at('mmu86', 'H10139'))},bu[0],bu[1],bu[2],bu[3],bu[4],bu[5] }}; if(first||memcmp(z,mo,sizeof z)){{ memcpy(mo,z,sizeof z); u64 o[6]={{0}}; for(int i=0;i<16;i++){{ u64 y=~0ull; for(int j=0;j<4;j++)y&=i>>j&1?z[j]:~z[j]; for(int b=0;b<6;b++){{ mm[i][b]=(mm[i][b]&~(y&z[4]))|(z[5+b]&y&z[4]); o[b]|=y&mm[i][b]; }} }} memcpy(md,o,sizeof o); }} }}
{{ u64 z[11]={{ {",".join(I(p) for p in PN)},bu[0],bu[1],bu[2],bu[3],bu[4],bu[5] }}; if(first||memcmp(z,po,sizeof z)){{ memcpy(po,z,sizeof z); u64 o[6]={{0}}; for(int i=0;i<16;i++){{ u64 y=~0ull; for(int j=0;j<4;j++)y&=i>>j&1?z[j]:~z[j]; for(int b=0;b<6;b++){{ pp[i][b]=(pp[i][b]&~(y&z[4]))|(z[5+b]&y&z[4]); o[b]|=y&pp[i][b]; }} }} memcpy(pm,o,sizeof o); }} }}
u64 d=0; {nl.join(f"w[{i}]={e};" + (f" if(first)v[{i}]=w[{i}];" if 1 else "") for i, e in g)}
d=memcmp(v,w,sizeof v); {{ u64 y[8]; {bus1} d|=memcmp(y,bu,sizeof y); memcpy(bu,y,sizeof y); }} memcpy(v,w,sizeof v); if(!d) break;}} if(k>worst&&!first)worst=k; return k;}}
static void settle2(void){{ for(int k=0;k<200;k++){{ if(k){{ {nl.join(Q2[1])} }}      // the first round turns only the gates over: the clock pair of the delay line before the data
u64 d=0; {nl.join(f"{{u64 y={e}; d|=y^v[{i}]; w[{i}]=y;}}" for i, e in G[1])} {nl.join(f"v[{i}]=w[{i}];" for i, e in G[1])} if(k&&!d)break; }} }}
int main(void){{ {init}
u64 old[{len(w)}]; settle(1); settle(1); long T=4800000; for(long t=0;t<T;t++){{ ck=(t&1)?0:~0ull; if(t==4000)rst|={rel[0]}ull; if(t==4013)rst|={rel[1]}ull; if(t==4040)rst|={rel[2]}ull; if(t==4777)rst|={rel[3]}ull;
{bus()}
if(t>=2000000&&t<3998720){{ long w=(t-2000000)&8191; if(w==0){{ u64 p=rn(),q=rn(),x=rn()&rn()&rn(); rw=~0ull; for(int i=0;i<16;i++)ab[i]=(0xFF92>>i&1)?~0ull:0; ab[0]=p; ab[1]^=x&q; ab[2]^=x&~q&p; ab[3]^=x&~q&~p; ab[8]^=x&q&rn(); }} if(w==6980)rw=~0ull; if(w==7000)e=~0ull; if(w==7096)e=0; if(w==0)for(int b=0;b<8;b++)db[b]=rn(); if(w==32)e=~0ull; if(w==96)e=0;
if(w==100){{ u64 p=rn(); for(int i=0;i<16;i++)ab[i]=(0xFFA0>>i&1)?~0ull:0; ab[4]=p; for(int i=0;i<4;i++)ab[i]=rn(); }} if(w==110)e=~0ull; if(w==170)e=0; if(w==3000)il[0]=rn(); if(w==4000)il[1]=rn(); if(w==5000)il[2]=rn(); }}
if(t>=2000000&&t<3998720&&((t-2000000)&8191)==192){{ u64 hi=rn()&rn()&rn(), en={VAL[0x90, 6]}ull, k3={VAL[0x90, 3]}ull, tr={VAL[0x91, 0]}ull, fe, fp, on, o[6]={{0}}; rw=rn(); for(int b=0;b<8;b++)db[b]=rn(); for(int i=0;i<16;i++)ab[i]=rn()|(i>8?hi:0);
fe=ab[9]&ab[10]&ab[11]&ab[12]&ab[13]&ab[14]&ab[15]; fp=fe&ab[8]; fe&=~ab[8]; on=en&~(k3&fe);                                       // as documented: FF90 D6 on, D3 = page FE always at 7FE00
for(int i=0;i<16;i++){{ u64 y=~0ull; u64 z[4]={{ab[13],ab[14],ab[15],tr}}; for(int j=0;j<4;j++)y&=i>>j&1?z[j]:~z[j]; for(int b=0;b<6;b++)o[b]|=y&mx[i][b]; }}
for(int b=0;b<6;b++)am[b]=(on&o[b])|(~on&(b<3?ab[13+b]:~0ull));
nram=fp|(am[3]&am[4]&am[5]&am[2]&~sty&~(fe&k3)); }}
if(t==20000){{ {chk} }}
if(!(t&8191)&&(xb|vbad|rbad|sbad|ibad|bad|zb[0]|zb[1]|zb[2]|zb[3]))break;                                                   // already wrong: a broken copy need not run to the end
int k=settle(0); if(late!={I(LOAD)}){{ late={I(LOAD)}; if(t>30000)settle(0); }} if(k>=200){{printf("X %ld\\n",t);return 1;}} {{ u64 e1={I(at('timer86','V12175'))}; if(t>{5000 + 64 * [r for r, w in PROG].index(0x95) + 50}) for(u64 z=e1&~oe;z;z&=z-1){{ int l=__builtin_ctzll(z); if(ts[l]&&t-tl[l]!=tp[l])sbad++,printf("I %d %ld %d\\n",l,t-tl[l],tp[l]); ts[l]++; tl[l]=t; }} oe=e1; }}
if(t>=2000000&&t<3998720){{ static const u64 en[12]={{ {",".join(val(0x92 + (i > 5), i % 6) for i in range(12))} }}, me[2]={{ {val(0x90, 5)},{val(0x90, 4)} }}; u64 all=~0ull; for(int i=4;i<16;i++)all&=(0xFF90>>i&1)?ab[i]:~ab[i]; all&=~ab[3]&~ab[2]&ab[1]&rw&e;
u64 ev[6]={{ ~il[0],~il[1],~il[2],{I(at('vcount86', 'V18177'))},{I(at('hline86', 'H17275_2'))},{I(at('timer86', 'V12175'))} }}, rs[2]={{all&~ab[0],all&ab[0]}};
for(int i=0;i<12;i++){{ u64 x=ev[i%6]&en[i], up=x&~IE[i]; IE[i]=x; if(t==2000000)continue; ich|=up; IF[i]|=up; for(u64 z=up;z;z&=z-1){{int l=__builtin_ctzll(z); te[i][l]=t; if(t-tc[i/6][l]>=64)IK[i]|=1ull<<l; else IK[i]&=~(1ull<<l);}} }}
for(int j=0;j<2;j++){{ u64 dn=IS[j]&~rs[j]; IS[j]=rs[j]; ich|=dn|rs[j]; for(u64 z=dn;z;z&=z-1){{int l=__builtin_ctzll(z); tc[j][l]=t; for(int i=6*j;i<6*j+6;i++){{ IF[i]&=~(1ull<<l); if(t-te[i][l]>=64)IK[i]|=1ull<<l; else IK[i]&=~(1ull<<l); }} }} }}
if(t%64==63){{ u64 q=~(ich|ich1), got[2]={{ {I(at('irq86', IRQ['out'](14, 3177)[2:]))},{I(at('irq86', IRQ['out'](14, 3387)[2:]))} }}; ich1=ich; ich=0; if(t>2000200) for(int j=0;j<2;j++){{ u64 k1=0,k0=~0ull; for(int i=6*j;i<6*j+6;i++){{k1|=IF[i]&IK[i]; k0&=~IF[i]&IK[i];}} u64 a=k1&me[j], b=k0|~me[j]; ibad|=q&((a&~got[j])|(b&got[j])); icn[j][1]+=__builtin_popcountll(q&a); icn[j][0]+=__builtin_popcountll(q&k0&me[j]); }} }} }}
{{ u64 D={I(at('rgb86', 'V13804'))}, up=D&~odt, pal=~0ull; odt=D; for(int i=4;i<16;i++)pal&=(0xFFB0>>i&1)?ab[i]:~ab[i];
u64 na[5]={{pal,ab[0],ab[1],ab[2],ab[3]}}, mv=0; for(int i=0;i<5;i++){{mv|=na[i]^opal[i]; opal[i]=na[i];}} u64 y[6]={{0}}; for(int i=0;i<16;i++){{ u64 z=~0ull; for(int j=0;j<4;j++){{u64 a=(pal&ab[j])|(~pal&cn[j]); z&=i>>j&1?a:~a;}} for(int b=0;b<6;b++)y[b]|=z&px[i][b]; }}
for(int b=0;b<6;b++)qe[b]=(qe[b]&~up)|(y[b]&up); qk=(qk|up)&~(up&mv); for(int j=0;j<4;j++)cn[j]=(cn[j]&~up)|(nx[j]&up); if(up)for(int i=0;i<21;i++)sg[i]=(sg[i]&~up)|(rn()&up);
if(t>1900000){{ {"".join(f"sg[{i}]={I(p)};" for i, p in SCR.items())}
u64 rR={I(at('ram86','V25127'))}, cC={I(at('ram86','W9845'))}, f=rR&~pR, g=cC&~pC, Z[9]={{ {",".join('~'+I(at('ram86',n)) for n in R86['Z'])} }}; pR=rR; pC=cC;                          // the RAM on the board: row at the fall of RAS, column at the fall of CAS; the even byte while CAS is low, then the odd one
for(int i=0;i<9;i++){{ int lo=i<8?i+1:17, hi=i<8?i+9:18; zr[i]=(zr[i]&~f)|(Z[i]&f); ad[lo]=(ad[lo]&~g)|(zr[i]&g); ad[hi]=(ad[hi]&~g)|(Z[i]&g); }} ad[0]=~cC;
{"".join(f"rb[{b}]=" + "^".join(f"ad[{i}]" for i in range(19) if MASK[b] >> i & 1) + f"^(ad[{PAIR[b][0]}]&ad[{PAIR[b][1]}]);" for b in range(8))}
u64 fa[10]={{ {",".join(I(p) for p in ROW[:3] + FA)} }}; {"".join(f"fp[{b}]=" + "^".join(f"fa[{i}]" for i in range(10) if FM[b] >> i & 1) + f"^(fa[{FQ[b][0]}]&fa[{FQ[b][1]}]);" for b in range(5))} }}
if(t>1900000){{ u64 R0={I(ROW[0])},R1={I(ROW[1])},R2={I(ROW[2])},R3={I(ROW[3])}, at=~ncr0, S=sg[18]^sg[20], cs={val(0x22, 3)}, tx=coco3&nbp, gr=coco3&~nbp, ot=coco&~dag, og=coco&dag, g0=~ngm0, L, z=ot&sg[7], l=ot&~sg[7];
lh=(lh|(R0&R2))&~(R0&R1&R2&R3); L=(lh&((sg[19]&sg[1])|(~sg[19]&sg[0])))|(~lh&((sg[19]&sg[3])|(~sg[19]&sg[2])));                // lower half from line 5 on, not in line 15 (measured by Luc Dion); lit?
nx[0]=(tx&((~at&S)|(at&((S&sg[11])|(~S&sg[8])))))|(gr&sg[14])|(z&L&sg[4])|(l&S)|(og&sg[14]);                                       // as documented: text without attributes 0 and 1, with them 0-7 and 8-15; graphics 2, 4, 16 colours
nx[1]=(tx&at&((S&sg[12])|(~S&sg[9])))|(gr&(cr1|at)&sg[15])|(z&L&sg[5])|(l&cs)|(og&((g0&cs)|(~g0&sg[15])));                        // CoCo 1/2: letters 12-15, blocks 0-7 and 8 when not lit, graphics of two colours 8-11, of four 0-7
nx[2]=(tx&at&((S&sg[13])|(~S&sg[10])))|(gr&cr1&sg[16])|(z&L&sg[6])|l|(og&~g0&cs); nx[3]=(tx&at&S)|(gr&cr1&sg[17])|(z&~L)|l|(og&g0); }}
if(t>=2000000&&t<3998720){{ static const u64 c9[6]={{ {",".join(val(0x9A, b) for b in range(6))} }}, css={val(0x22, 3)}, gm2=~ngm2, gm1=~ngm1; u64 org=coco&~dag&gm2&~gm1&css, grn=coco&((~dag&gm2&~gm1&~css)|(dag&~css)), wht=coco&dag&css, m3=~coco;
u64 bc[6]={{(m3&c9[0])|wht, (m3&c9[1])|wht|grn|org, (m3&c9[2])|wht|org, (m3&c9[3])|wht, (m3&c9[4])|wht|grn, (m3&c9[5])|wht|org}};       // border: CoCo 3 = FF9A; CoCo 1/2: green 12, white 3F, orange 26 (hex), text black but for GM2 without GM1
u64 vb={I(at('vcount86', 'H8961'))}, hb={I(at('hline86', 'V6186'))}, in=~{I(at('vcount86', 'V18177'))}&~{I(at('rgb86', 'V11469'))}, bl=hb|vb, pd[6]={{ {",".join(I(p) for p in RP)} }};
for(int b=0;b<6;b++) rbad|=(in&~bl&qk&(pd[b]^~qe[b]))|(~in&bl&~pd[b])|(~in&~bl&(pd[b]^~bc[b])); if(in&bl)rbad|=in&bl&hb; rl[0]+=__builtin_popcountll(in&~bl&qk); rl[1]+=__builtin_popcountll(~in&bl); rl[2]+=__builtin_popcountll(~in&~bl);
#ifdef COMP
settle2();
{{ static u64 TH[16]; static long hf[64]; static u64 oh2; u64 T={I(at('clock86','V24621'))}, H={I(at('hline86','V9596'))}, hs={I(VID[3])}, vs={I(VID[4])}, cs=hs^vs, c[6], w=0, gy, mono={val(0x98, 4)}, bpi={val(0x98, 5)}, wn=0, bu, C, A, B;      // composite video, as documented: hue h = the colour clock h + 10 half clocks late (h + 11 from 12 on), burst like hue 3, or half a turn on with FF98 D5
for(u64 z=oh2&~H;z;z&=z-1)hf[__builtin_ctzll(z)]=t; oh2=H; for(int l=0;l<64;l++)wn|=(u64)(t-hf[l]>=64&&t-hf[l]<224)<<l; for(int i=15;i;i--)TH[i]=TH[i-1]; TH[0]=T;                              // burst: from 2 to 7 counts of 32 half clocks after the end of sync
for(int b=0;b<6;b++)c[b]=~pd[b]; for(int h=1;h<16;h++)w|=TH[(h+(h<12?10:11))&15]&(h&1?c[0]:~c[0])&(h&2?c[1]:~c[1])&(h&4?c[2]:~c[2])&(h&8?c[3]:~c[3]); gy=mono|~(c[0]|c[1]|c[2]|c[3])|(c[0]&c[1]&c[2]&c[3]&c[4]&c[5]);
wn&=~mono; bu=(bpi&TH[5])|(~bpi&TH[13]); u64 on=~bl&~cs, i0=c[4], i1=c[5], bk=(bl&~cs)|(cs&wn);                                           // the burst comes in the lines of field sync too, over the sync level (as read; no gate stops it). Codes c a b: sync 0, black 2, burst 3 and 1, grey 2 3 5 7, colours 5/1 6/2 7/3 7/5
C=on&((gy&i1)|(~gy&(w|(i0&i1)))); A=(bk&(~wn|bu))|(on&((gy&(~i1|i0))|(~gy&((i0^i1)|(i0&i1&w))))); B=(bk&wn)|(on&((gy&(i0|i1))|(~gy&~(i0&~i1))));
if(t>2010000){{ vbad|=(C^~{I(VID[2])})|(A^~{I(VID[0])})|(B^~{I(VID[1])}); vk[0]+=__builtin_popcountll(on&gy); vk[1]+=__builtin_popcountll(on&~gy); vk[2]+=__builtin_popcountll(bk&~wn); vk[3]+=__builtin_popcountll(bk&wn); vk[4]+=__builtin_popcountll(cs&~wn); vk[5]+=__builtin_popcountll(cs&wn); }} }}
#endif
u64 q2[2]={{in,hb}}; for(int j=0;j<2;j++){{ for(u64 z=q2[j]&~bw[j];z;z&=z-1){{int l=__builtin_ctzll(z); bt[j][l]=t;}} for(u64 z=bw[j]&~q2[j];z;z&=z-1){{int l=__builtin_ctzll(z); if(bt[j][l]&&bseen<64*8&&t>3000000){{bseen++; printf("Y %d %d %ld\\n",l,j,t-bt[j][l]);}}}} bw[j]=q2[j]; }} }} }}
if(t>=2000000&&t<3998720){{ long w=(t-2000000)&8191; u64 E={I(at('bus86','V25095'))}, Q={I(at('bus86','V24590'))};                       // reading. The chip's own E and Q: 64 or 32 half clocks (SAM R1), half of it high, Q a quarter ahead
for(u64 z=(E^oE)|(Q&~oQ);z;z&=z-1){{ int l=__builtin_ctzll(z); long p=(sr1>>l&1)?32:64; if(((E^oE)>>l&1)&&t>2000200){{ if(E>>l&1){{ xb|=(u64)(t-tE[l]!=p||t-tQ[l]!=p/4||!(Q>>l&1))<<l; bs[7]++; }} else xb|=(u64)(t-tE[l]!=p/2)<<l; }} if((E&~oE)>>l&1)tE[l]=t; if((Q&~oQ)>>l&1)tQ[l]=t; }}
u64 fall=oE&~E, own=ab[7]&~(ab[6]&ab[5]), ffp=~0ull, x, A[19]; for(int i=8;i<16;i++)ffp&=ab[i]; oE=E; oQ=Q;
if(w==31||w==109)memcpy(b0,bu,sizeof bu);
if(w==94){{ u64 hi=rw&e, f2=~ab[0]&ab[1]&~ab[2]&~ab[3]&ffp, f3=ab[0]&ab[1]&~ab[2]&~ab[3]&ffp; for(int b=0;b<8;b++){{ u64 k2=b<6?f2&IK[b]:0, k3=b<6?f3&IK[b+6]:0, no=ffp&~((b<6)?(f2|f3):0); xb|=((k2&(bu[b]^IF[b%6]))|(k3&(bu[b]^IF[b%6+6]))|(no&(bu[b]^b0[b])))&hi; bs[0]+=__builtin_popcountll(k2|k3); bs[1]+=__builtin_popcountll(no); }} }}
if(w==160){{ u64 o[6]={{0}}; for(int i=0;i<16;i++){{ u64 z=~0ull; for(int j=0;j<4;j++)z&=i>>j&1?ab[j]:~ab[j]; for(int b=0;b<6;b++)o[b]|=z&((ab[4]&px[i][b])|(~ab[4]&mx[i][b])); }} for(int b=0;b<8;b++){{ xb|=bu[b]^(b<6?o[b]:b0[b]); bs[2]+=64; }} }}

if(w==7090){{ static const u64 c0={val(0x90, 0)}, c1={val(0x90, 1)}, c2={val(0x90, 2)}, c3={val(0x90, 3)}; u64 fe=ab[9]&ab[10]&ab[11]&ab[12]&ab[13]&ab[14]&ab[15]&~ab[8], lo=ffp&~ab[7], a=am[2]&am[3]&am[4]&am[5]&~sty&~ffp&~(fe&c3), m14=am[1], four=lo&ab[6]&~ab[5], g[8]={{0}}, c[3]={{0}};      // which chip the board must select, as documented: codes 0 internal ROM, 1 cartridge ROM, 2 PIAs, 3 nothing there, 4 and 5 FF40-FF4F, 6 SCS, 7 none
g[0]=(a&((c1&~c0)|(~c1&~m14)))|(ffp&ab[7]&ab[6]&ab[5]); g[1]=a&((c1&c0)|(~c1&m14)); g[2]=lo&~ab[6]&~ab[4]; g[3]=lo&((~ab[6]&ab[4])|(ab[6]&ab[5])); g[6]=four&(c2|ab[4]); g[4]=four&~c2&~ab[4]&~ab[3]; g[5]=four&~c2&~ab[4]&ab[3]; g[7]=~(g[0]|g[1]|g[2]|g[3]|g[4]|g[5]|g[6]);
for(int i=0;i<8;i++){{ bc8[i]+=__builtin_popcountll(g[i]); for(int j=0;j<3;j++)if(i>>j&1)c[j]|=g[i]; }} xb|=(c[0]^~{I(at('select86', SPIN(15, 14652)))})|(c[1]^~{I(at('select86', SPIN(14, 14794)))})|(c[2]^~{I(at('select86', SPIN(14, 15249)))});
#ifdef COMP
xb|=(c[0]^~{I(at('select86', SPIN(19, 9627)))})|(c[1]^~{I(at('select86', SPIN(14, 6355)))})|(c[2]^~{I(at('select86', SPIN(14, 4083)))});
#endif
}}
if(w>=512&&fall){{ for(int i=0;i<13;i++)A[i]=ab[i]; for(int i=13;i<19;i++)A[i]=am[i-13]; u64 ramr=fall&rw&~nram, pin=fall&(~rw|(nram&~(ffp&own))); {"".join(f"x=" + "^".join(f"A[{i}]" for i in range(19) if MASK[b] >> i & 1) + f"^(A[{PAIR[b][0]}]&A[{PAIR[b][1]}]); xb|=(ramr&(bu[{b}]^x))|(pin&(bu[{b}]^db[{b}]));" for b in range(8))} xb|=(ramr|(fall&rw&ffp&own))&~{I(at('bus86','H3857'))}; bs[3]+=__builtin_popcountll(ramr); bs[4]+=__builtin_popcountll(pin); }} }}
u64 now[]={{ {",".join(w)} }}; {{u64 d={I(at('row86','V11453'))},h=now[{list(OUT).index('strobe')}],c=d&~od; od=d; for(int b=0;b<10;b++){{u64 x=dc[b]&c; dc[b]^=c; c=x;}}
for(u64 z=h&~oh;z;z&=z-1){{int l=__builtin_ctzll(z); u64 n=0; for(int b=0;b<10;b++){{n|=(dc[b]>>l&1)<<b; dc[b]&=~(1ull<<l);}} if(t>1300000&&n!=ld[l]){{ld[l]=n;printf("D %d %d\\n",l,(int)n);}}}} oh=h;}}
if(t>1300000){{ u64 now0; {"".join(f"va[{i}]={I(p)};" for i, p in enumerate(A))}{"".join(f"vx[{i}]={I(p)};" for i, p in enumerate(X))}{"".join(f"vp[{i}]={I(p)};" for i, p in enumerate(PIN))}{"".join(f"vl[{i}]={I(at('vcount86', n))};" for i, n in enumerate(('V20409', 'V19662', 'V19817', 'V19879')))}vis={I(VIS)};
if(t%16==7){{u64 c=0; for(int i=0;i<16;i++){{u64 a=i<2?va[i]&vis:va[i],b=i<5?vx[i+2]:0,z=a^b^c; c=(a&b)|(c&(a^b)); if(i>1&&i<6)z=(z&vis)|(vl[(i-1)&3]&~vis); bad|=z^vp[i];}}}}
if(t>=2000000&&t<3998720){{ u64 w=(t-2000000)&8191, R=~{I(at('ram86','V25127'))}, C=~{I(at('ram86','W9845'))}, A=~{I(at('ram86','H11065'))}, B=~{I(at('ram86','H11310'))}, P={I(at('ram86','V22673'))}, rf=oR&~R, cf=oC&~C, Z[9]={{ {",".join('~'+I(at('ram86',n)) for n in R86['Z'])} }}, V[19], U[19];
V[1]=vx[0]; V[2]=vx[1]; for(int i=3;i<19;i++)V[i]=vp[i-3]; for(int i=1;i<13;i++)U[i]=ab[i]; for(int i=13;i<19;i++)U[i]=am[i-13];
pw=(pw&~rf)|(P&rf); if(w>=256){{ for(int i=0;i<9;i++){{ int lo=i<8?i+1:17, hi=i<8?i+9:18; zb[0]|=(rf|rd)&(Z[i]^((pw&V[lo])|(~pw&U[lo]))); zb[1]|=~C&(Z[i]^((pw&V[hi])|(~pw&U[hi]))); }}
u64 wr=~pw&~rw; zb[2]|=~C&((A^~(wr&ab[0]))|(B^~(wr&~ab[0]))); zb[2]|=R&C&~(A&B); zb[3]|=(cf^rh[3])|((R&~oR)^rh[9])|((C&~oC)^rh[10]); if(w<7936) for(u64 z=rf;z;z&=z-1){{int l=__builtin_ctzll(z); nr[l][pw>>l&1]++;}}
if(w==7936) for(int l=0;l<64;l++){{ int wc=(nram>>l&1)?0:(sr1>>l&1)?240:120; if(nr[l][1]!=240||nr[l][0]!=wc) sbad++,printf("N %d %d %d %d\\n",l,nr[l][1],nr[l][0],wc); }} }} else memset(nr,0,sizeof nr);
rd=rf; for(int i=11;i;i--)rh[i]=rh[i-1]; rh[0]=rf; oR=R; oC=C; }}
if(t>=2000000&&t<3998720){{ static const char TX[64]={{ {",".join(str(int(m['nbp'] if m['coco3'] else m['nag'])) for m in map(mode, range(64)))} }}, H2[64]={{ {",".join(str(mode(l)['hr2']) for l in range(64))} }}, CA[64]={{ {",".join(str(mode(l)['coco3'] & (1 - mode(l)['ncr0'])) for l in range(64))} }}, WI[64]={{ {",".join(str(1 - NAR(l)) for l in range(64))} }}, X0[64]={{ {",".join(str(mode(l)['d']) for l in range(64))} }};
static const char UL[64]={{ {",".join(str((-1, -1, -1, 7, 8, 8, 9, 9)[mode(l)['lpr']]) for l in range(64))} }}, CO[64]={{ {",".join(str(mode(l)['coco3']) for l in range(64))} }}, LC[64]={{ {",".join(str(1 - mode(l)['ngm0']) for l in range(64))} }}, GM1[64]={{ {",".join(str(1 - mode(l)['ngm1']) for l in range(64))} }}, BP[64]={{ {",".join(str(PXL(l)[0]) for l in range(64))} }}, WP[64]={{ {",".join(str(PXL(l)[1]) for l in range(64))} }}; static const int NP[64]={{ {",".join(str(PXL(l)[2]) for l in range(64))} }}, MK[8]={{ {",".join(map(str, MASK))} }}, P1[8]={{ {",".join(str(q[0]) for q in PAIR)} }}, P2[8]={{ {",".join(str(q[1]) for q in PAIR)} }}, FK[5]={{ {",".join(map(str, FM))} }}, F1[5]={{ {",".join(str(q[0]) for q in FQ)} }}, F2[5]={{ {",".join(str(q[1]) for q in FQ)} }};
u64 R0={I(ROW[0])},R1={I(ROW[1])},R2={I(ROW[2])},R3={I(ROW[3])},B={I(BLK)}; if(t==2000000){{oB=B; oT={I(at('timer86','V12175'))};}} for(u64 z=B^oB;z;z&=z-1)bk[__builtin_ctzll(z)]++; oB=B; for(u64 z={I(at('timer86','V12175'))},y=z&~oT;y||(oT=z,0);y&=y-1)be[__builtin_ctzll(y)]++;
static long t0[64]; static u64 pst; u64 st={I(at('vcount86','V17515'))}; for(u64 z=pst&~st;z;z&=z-1)t0[__builtin_ctzll(z)]=t; pst=st;                // the character on the screen: the n-th of a line is the n-th byte of the row (with attributes byte 2n, attribute 2n + 1), from 23 clocks after the strobe on, 32 or 16 clocks each
for(int l=0;l<64;l++) if(TX[l]&&t0[l]){{ long d=t-t0[l]-46, w=H2[l]?32:64, k=d&(w-1), n=d/w, dot=(k&(w/8-1))==w/16; if(d<0||n>=(H2[l]?64:32)*(4+WI[l])/4||(!dot&&k!=1&&k!=w/2-2&&k!=w/2+2&&k!=w-1)) continue;
long A=0, m=n<<CA[l]; for(int j=0;j<16;j++)A|=(va[j]>>l&1)<<(j+3); A+=((X0[l]+(m>>1))&127)<<1; A=(A|(m&1))&0x7ffff; int c=0,a=0,e=0,f=0; for(int b=0;b<8;b++)c|=(sg[b]>>l&1)<<b; {"".join(f"a|=({I(p)}>>l&1)<<{b};" for b, p in enumerate(AT7))}
for(int b=0;b<8;b++){{ e|=(__builtin_parity(A&MK[b])^((A>>P1[b])&(A>>P2[b])&1))<<b; f|=(__builtin_parity((A|1)&MK[b])^(((A|1)>>P1[b])&((A|1)>>P2[b])&1))<<b; }}
if(dot&&(CO[l]||e<128)){{ int j=k/(w/8), g=e&127, iv=0, row=(R0>>l&1)|(R1>>l&1)<<1|(R2>>l&1)<<2, on=0, s; if(!CO[l]){{ iv=g>63; if(LC[l]&&g<32){{iv=1; g+=96;}} else g=(g&63)<32?(g&31)+64:g&63; iv^=GM1[l]; }}      // CoCo 1/2: codes 0-31 are the capitals (with GM0 small letters), 64-127 the other way round, GM1 turns all round
if(j&&j<6&&!(R3>>l&1)){{ int z=g<<3|row, b=5-j; on=(__builtin_parity(z&FK[b])^((z>>F1[b])&(z>>F2[b])&1)); }} if(CA[l]){{ on|=(f>>6&1)&&(row|(R3>>l&1)<<3)==UL[l]; if((f>>7)&~(B>>l)&1)on=0; }} s=(sg[18]^sg[20])>>l&1; nt[iv]++; if(s!=(on^iv)&&sbad++<3)printf("T %d %ld %ld %d %d %d %d\\n",l,n,k,s,on^iv,e,f); }}
if(dot) continue; ns[H2[l]*2+CA[l]]++; if(c!=e||(CA[l]&&a!=f)||(sg[19]>>l&1)!=(H2[l]||k<w/2)){{ if(sbad++<3)printf("T %d %ld %ld %d %d %d %d\\n",l,n,k,c,e,a,f); }} }}
for(int l=0;l<64;l++) if(BP[l]&&t0[l]){{ long d=t-t0[l]-46, n=d/WP[l], x=n*BP[l]; if(d<0||n>=NP[l]||d%WP[l]!=WP[l]/2) continue;                     // graphics: pixel n is bits of byte n * bits / 8, leftmost pixel in the high bits; from the same moment on as text
long A=0; for(int j=0;j<16;j++)A|=(va[j]>>l&1)<<(j+3); A=(A+(((X0[l]+(x>>4))&127)<<1|(x>>3&1)))&0x7ffff; int e=0,q=0; for(int b=0;b<BP[l];b++){{ int y=8-BP[l]-(x&7)+b; e|=(__builtin_parity(A&MK[y])^((A>>P1[y])&(A>>P2[y])&1))<<b; q|=(sg[14+b]>>l&1)<<b; }}
ng[BP[l]>>1]++; if(q!=e&&sbad++<3)printf("T %d %ld %ld %d %d %d %d\\n",l,n,-1l,q,e,0,0); }} }}
now0=ox^vx[0]; ox=vx[0]; if(t>3000000&&t<3000000+3648*17) for(int l=0;l<64;l++){{ if(now0>>l&1) printf("C %d %ld %d\\n",l,t,(int)(vis>>l&1)); if(t%32==7&&!(vis>>l&1)){{int q=vx[0]>>l&1|(vx[1]>>l&1)<<1; for(int i=0;i<6;i++)q|=(vp[i]>>l&1)<<(i+2); printf("F %d %d\\n",l,q);}} }} }} 
for(int i={0};i<{len(w)};i++){{u64 c=t?(now[i]^old[i]):0; old[i]=now[i]; if(i=={list(OUT).index('strobe')}&&t>1300000) for(u64 z=c&~now[i];z;z&=z-1){{int l=__builtin_ctzll(z);int A=0,X=0;for(int j=0;j<16;j++)A|=(va[j]>>l&1)<<(j+3);for(int j=0;j<7;j++)X|=(vx[j]>>l&1)<<j; printf("R %d %d %d %d %d\\n",l,(int)({"|".join(f"(({I(p)}>>l&1)<<{j})" for j, p in enumerate(ROW))}),(int)(now[{list(OUT).index('border')}]>>l&1),A,X);}} if(i<5&&(t<12000||t>28000))continue; while(c){{int l=__builtin_ctzll(c);c&=c-1;printf("%d %d %ld %d\\n",i,l,t,(int)(now[i]>>l&1));}}}}}}
if(bs[2])printf("E %d %ld %ld %ld %ld %ld %ld\\n",!!xb,bs[0],bs[1],bs[2],bs[3],bs[4],bs[7]); if(bs[2]){{printf("S"); for(int i=0;i<8;i++)printf(" %ld",bc8[i]); puts("");}} if(vk[0])printf("V %d %ld %ld %ld %ld %ld %ld\\n",!!vbad,vk[0],vk[1],vk[2],vk[3],vk[4],vk[5]); if(zb[0]|zb[1]|zb[2]|zb[3])printf("Z %d%d%d%d\\n",!!zb[0],!!zb[1],!!zb[2],!!zb[3]); for(int l=0;l<64;l++)if(tn[l]?ts[l]<2:ts[l]!=1||!(oe>>l&1))printf("I %d %d 0\\n",l,ts[l]); {{int q=0; for(int l=0;l<64;l++)q+=ts[l]>1?ts[l]-1:0; printf("J %d\\n",q);}} printf("Q %d %ld %ld %ld %ld\\n",!!ibad,icn[0][0],icn[0][1],icn[1][0],icn[1][1]); printf("U %ld %ld %ld %ld\\n",ns[0],ns[1],ns[2],ns[3]); for(int l=0;l<64;l++) if(labs(bk[l]-be[l]/2)>1)printf("T %d 0 -2 %d %d 0 0\\n",l,bk[l],be[l]); printf("O %ld %ld %ld %ld %ld\\n",nt[0],nt[1],ng[0],ng[1],ng[2]); printf("K %d %ld %ld %ld\\n",!!rbad,rl[0],rl[1],rl[2]); printf("B %llu\\n",bad); printf("W %d\\n",worst); }}'''
def run(cells, comp=True):                                             # comp: look at the composite video too
    with tempfile.TemporaryDirectory() as d:
        open(d + '/a.c', 'w').write(code(cells[0]).replace('|late)', ')') if type(cells) is tuple else code(cells)); subprocess.run(['cc', '-O2', '-w'] + ['-DCOMP'] * comp + ['-o', d + '/a', d + '/a.c'], check=True); return subprocess.run([d + '/a'], capture_output=True, text=True).stdout
def judge(txt, talk=False):
    ev = {}; bad = []; name = list(OUT); tab = {}; rows = {}; seen = 0; dots = {}; cnt = {}; ref = {}; carry = 0; wide = {}
    for l in txt.splitlines():
        if l[0] == 'R': _, lane, *x = l.split(); rows.setdefault(int(lane), []).append(tuple(map(int, x))); continue
        if l[0] == 'C': _, lane, t, x = l.split(); cnt.setdefault(int(lane), []).append((int(t), int(x))); continue
        if l[0] == 'F': _, lane, x = l.split(); ref.setdefault(int(lane), []).append(int(x)); continue
        if l[0] == 'B':
            if l != 'B 0': return [('address at the pins is not row start + counter, or the scan line in blanking; cases', bin(int(l[2:])).count('1'))]
            continue
        if l[0] == 'Z': return [('RAM: wrong row address, column address, write enable, moments of CAS fall (2 clocks after RAS), RAS rise (5), CAS rise (5.5)', l[2:])]
        if l[0] == 'T': return [('screen registers: lane, character of the line, place in it, byte held, byte in the RAM, attribute held, in the RAM', l[2:])]
        if l[0] == 'O':
            dot = l.split()[1:]
            if min(map(int, dot)) < 10000: return [('too few dots looked at', l)]
            continue
        if l[0] == 'U':
            chars = l.split()[1:]
            if min(map(int, chars)) < 10000: return [('too few characters looked at', l)]
            continue
        if l[0] == 'I': return [('timer: case, time between two interrupts, wanted (N + 2 clocks)', l[2:])]
        if l[0] == 'Q':
            looks = l.split()[2:]
            if l[2] != '0' or min(map(int, looks)) < 50000: return [('IRQ or FIRQ pin against the flags; looks', l[2:])]
            continue
        if l[0] == 'Y': _, lane, j, t = l.split(); wide.setdefault((int(j), NAR(int(lane))), set()).add(int(t)); continue
        if l[0] == 'K':
            pix = l.split()[2:]
            if l[2] != '0' or min(map(int, pix)) < 10000000: return [('a colour at the R, G, B drivers; looks', l[2:])]
            continue
        if l[0] == 'E':
            cpu = l.split()[2:]
            if l[2] != '0' or min(map(int, cpu)) < 5000: return [('what the processor reads, or E and Q; looks', l[2:])]
            continue
        if l[0] == 'S':
            sel = l.split()[1:]
            if min(map(int, sel)) < 10: return [('too few looks at the device select codes', sel)]
            continue
        if l[0] == 'V':
            comp = l.split()[2:]
            if l[2] != '0' or min(map(int, comp)) < 10000: return [('composite level at the CVIDEO drivers; looks', l[2:])]
            continue
        if l[0] == 'J': periods = int(l[2:]); continue
        if l[0] == 'N': return [('RAM: number of cycles in 3840 crystal clocks: lane, picture, processor, wanted', l[2:])]
        if l[0] == 'D': _, lane, x = l.split(); dots.setdefault(int(lane), []).append(int(x)); continue
        if l[0] == 'P': return [('register after programming', l[2:])]
        if l[0] in 'XW': 
            if l[0] == 'X': return ['does not settle at ' + l]
            deep = l; continue
        i, lane, t, x = map(int, l.split()); ev.setdefault((name[i], lane), []).append((t, x))
    for lane in range(64):
        h50, l0, l1 = (lane >> i & 1 for i in range(3)); E = lambda n: ev.get((n, lane), []); up = lambda n: [t for t, x in E(n) if x and (t > 1300000 or n in name[:5])]
        def per(n):
            u = up(n); return {b - a for a, b in zip(u, u[1:])}
        def high(n): e = [q for q in E(n) if q[0] > 1300000]; return {b[0] - a[0] for a, b in zip(e, e[1:]) if a[1]}
        frame = 314 if h50 else 263; pic = {(0, 0): (192, 192), (0, 1): (199, 201), (1, 1): (225, 225)}.get((l1, l0))
        want = dict(ck16=({32}, per('ck16')), ck32=({64}, per('ck32')), load=({16}, per('load')), line=({3648}, per('strobe')), hsync=({320}, high('hsync')), frame=({3648 * frame}, per('vsync')),
                    border=({3648 * (frame - pic[h50])} if pic else set(), high('border')), blankings=({3648 * frame}, per('vblank')), blanking=({3648 * 8}, high('vblank')), vsync=({3648 * 4}, high('vsync')),
                    ck64=(28, len({t % 3648 for t in up('ck64')})), ck128=(14, len({t % 3648 for t in up('ck128')})))       # the same places in every line
        for k, (a, b) in want.items():
            if a != b: bad.append((lane, k, a, sorted(b)[:4] if isinstance(b, set) else b))
        if bad: return bad
        s, h, c = up('strobe')[5], up('hsync'), [t for t, x in E('ck32') if x][5]; tab[lane] = ((s - max(q for q in h if q < s)) / 2, (s - c) % 64 / 2, {x / 3648 for x in high('vsync')}, {x / 3648 for x in high('vblank')}, {x / 3648 for x in high('border')}, frame)
    for lane, q in rows.items():                                       # the line of the row shown on every line, against the documentation
        m = mode(lane); was = None
        for n, (x, b, a, d) in enumerate(q):
            if was is not None:
                r = m['f'] if was[1] else (was[0] + 1) % 16            # sync's end counts; in the border FF9C holds the counter
                last = ends(m, r)
                if last: r = 0 if m['coco3'] else m['f']               # the picture start takes the row end
                x5 = 1 - NAR(lane); step = 256 if m['hven'] else 16 if m['base'] == 16 else m['base'] * (4 + x5) // 4             # 20 bytes: the chip steps 16; HVEN: rows of 256
                if b: want = m['start']
                else:
                    want = was[2] + (step if last and not was[1] else 0)      # above the picture the load wins: the first row starts at the start address, whatever FF9C says
                    if last and not m['hven'] and m['base'] * (4 + x5) == 160 and was[2] >> 3 & 31 == 27: want -= 256; carry += 1        # the carry this chip misses with rows of 40 bytes (confirmed on hardware by Luc Dion)
                if a != want % (1 << 19): return [('row start', m, 'line', n, 'is', hex(a), 'not', hex(want), 'before', was)]
                if d != m['d']: return [('FF9F counter at the picture start', m, d)]
                if not b:
                    seen += 1
                    if x != r: return [(lane, 'row line', m, 'line', n, 'is', x, 'not', r)]
            was = (x, b, a)
    q = [(l, dots.get(l), mode(l)) for l in range(64) if len(dots.get(l, [])) != 1 or mode(l)['dots'] not in (0, dots[l][0])]          # dot clock pulses from one picture start to the next, the same number on every line
    if q: return [('dots per line', *q[0], len(q))]
    for l in range(64):                                                # the FF9F counter: one step (2 bytes) every CK/16, 32, 64, 128 for rows of 128, 64, 32, 16 (160, 80, 40, 20) bytes; CK/16 in blanking, all 256 refresh rows in 16 lines
        c, p = cnt[l], 32 * 128 // mode(l)['base']; L = [t for t, x in ev[('strobe', l)] if not x]; pre = lambda t: max(q for q in L if q <= t)
        w = {v[0] - u[0] for u, v in zip(c, c[1:]) if u[1] and v[1] and u[0] - pre(u[0]) < 2560 and pre(u[0]) == pre(v[0])}     # from the load to the end of the picture, 80 counts
        h = {v[0] - u[0] for u, v in zip(c, c[1:]) if not u[1] and not v[1]}
        if h != {32} or w != {p} or len(ref[l]) < 256 or len(set(ref[l])) != 256: return [('counter rate or refresh', l, mode(l), p, w, h, len(ref[l]), len(set(ref[l])))]
    if seen < 20000: return [('too few lines looked at', seen)]
    if wide != {(1, 1): {672}, (1, 0): {672}, (0, 1): {2048}, (0, 0): {2560}}: return [('width of the picture or of side blanking, half crystal clocks', wide)]      # blanking 21 counts of 16, picture 64 or 80
    if talk: print(f'  characters: the n-th of a line is the n-th byte of the row in the RAM, its attribute the byte after it, both held in step with the screen; left half of a block in the first half of a character. Looks: 32/40 columns {chars[0]}, with attributes {chars[1]}, 64/80 columns {chars[2]}, with attributes {chars[3]}')
    if talk: print(f'  dots: every one looked at is the dot of the font ROM for that letter and line, with underline, blink, small and inverse letters ({dot[0]} and {dot[1]} inverse), or the graphics bits in the RAM ({dot[2]} of two colours, {dot[3]} of four, {dot[4]} of sixteen); the blink phase changes at every second event of the timer')
    if talk: print(f'  R, G, B drivers: right at every look in the picture ({pix[0]}: the palette register of the colour number, worked out as documented from screen byte, attributes and pixels two rises of the dot clock before, or of the address while FFB0-FFBF is on the bus), in blanking ({pix[1]}: black) and in the border ({pix[2]}: FF9A, or green, white, orange, black of the CoCo 1/2 modes); picture 1024 or 1280 crystal clocks of a line, side blanking 336')
    if talk: print(f'  composite video: the level code is the documented one at every look: greys {comp[0]}, colours {comp[1]} with the phase of their hue, black {comp[2]}, burst {comp[3]} (counts 2 to 7 after sync, phase of hue 3, or the opposite with FF98 D5), sync {comp[4]}, burst in the field sync lines {comp[5]}; monochrome with FF98 D4')
    if talk: print(f'  reading: when E falls the processor has the byte of the RAM ({cpu[3]} bits looked at), or the pins keep what others put there ({cpu[4]}); flags {cpu[0]}, mapper and palette registers {cpu[2]} with bits 6 and 7 left over, empty registers keep the byte before ({cpu[1]}); E and Q: 32 or 16 crystal clocks, half of it high, Q a quarter ahead ({cpu[5]} looks at 64 cases)')
    if talk: print(f'  device select pins S0-S2: the documented chip each time (codes 0 to 7 looked at {", ".join(sel)} times): internal ROM, cartridge ROM, PIAs, nothing, FF40-FF47, FF48-FF4F, SCS, none')
    if talk: print(f'  interrupts: IRQ and FIRQ right each time looked at (not asserted, asserted: {looks[0]}, {looks[1]} and {looks[2]}, {looks[3]}): six events, any enable bits, a read of FF92 clears the IRQ flags and only those, FF93 the FIRQ flags'); print(f'  timer: {periods} periods, each N + 2 clocks: {sum(VAL[0x91, 5] >> l & 1 for l in range(64) if TN[l])} cases on crystal/8, {sum(1 - (VAL[0x91, 5] >> l & 1) for l in range(64) if TN[l])} on the line clock, {TN.count(0)} with N = 0: one interrupt, then stopped'); print(f'  programmed through the data bus from power-on: {len(PROG)} accesses; 91 register latches and 12 SAM bits hold what was written, writes to other addresses, FF22 without FF23 bit 2, and a read change nothing'); print(f'  line of the row right on all {seen} picture lines, {len({tuple(mode(l).values()) for l in rows})} modes and FF9C values'); print(f'  video address: row start right on every line (loaded in the border, one row further at each row end; {carry} times the lost carry of the 40-byte rows), counter rate right for every row length, address at the pins = sum, all 256 refresh rows in 16 lines'); print('  RAM: 243 random processor addresses in each case, mapped by the 16 registers written before (or not: mapper off, page FE fixed); row at RAS and column during CAS right for picture and processor, RAS low 5 clocks, CAS 2 clocks later for 3.5, one picture access every 16 clocks, processor accesses every 32 or 16 (R1) and only for RAM, write enables only for a processor write, the one of the byte'); print('  dot clock pulses per line as documented, the same on every line:', *(f'{n} ({sum(mode(l)["dots"] == n for l in range(64))} cases)' for n in (912, 456, 228, 114)), '; not documented, 1024 or 1280 dots:', *(dots[l][0] for l in range(64) if not mode(l)['dots']))
    if len({v[1] for v in tab.values()}) != 1: return [('the strobe falls at different places of crystal/32', {v[1] for v in tab.values()})]
    d = {n: {v[0] for l, v in tab.items() if NAR(l) == n} for n in (0, 1)}
    if d != {0: {328}, 1: {456}}: return [('picture start after sync', d)]     # sync starts at count 112.5 of 114, the picture at 19 or 27: 20.5 and 28.5 counts of 16
    if talk:
        for l in range(8): print(f'  {"50" if l & 1 else "60"} Hz, size {l >> 2 & 1}{l >> 1 & 1}: frame {tab[l][5]} lines, border {tab[l][4] or "never changes"}, blanking {tab[l][3]}, field sync {tab[l][2]} lines')
        print(f'  picture start after sync, crystal clocks: wide {d[0]}, narrow {d[1]}; deepest settling: {deep[2:]} gate steps')
    return []
def brk(kind, b, col, row, f): L = [list(c) for c in cells]; q = [c for c in L if c[:4] == [kind, b, col, str(row)]]; assert len(q) == 1, (kind, b, col, row, len(q)); q[0][4] = f(list(q[0][4])); return L
C = {n: at('clock86', n) for n in ('H14978', 'H14941', 'V20591', 'V21354')}
BAD = {'crystal/16 counts without crystal/2': brk('NOR', 'clock86', 0, 14321, lambda p: p[:3] + [p[2]]), 'line logic released by RESET itself': None, 'b1 clocked by the true output of b0': brk('FF', 'vcount86', 5, 12282, lambda p: p[:4] + [at('vcount86', 'V20409')]),
       'strobe turned over': brk('BUF', 'clock86', 18, 18981, lambda p: p)}
z = brk('BUF', 'clock86', 18, 18981, lambda p: p); [c.__setitem__(0, 'INV') for c in z if c[:4] == ['BUF', 'clock86', 18, '18981']]; BAD['strobe turned over'] = z
z = [list(c) for c in cells if c[1:4] != ('clock86', 2, '11591')]; m = at('clock86', 'V22837'); [c.__setitem__(4, [C['V20591'] if p == m else p for p in c[4]]) for c in z]; BAD['line logic released by RESET itself'] = z
BAD['NOT A7 of the FF2x gates made from A5'] = brk('INV', 'rest86', 16, 12429, lambda p: [p[0], at_('Wa5')]); BAD['RAM pin D2 on data wire D3'] = brk('BUF', 'rest86', 0, 17909, lambda p: [p[0], at_('Pr2')])
BAD['rows cleared in the old modes too'] = brk('NAND', 'row86', 16, 9356, lambda p: [p[0], p[1], p[1]]); BAD['row counter runs on early sync'] = brk('INV', 'row86', 18, 11063, lambda p: [p[0], at('row86', 'V5711')])
BAD['dot clock without crystal/8'] = brk('NAND', 'dot86', 1, 19411, lambda p: [p[0], p[2], p[2], p[3]]); BAD['one rate gate without HRES2'] = brk('NAND', 'dot86', 0, 20146, lambda p: p[:2] + p[3:])
BAD['row start loaded with FF9D in the old modes too'] = brk('MUX', 'vhigh86', 11, 18584, lambda p: [p[0], p[1], p[3], p[3]]); BAD['no carry from A5 to A6'] = brk('INV', 'vhigh86', 16, 3275, lambda p: [p[0], at('vlow86', 'V6206')])
BAD['blanking leaves out the scan line on A6'] = brk('MUX', 'vhigh86', 11, 14116, lambda p: [p[0], p[1], p[3], p[3]])
BAD['FF9E written from the page FF20'] = brk('NOR', 'regsel86', 15, 13710, lambda p: p[:3] + [at('regsel86', 'H12835')]); BAD['A4 not decoded for FF9x'] = brk('NAND', 'regsel86', 16, 13253, lambda p: [p[0]] + p[2:])
BAD['FF22 copied without FF23 bit 2'] = brk('AND', 'regsel86', 14, 12490, lambda p: [p[0], p[1], p[1]]); BAD['FF99 D2 and D3 exchanged'] = z = [list(c) for c in cells]; l2, l3 = (next(c for c in z if c[0] == 'LAT' and c[1] == 'regs86' and c[2] == k and c[3] == r) for k, r in ((9, '15727'), (11, '13173'))); l2[4], l3[4] = list(l2[4]), list(l3[4]); l2[4][5], l3[4][5] = l3[4][5], l2[4][5]
BAD['Z7 gets A8 and A16 the wrong way round'] = brk('MUX4', 'ram86', 14, 19723, lambda p: p[:3] + [p[4], p[3]] + p[5:]); BAD['row changes to column without the second ring latch'] = brk('NAND', 'ram86', 2, 14452, lambda p: [p[0], p[1], p[1]])
BAD['RAS for the processor in every turn'] = brk('AND', 'ram86', 5, 15109, lambda p: [p[0], p[2], p[2]]); BAD['CAS not ended by the first ring latch'] = brk('NAND', 'ram86', 2, 12848, lambda p: [p[0], p[1], p[1], p[3]]); BAD['write not limited to the processor half'] = brk('NAND', 'ram86', 3, 12984, lambda p: [p[0], p[1], p[1]]); BAD['odd and even bytes exchanged'] = brk('INV', 'ram86', 1, 11975, lambda p: p); next(c for c in BAD['odd and even bytes exchanged'] if c[:4] == ['INV', 'ram86', 1, '11975'])[0] = 'BUF'
BAD['timer without its load on the event'] = brk('OR', 'timer86', 12, 11912, lambda p: [p[0], p[1], p[1]]); BAD['timer bit 9 loads bit 8'] = brk('AOI21', 'timer86', 13, 5136, lambda p: p[:3] + [at('timer86', 'H4965')]); BAD['timer clock not switched by FF91 D5'] = brk('NAND', 'timer86', 15, 10406, lambda p: [p[0], at('timer86', 'V8981'), p[2]])
BAD['reading FF92 clears the FIRQ flags too'] = brk('NAND', 'irq86', 17, 12042, lambda p: p[:4] + [p[5], p[5]]); BAD['keyboard interrupt enabled by the wrong bit'] = brk('AND', 'irq86', 16, 5338, lambda p: p[:1] + [q if q != at('irq86', 'V7437') else at('irq86', 'H5687') for q in p[1:]]); BAD['FF90 D4 and D5 exchanged'] = brk('NAND', 'irq86', 14, 3911, lambda p: [q if q != at('irq86', 'V9154') else at('irq86', 'H7579') for q in p]); BAD['a read never clears'] = brk('NOR', 'irq86', 9, 14713, lambda p: [p[0]] + [next(q for q in p[1:] if q != at('irq86', 'H14610'))] * 2)
BAD['mapper never off'] = brk('NAND', 'mmu86', 15, 20979, lambda p: [p[0], p[2], p[2]]); BAD['page FE mapped although FF90 D3 is set'] = brk('NAND', 'mmu86', 15, 20979, lambda p: [p[0], p[1], p[1]]); BAD['page FE fixed although FF90 D3 is clear'] = brk('NAND', 'mmu86', 16, 20975, lambda p: [p[0], p[2], p[2]])
BAD['task bit without effect'] = brk('MUX', 'mmu86', 13, 11181, lambda p: p[:2] + [p[3], p[3]]); BAD['mapper registers written at the wrong number'] = brk('MUX', 'mmu86', 13, 16266, lambda p: p[:3] + [at('mmu86', 'V10919')]); BAD['A17 not tied high when the mapper is off'] = brk('MUX', 'mmu86', 14, 11177, lambda p: p[:3] + [at('mmu86', 'V14220')])
BAD['no ROM: the last 32K always RAM'] = brk('NAND', 'mmu86', 18, 21180, lambda p: [p[0], p[1], p[2], p[2]]); BAD['page FE not RAM although FF90 D3 is set'] = brk('NAND', 'mmu86', 18, 21006, lambda p: p[:3] + [at('mmu86', 'V5442')] + p[4:]); BAD['page FF counts as RAM'] = brk('NAND', 'mmu86', 10, 17121, lambda p: [p[0], p[1], p[1]])
BAD['palette written by a read too'] = brk('NOR', 'rgb86', 11, 8599, lambda p: [p[0], p[2], p[2]]); BAD['palette address A2 from A3'] = brk('MUX', 'rgb86', 7, 18627, lambda p: p[:3] + [at('rgb86', 'H19114')]); BAD['border low blue from FF9A D1'] = brk('MUX', 'rgb86', 12, 3291, lambda p: p[:3] + [at('rgb86', 'V12025')])
BAD['text border high green without CSS'] = brk('NAND', 'rgb86', 14, 4644, lambda p: [q if q != at('rgb86', 'V9589') else at('rgb86', 'V8421') for q in p]); BAD['one colour bit not black in field blanking'] = brk('NOR', 'rgb86', 10, 6228, lambda p: [q if q != at('rgb86', 'V12695') else at('rgb86', 'V11310') for q in p]); BAD['no side border'] = brk('NOR', 'rgb86', 12, 9224, lambda p: [at('rgb86', 'V11530') if q == at('rgb86', 'V11469') else q for q in p])
BAD['attribute ink bit 1 taken from the paper'] = brk('NAND', 'colour86', 2, 21290, lambda p: p[:5] + [at('colour86', 'H21192')]); BAD['upper left quarter lit by the wrong bit'] = brk('NAND', 'colour86', 8, 16393, lambda p: [p[0], at('colour86', 'H18207')] + p[2:]); BAD['lower half never ends'] = brk('NAND', 'colour86', 8, 9237, lambda p: [p[0], p[1], p[3], p[3]])
BAD['letters without the colour set'] = brk('NAND', 'colour86', 7, 20160, lambda p: [p[0], p[1], p[3], p[3], p[4]]); BAD['16 colours also with CRES1 = 0'] = brk('NAND', 'colour86', 8, 16707, lambda p: p[:3] + [p[4], p[4]]); BAD['four-colour graphics without bit 1'] = brk('NAND', 'colour86', 7, 20753, lambda p: p[:2] + p[3:]); BAD['colour flip-flop on the other clock phase'] = brk('RFF', 'colour86', 6, 18978, lambda p: p[:3] + [p[4], p[3], p[5]])
BAD["the two bytes of a slot in each other's place"] = brk('AOI22', 'fetch86', 0, 15860, lambda p: [p[0], p[3], p[2], p[1], p[4]]); BAD['80 columns: attributes taken at the strobe'] = brk('NAND', 'fetch86', 0, 15614, lambda p: p[:2] + [at('fetch86', 'V24243')] + p[3:]); BAD['load in the wrong half of crystal/16'] = brk('NAND', 'fetch86', 1, 18082, lambda p: p[:3] + [at('fetch86', 'V23665')] + p[4:])
BAD['second stage open for the whole load pulse'] = brk('NAND', 'fetch86', 6, 14062, lambda p: [p[0], p[2], p[2], p[3]]); BAD['screen byte D1 and D2 exchanged'] = brk('LAT', 'fetch86', 7, 19777, lambda p: p[:5] + [at('fetch86', FET['OUTQ']['t'][2])]); BAD['half of the character from crystal/32 itself'] = brk('FF', 'fetch86', 1, 21194, lambda p: p[:3] + [at('fetch86', 'V22645'), p[4]]); BAD['half of the character with 64 columns too'] = brk('NAND', 'fetch86', 3, 19928, lambda p: [p[0], p[2], p[2], p[3]])
BAD['load of the start address lets go before the row step'] = (cells,); BAD['small letters without FF22 D4'] = brk('NAND', 'font86', 6, 20894, lambda p: p[:3] + [p[4], p[4], p[5]]); BAD['inverse letters: codes 64-127 not turned over'] = brk('NAND', 'font86', 5, 21566, lambda p: p[:4] + [at('font86', 'H21279')]); BAD['letters in lines 8 to 15 too'] = brk('NOR', 'font86', 8, 11820, lambda p: [p[0], p[2], p[2]])
BAD['two dots of the letter exchanged'] = brk('MUX', 'font86', 6, 10359, lambda p: p[:3] + [at('font86', 'V19836')]); BAD['underline does not blink'] = brk('NAND', 'font86', 4, 16293, lambda p: p[:2] + [p[3]] + p[3:]); BAD['blink at every event'] = brk('TFF', 'font86', 5, 13818, lambda p: p[:3] + [at('font86', 'H12104')])
BAD['graphics byte always from the first register'] = brk('NAND', 'font86', 3, 17205, lambda p: p[:4] + [at('font86', 'V16344')]); BAD['graphics register cleared in graphics modes'] = brk('NOR', 'font86', 8, 12309, lambda p: [p[0], at('font86', 'V14286'), p[2]]); BAD['four colours moved on by one bit'] = brk('NOR', 'font86', 11, 8425, lambda p: p[:2] + [at('font86', 'V12749')])
BAD['one palette flip-flop on the other clock phase'] = brk('RFF', 'rgb86', 9, 8536, lambda p: p[:3] + [p[4], p[3], p[5]])
VN = set(); VB = lambda n, *a: (VN.add(n), BAD.__setitem__(n, brk(*a))); vat = lambda n: at('video86', n)
VB('burst with the other phase of the colour clock', 'XOR', 'video86', 12, 5838, lambda p: [p[0], vat('V14312'), p[2]]); VB('hue 12 without the skipped step', 'NAND', 'video86', 10, 4240, lambda p: p[:5] + [vat('H3123')]); VB('delay line: one latch on the wrong half', 'LAT', 'video86', 10, 5531, lambda p: p[:3] + [p[4], p[3], p[5]])
VB('burst in monochrome too', 'NAND', 'video86', 13, 11006, lambda p: [p[0], p[2], p[2]]); VB('no composite sync during field sync', 'XOR', 'video86', 8, 14998, lambda p: [p[0], p[2], at('font86', FON['TIE'])]); VB('colour 63 not white', 'NAND', 'video86', 11, 7656, lambda p: [p[0], p[2], p[2], p[3]]); VB('brightest colours swing like the others', 'NAND', 'video86', 13, 8210, lambda p: [p[0], p[1], p[2], vat('H5285')])
BAD['E falls half a turn of crystal/4 off'] = brk('NOR', 'bus86', 0, 12641, lambda p: [p[0], p[1], at('bus86', 'V23692')]); BAD['the two speeds exchanged'] = brk('MUX', 'bus86', 2, 12358, lambda p: p[:2] + [p[3], p[2]]); BAD['byte for the processor: even and odd moment exchanged'] = brk('MUX', 'bus86', 3, 13856, lambda p: p[:2] + [p[3], p[2]])
BAD['byte for the processor taken before CAS'] = brk('NOR', 'bus86', 1, 13935, lambda p: p[:3] + [at('clock86', 'V24621'), p[4]]); BAD['flags of FF92: D1 shows D2'] = brk('TRI', 'bus86', 17, 4639, lambda p: p[:2] + [at('irq86', 'W5720')]); BAD['chip drives the pins on writes too'] = brk('NOR', 'bus86', 11, 7726, lambda p: [p[0], p[2], p[2]])
BAD['chip answers at FFE0-FFFF too'] = brk('NAND', 'bus86', 16, 15393, lambda p: [p[0]] + p[2:]); BAD['palette read without its select'] = brk('NOR', 'bus86', 11, 9334, lambda p: [p[0], p[2], p[2]])
BAD['internal and cartridge ROM exchanged'] = brk('NAND', 'select86', 13, 17175, lambda p: p[:2] + [at('select86', next(P[0][0] for k, c, r, P in M['select86']['P'] if (c, r[0]) == (17, '19750')))]); BAD['ROM select: FF90 D0 taken for D1'] = brk('NAND', 'select86', 17, 20902, lambda p: p[:4] + [at('select86', 'V6790')])
BAD['SCS without FF90 D2'] = brk('NAND', 'select86', 16, 14511, lambda p: [p[0]] + p[2:]); BAD['PIAs also at FF10'] = brk('NAND', 'select86', 15, 15910, lambda p: p[:3] + p[4:])
with ThreadPoolExecutor(17) as ex: R = list(ex.map(run, [cells] + list(BAD.values()), [True] + [n in VN for n in BAD]))
r = judge(R[0], True); print('ok: all 64 cases: line, sync, frame, picture height and load pulse as measured, the same for every power-on state and moment of RESET' if not r else ('FAILS', r[:6])); fail = bool(r)
for n, t in zip(BAD, R[1:]): w = judge(t); print('broken copy', f'({n})', 'fails, as it should' if w else 'NOT CAUGHT'); fail |= not w
sys.exit(fail)
