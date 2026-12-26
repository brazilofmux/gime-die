// The 1987 horizontal offset counter (FF9F, address bits A1-A7) with its load. NOTES: "THE 1987 FF9F COUNTER IS COMPLETE".
// Seven copies of the timer's counter cell (gime87_count in gime87_timer.v): synchronous, a load needs a clock edge.
//
//   bit  register latch (true output)  counter cell
//    0   21 20692                      24 20199
//    1   25 17596                      25 20095
//    2   25 18294                      25 18941
//    3   21 19656                      23 18452
//    4   24 19700                      23 19292 flipped
//    5   21 20180                      23 20164
//    6   23 18084                      24 18802

// All that happens at one rising edge of step.
module gime87_xcount_next (input load, input [6:0] ff9f, q, output [6:0] q_next);
    wire [7:0] c;
    assign c[0] = 1'b1;                     // tie-high cell, column 24 row 20129 (one contact on the supply side, acid photo)
    genvar i;
    generate for (i = 0; i < 7; i = i + 1) begin : st
        gime87_count s (.ci(c[i]), .sel(load), .dat(ff9f[i]), .q(q[i]), .co(c[i+1]), .d(q_next[i]));
    end endgenerate
endmodule

// The load: the picture start gates 9 6546 and 9 6856, NAND2 8 6824, then flip-flop 8 4818. Its output 4818 goes on to the next stage of the
// picture start (8 3664) and, buffered in 5 8918-9052, to the select pins of all seven cells. 4818 is the true output
// (data pin 5238 - 421, as in the line counter), so high = start.
// h = position in the line, wide = 320 / 640 pixels, idle = no picture open.
module gime87_xstart (input [6:0] h, input wide, idle, output start);
    // NAND8 9 6546 and 9 6856. No input for h5, as on the 1986 (until 2026-12-26 NOT h5 stood here): 51 and 59 would fit too, but the picture is open by then.
    assign start = idle & ~h[6] & h[4] & h[1] & h[0] & ~h[2] & (wide ? ~h[3] : h[3]);           // 19 or 27
endmodule

// The step clock: selector 11 11118 and inverter 11 11536. n1 = crystal / 16; h[0], h[1], h[2] = crystal / 32, / 64, / 128. vis = visible part of the line.
module gime87_xclk (input vis, p, q, n1, input [2:0] h, output step);
    wire s1 = q & vis, s2 = p & vis;
    assign step = ~(s2 ? (s1 ? ~h[2] : h[1]) : (s1 ? h[0] : n1));
endmodule
