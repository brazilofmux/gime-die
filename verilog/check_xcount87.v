// Time runs in quarters of a count: t = {h, quarter}. One count = 16 crystal clocks, n1 = second half of a count.
// The start flip-flop takes its data once per count, at quarter EDGE. Read: its clock is the inverse of the line logic's strobe,
// which is low for one quarter, the second or the third. So EDGE is 1, 2 or 3. All three are proved.
module check_xcount87 (input [8:0] t, input wide, p, q, input [6:0] ff9f, cnt, input [1:0] edge_at, output ok);
    wire [8:0] b = t - 9'd1;                                       // one quarter earlier
    wire vis = t[8:2] >= 16 && t[8:2] <= 109, visb = b[8:2] >= 16 && b[8:2] <= 109;
    wire now, before, st;
    gime87_xclk c1 (vis,  p, q, t[1], t[4:2], now);
    gime87_xclk c0 (visb, p, q, b[1], b[4:2], before);
    // what the flip-flop holds just before the step edge: the start gate at its last own edge
    wire [6:0] seen = b[1:0] >= edge_at ? b[8:2] : b[8:2] - 7'd1;
    gime87_xstart s (seen, wide, seen < 7'd32, st);                 // idle: the picture opens only after the start, and is open from 32 on
    wire [6:0] nx;
    gime87_xcount_next n (st, ff9f, cnt, nx);
    wire step = now & ~before & (vis == visb);
    wire [6:0] at = wide ? 7'd20 : 7'd28;
    // 1. in every mode there is exactly one step with the load on, and it is the one at the beginning of count 20 (28)
    wire a1 = (step & st) == (t[8:2] == at && t[1:0] == 0);
    // 2. that step takes FF9F, every other one adds 1
    wire a2 = nx == (st ? ff9f : cnt + 7'd1);
    // 3. the steps are 1, 2, 4 or 8 counts apart, by p and q, and always in phase with that count
    wire [2:0] m = {p & q, p, p | q};                               // 0: 1, q: 2, p: 4, both: 8 counts
    wire a3 = ~(vis & visb) | step == (t[1:0] == 0 && ((t[4:2] - at[2:0]) & m) == 0);
    assign ok = (edge_at == 0) | t[8:2] > 113 | t == 0 | (a1 & a2 & a3);
endmodule
