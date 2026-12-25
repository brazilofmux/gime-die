// The 1987 interval timer (FF94, FF95) and the counter cell it is made of. NOTES: "THE 1987 COUNTER CELL AND TIMER ARE READ".
//
// Unlike the 1986 (ripple stages, load that acts by itself, gime_timer.v) this is a synchronous counter whose load needs a clock.
// It counts up and is loaded with the INVERSE of the register, so from outside it counts down. Period N + 1.
//
//   bit  data latch           counter cell            bit  data latch           counter cell
//    0   16 13604 (by order)  14 14160 flipped         6   16 17980             14 16149 flipped
//    1   17 13336 (by order)  15 13357 flipped         7   18 14068             17 14962
//    2   14 13788             15 15101                 8   18 14384 (by row)    17 14091 flipped
//    3   16 14208             15 15973                 9   16 15152             15 14229
//    4   15 17700             14 17093 flipped        10   16 15570 (by row)    14 15277 flipped
//    5   15 18712             14 17965 flipped        11   16 14686             15 16847

// One 795 px counter cell (35 copies: timer 12, FF9F 7, start address 16), from the transistors. Pins from the cell start:
// carry in +104, select +174, data +279, clock phases +384 and +454 (data taken when +454 rises), clear +589 (active low),
// inverse output +728, Q +763, carry out -2.
module gime87_count (input ci, sel, dat, q, output co, d);
    wire nand_n = ~(ci & q);
    assign co = ~nand_n;
    wire same = ~(nand_n & (ci | q));       // OAI21: 1 when ci and q are equal
    wire mid = sel ? ~dat : same;           // inverting driver / pass switch
    assign d = ~mid;                        // first latch
endmodule

// All that happens at one rising edge of tck.
module gime87_timer_next (input wr94, input [11:0] n, q, output [11:0] q_next, output event_next);
    wire [12:0] c;
    assign c[0] = 1'b1;                     // tie-high cell, column 14 row 17027 (one contact on the supply side, acid photo)
    wire load = c[12] | wr94;               // OR2 16 17698
    genvar i;
    generate for (i = 0; i < 12; i = i + 1) begin : st
        gime87_count s (.ci(c[i]), .sel(load), .dat(~n[i]), .q(q[i]), .co(c[i+1]), .d(q_next[i]));
    end endgenerate
    assign event_next = c[12];              // flip-flop 17 18152, same clock edge; output 18666 = timer interrupt and text blink
endmodule

// The clock. FF91 bit 5: 1 = crystal / 8 (279 ns), 0 = horizontal sync. While FF94 is being written it is always crystal / 8,
// so a write is loaded at once and does not wait for the next line.
module gime87_timer_clk (input clk8, hsync, tins, wr94, output tck);
    wire slow = ~(tins | wr94);             // NOR2 22 18782
    assign tck = slow ? hsync : clk8;       // switch 25 17954, buffered in 16 17302-17650
endmodule
