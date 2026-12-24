// The low half of the video address (A1-A8, the row address of the RAM chips) in the visible line and in blanking. 1986 GIME.
// vis = V 6517, the blanking latch (column 17 18110): 1 in the visible part of the line, 0 in blanking.
// READ: four two-way switches (type 150): A5 column 16 13497-13682, A6 column 11 13941-14116, A7 column 12 14671-14846, A8 column 12 15614-15788.
//   Select pin = V 6517 on all four. Input 1 = the adder's sum. Input 0 = one of the low four bits of the scan-line counter: A5 b1, A6 b2, A7 b3, A8 b0.
// READ: the A3 row start is held at 0 in blanking by an AND2 (column 17 15597, 15667 -> 15702 = V 5297).
// The 1987 is the same: line counter b1, b2, b3, b0 on A5-A8, select = signal E (1 = visible), ANDs on A3 and A4.
// READ (2026-12-24): the same AND for A4: column 11 14936, 15059 = V 6517, 14989 = row start, output 14952. GATE_A4 = 0 leaves it out.
module gime_vlow #(parameter GATE_A4 = 1)
    (input wire vis, input wire [3:0] line, input wire [18:3] start, input wire [7:1] x, output wire [8:1] a);
    wire [18:1] sum;
    wire [18:3] st = {start[18:5], start[4] & (vis | (GATE_A4 == 0)), start[3] & vis};
    gime_vsum adder(st, x, sum);
    assign a[4:1] = sum[4:1];
    assign a[5] = vis ? sum[5] : line[1];
    assign a[6] = vis ? sum[6] : line[2];
    assign a[7] = vis ? sum[7] : line[3];
    assign a[8] = vis ? sum[8] : line[0];
endmodule

// The clock of the FF9F counter: a four-way selector (type 56, column 2 16297-16681, output 16614) picks one divider stage, then an inverter (column 3 16543 -> 16644).
// Its two selects are the row length code of gime_vsel.v, each ANDed with vis (type 260, column 3: Q 21324 -> 21219, P 21464 -> 21358; shared input 21254 = 21394 = V 6517).
// So in blanking both selects are 0 and the counter takes CK/16, the fastest rate, in every mode.
// The 1987 has the same circuit (selector column 11 11118, AND2s 11 10944 and 10 11536, shared input = signal E = visible). There the clock goes to all
// stages of the counter at once; on the 1986 only to the first, and the rest ripple.
module gime_xclk(input wire vis, p, q, input wire [6:0] div, output wire step_clk);   // div[3] = CK/16 ... div[6] = CK/128
    wire s1 = q & vis, s2 = p & vis;
    wire a = s1 ? ~div[6] : div[5];                             // pins +35 (V 23228), +105 (V 22612)
    wire b = s1 ?  div[4] : div[3];                             // pins +140 (V 22643), +175 (V 23257 = N1 through a buffer)
    assign step_clk = ~(s2 ? a : b);
endmodule
