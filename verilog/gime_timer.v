// The 12-bit interval timer of the 1986 GIME (FF94, FF95). Read from the die, columns 6-16.
//
// Twelve ripple flip-flops in three groups of four. Each is loaded with the INVERSE of its data bit and counts up,
// so seen from outside the timer counts down, and "all ones" inside means the count has reached zero.
//
//   bit  data latch           flip-flop               bit  data latch           flip-flop
//    0   108 (FF95 D0)        column 16 3446           6   column 6 12889 (D6)  column 7 13997
//    1   109 (D1)             column 16 4704           7   48 (D7)              column 6 13265
//    2   94  (D2)             column 15 4195           8   74 (FF94 D0)         column 12 3787
//    3   107 (D3)             column 15 3049           9   88 (D1)              column 13 4027
//    4   47  (D4)             column 6 12155          10   87 (D2)              column 13 3245
//    5   42  (D5)             column 7 12886          11   75 (D3)              column 11 3131
//
// zero: NAND4s column 14 5426, 7 12676, 12 3372 -> NOR3 column 8 12535 -> flip-flop column 8 14053, on the count clock.
// Its output `event` is the timer interrupt (V 12175) and, ORed with the FF94 write pulse, the load (column 12 11820).
//
// Measured on real 1986 chips by Luc Dion (github.com/Frozenbeefpie/gime-measurements); timer_cases.py runs those cases.
//
// `tck` comes from gime_timer_clk below.
// The event flip-flop is the usual cell with a clear (as in the horizontal counter): true output 14441, so its polarity is read.
// "Same clock edge as bit 0" is from the matching cell layout.

module gime_timer (
    input  tck, reset, wr94,            // V 10284 = V 10878: high while FF94 is written
    input  [11:0] n,                    // FF94 D3-D0, FF95 D7-D0
    output [11:0] q, output reg event_q
);
    wire load, zero; wire [11:0] set_n, clr_n, ck;
    gime_timer_gates g (.tck(tck), .reset(reset), .wr94(wr94), .event_q(event_q), .n(n), .q(q),
                        .load(load), .zero(zero), .set_n(set_n), .clr_n(clr_n), .ck(ck));
    initial event_q = 0;
    always @(posedge tck or posedge reset) if (reset) event_q <= 1'b0; else event_q <= zero;   // the chip reset clears it: column 8 row 14233 (2026-12-25)
    genvar i;
    generate for (i = 0; i < 12; i = i + 1) begin : st
        gime_tstage s (.ck(ck[i]), .set_n(set_n[i]), .clr_n(clr_n[i]), .q(q[i]));
    end endgenerate
endmodule

// Everything but the flip-flops.
module gime_timer_gates (
    input tck, reset, wr94, event_q, input [11:0] n, q,
    output load, zero, output [11:0] set_n, clr_n, ck
);
    assign load  = wr94 | event_q;                  // column 12 11820 (type 255)
    assign set_n = ~({12{load}} & ~n);              // one NAND2 per bit
    assign clr_n = ~({12{reset}} | {12{load}} & n); // one AOI21 per bit
    wire lo_n = ~&q[3:0], mid_n = ~&q[7:4], hi_n = ~&q[11:8];
    assign zero  = ~(lo_n | mid_n | hi_n);
    assign ck[0] = tck;
    assign ck[4] = tck | lo_n;                      // column 8 12674 (type 255)
    assign ck[8] = ck[4] | mid_n;                   // column 7 12153 (type 254)
    assign ck[3:1]  = ~q[2:0];                      // inside a group each stage clocks the next
    assign ck[7:5]  = ~q[6:4];
    assign ck[11:9] = ~q[10:8];
endmodule

module gime_tstage (input ck, set_n, clr_n, output reg q);
    initial q = 0;
    always @(posedge ck or negedge clr_n or negedge set_n)
        if (!clr_n) q <= 1'b0; else if (!set_n) q <= 1'b1; else q <= ~q;
endmodule

// The count clock and FF91 bit 5 (latch 101). Three NAND2s and an inverter:
//   column 15 10659 (T, bit 5) -> V 8948    column 15 10367 (line clock, NOT bit 5) -> V 8860    column 14 9789 -> 9851 = V 8512
//   NOT bit 5 = column 15 10134.
// clk8 = T, the crystal divided by 8: 279.4 ns. line_clk = V 7823, from a flip-flop at column 13 13999.
// line_clk is horizontal sync, followed: sync latch V 9596 -> flip-flop column 13 11685 -> V 10182 -> flip-flop column 13 13999 -> V 7823.
module gime_timer_clk (input clk8, line_clk, tins, output tck);
    wire fast_n = ~(clk8 & tins);
    wire slow_n = ~(line_clk & ~tins);
    assign tck  = ~(fast_n & slow_n);
endmodule
