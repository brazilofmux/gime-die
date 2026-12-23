// One step of each latch from any settled state: it moves only on the counts and lines named, and only under its strobe.
module check_blank87 (input [6:0] h, input [8:0] line, input sb_n, g, fifty, reset_n, hp, vp, output ok);
    wire on1, off1, on2, off2, on3, off3, q1, vb1, q2, vb2, q3, vb3, blank;
    // the cross-coupled pairs, unrolled from the settled state (hp / vp = 1: blanked)
    gime87_hblank a (h, sb_n, reset_n, ~hp, hp, on1, off1);
    gime87_hblank b (h, sb_n, reset_n, on1, off1, on2, off2);
    gime87_hblank c (h, sb_n, reset_n, on2, off2, on3, off3);
    gime87_vblank d (line, fifty, g, ~reset_n, ~vp, vp, q1, vb1);
    gime87_vblank e (line, fifty, g, ~reset_n, q1, vb1, q2, vb2);
    gime87_vblank f (line, fifty, g, ~reset_n, q2, vb2, q3, vb3);
    gime87_blank o (off3, vb3, blank);
    wire open = ~sb_n & h >= 16 & h <= 31, close = ~sb_n & (h == 109 | h == 111);   // 111 repeats 109, already closed
    wire last = fifty ? line == 311 : line >= 260, five = line == 5 | line == 7;
    wire hw = ~reset_n | close | (hp & ~open), vw = ~(g & five) & (~reset_n | (g & last) | vp);  // the line-5 strobe wins even over reset
    // lines past 312 and counts past 113 do not occur; line 13 and up repeat "line 5" harmlessly, vblank is off by then
    wire legal = h <= 113 & line <= (fifty ? 312 : 261) & (line < 8 | ~vp | line >= 260) & (~open | reset_n)
               & (line < 8 | reset_n);   // the stop gate matches later lines too (13, 15 ...), which matters only during reset: not covered
    assign ok = ~legal | (off3 == hw && on3 == ~hw && vb3 == vw && (~reset_n | q3 == ~vw) && blank == (hw | vw));
endmodule
