// Which register a processor write reaches (1986 GIME, columns 12-17). Read from the die.
//
// Each register has its own 4-input NAND on A0-A3 (true or inverted). A NOR3 lets its low output through
// only while the page strobe is low and `wr_n` is low. The NOR3 outputs go to the clock buffers of the latches.
// The same NANDs also serve the SAM bits at FFC0-FFDF (gime_sam below).
//
// Read, decoder to latch clock: FF90-FF94, FF95 (its low four bits), FF98-FF9A, FF9C-FF9F, FF22, FF23.
// Not found: FF95 bits 4-7. FF9B has no register: number B only serves the SAM.
//
// The timing is read to the pins (NOTES: "WHEN THE 1986 TAKES A REGISTER WRITE"):
// - every write clock's NOR3 takes NOT E (column 12 11631, a strong inverter of the E wire), so a clock is high only while E is high;
// - R/W (high = read) enters the page and number gates, inverted by column 17 12783 (V 6523);
// - V 5220 / V 6102, once thought a timing signal, is NOT A4 (inverter column 17 12340).
// Some inverted address wires are named by use.

module gime_regsel (
    input  [15:0] a,
    input  e, rw,           // pin E, and the R/W pin (high = read)
    output [15:0] wr9x,     // write clock for FF90 + n; bits not read are 0
    output wr22, wr23,      // write clocks for FF22 / FF23
    output mmu_sel,         // V 10729: the mapper takes its register number from A0-A3 (FFA0-FFAF, address only)
    output pal_sel          // V 17313: the palette takes its register number from A0-A3 (address only, no timing input)
);
    wire ff = &a[15:8];                                          // V 6797
    wire ph = ~rw;                                               // V 6523, column 17 12783
    wire wr_n = ~e;                                              // V 8492 / V 11047, column 12 11631
    wire page9x_n = ~(ff & a[7] & ~a[6] & ~a[5] & a[4] & ph);    // V 7416, column 16 13261, NAND6
    wire page2x_n = ~(ff & ~a[7] & ~a[6] & a[5] & ~a[4]);            // V 7873, column 16 12716, NAND5
    wire pageax_n = ~(ff & a[7] & ~a[6] & a[5] & ~a[4]);             // V 7481, column 16 14565, NAND5

    wire n0 = ~(~a[3] & ~a[2] & ~a[1] & ~a[0]);   // column 16 11528
    wire n1 = ~(~a[3] & ~a[2] & ~a[1] &  a[0]);   // column 16 11311
    wire n2 = ~(~a[3] & ~a[2] &  a[1] & ~a[0]);   // column 14 14432
    wire n3 = ~(~a[3] & ~a[2] &  a[1] &  a[0]);   // column 14 14641, NOR3 column 10 14920
    wire n4 = ~(~a[3] &  a[2] & ~a[1] & ~a[0]);   // column 16 11876
    wire n5 = ~(~a[3] &  a[2] & ~a[1] &  a[0]);   // column 16 10936
    wire n8 = ~( a[3] & ~a[2] & ~a[1] & ~a[0]);   // column 13 14993
    wire n9 = ~( a[3] & ~a[2] & ~a[1] &  a[0]);   // column 13 14819
    wire nA = ~( a[3] & ~a[2] &  a[1] & ~a[0]);   // column 13 15762
    wire nC = ~( a[3] &  a[2] & ~a[1] & ~a[0]);   // column 16 11702
    wire nD = ~( a[3] &  a[2] & ~a[1] &  a[0]);   // column 12 14892
    wire nE = ~( a[3] &  a[2] &  a[1] & ~a[0]);   // column 15 12963
    wire nF = ~( a[3] &  a[2] &  a[1] &  a[0]);   // column 15 13171

    assign wr9x = { ~(nF | page9x_n | wr_n), ~(nE | page9x_n | wr_n), ~(nD | page9x_n | wr_n), ~(nC | page9x_n | wr_n),
                    1'b0, ~(nA | page9x_n | wr_n), ~(n9 | page9x_n | wr_n), ~(n8 | page9x_n | wr_n),
                    2'b00, ~(n5 | page9x_n | wr_n), ~(n4 | page9x_n | wr_n),
                    ~(n3 | page9x_n | wr_n), ~(n2 | page9x_n | wr_n), ~(n1 | page9x_n | wr_n), ~(n0 | page9x_n | wr_n) };

    wire n22 = ~(~a[3] & ~a[2] & a[1] & ~a[0] & ph);   // column 15 12370
    wire n23 = ~(~a[3] & ~a[2] & a[1] &  a[0] & ph);   // column 15 11985
    assign wr22 = ~(n22 | page2x_n | wr_n);             // column 15 12810
    assign wr23 = ~(n23 | page2x_n | wr_n);             // column 15 12196

    assign mmu_sel = ~pageax_n;                        // column 13 13285, FFA0-FFAF
    wire pagebx_n = ~(ff & a[7] & ~a[6] & a[5] & a[4] & a[4]);   // V 7625, column 16 12080, NAND6 with A4 on two inputs
    assign pal_sel = ~pagebx_n;                        // column 12 11222, FFB0-FFBF
endmodule

// Read selects of the interrupt registers: numbers from NAND5s column 17 11797 and 12041 (R/W on one input each),
// then NOR3s column 17 11478 and 11350 with the page and NOT E. The page gates (column 17 10896 / 11106) are by use.
module gime_irqsel (input [15:0] a, input e, rw, output rd92, rd93);
    wire page_n = ~(a[15:4] == 12'hFF9);
    wire n2 = ~(~a[3] & ~a[2] & a[1] & ~a[0] & rw);
    wire n3 = ~(~a[3] & ~a[2] & a[1] &  a[0] & rw);
    assign rd92 = ~(n2 | page_n | ~e);
    assign rd93 = ~(n3 | page_n | ~e);
endmodule

// The chip's own copy of FF22 (CoCo 1/2 video mode). Like the PIA, FF22 is stored only while FF23 bit 2 is 1.
module gime_ff22 (input wr22, wr23, input [7:0] d, output reg [7:2] vdg);
    reg ddr;                                           // column 14 12795, data bit 2
    always @* if (wr23) ddr = d[2];
    wire clk = wr22 & ddr;                             // column 14 12502 -> V 9998
    always @* if (clk) vdg = d[7:2];                   // latches 99 111 100 103 98 97 = D7..D2
endmodule

// One SAM bit: a write to the even address clears it, a write to the odd one sets it. The data does not matter.
// Cross-coupled OAI21 (set) and OAI211 (clear), as in column 14 11733-12035. Written as one settled step.
module gime_sambit (input n_even, n_odd, page_n, reset_n, input was, output bit_o, output bit_n);
    wire s0 = ~((n_odd | page_n) & ~was);
    wire c0 = ~((n_even | page_n) & s0 & reset_n);
    assign bit_o = ~((n_odd | page_n) & c0);
    assign bit_n = ~((n_even | page_n) & bit_o & reset_n);
endmodule

// The SAM bits found so far. c_n / d_n: page strobes, low for FFC0-FFCF / FFD0-FFDF.
module gime_sam (input [15:0] a, input e, rw, reset_n, input [10:0] was, output [10:0] now, output [10:0] now_n);
    wire pg = &a[15:8] & a[7] & a[6] & ~a[5] & ~rw & e;          // both gates take R/W and E
    wire c_n = ~(pg & ~a[4]);                       // column 15 13823, NAND8 (NOT A4 on two inputs)
    wire d_n = ~(pg &  a[4]);                       // V 8204, column 15 14987, NAND8 (A4 on two inputs)
    wire [15:0] n = ~(16'd1 << a[3:0]);             // the decoders of gime_regsel (6 and 7 not found)
    gime_sambit v0 (n[0],  n[1],  c_n, reset_n, was[0],  now[0],  now_n[0]);    // column 15 10228, 10484
    gime_sambit v1 (n[2],  n[3],  c_n, reset_n, was[1],  now[1],  now_n[1]);    // column 13 13493, column 14 13057
    gime_sambit v2 (n[4],  n[5],  c_n, reset_n, was[2],  now[2],  now_n[2]);    // column 15 9681, 9844
    gime_sambit f0 (n[6],  n[7],  c_n, reset_n, was[3],  now[3],  now_n[3]);    // column 7 18295 (numbers not traced)
    gime_sambit f1 (n[8],  n[9],  c_n, reset_n, was[4],  now[4],  now_n[4]);    // column 13 14597 (set side by pattern)
    gime_sambit f2 (n[10], n[11], c_n, reset_n, was[5],  now[5],  now_n[5]);    // column 10 15095, column 11 15336
    gime_sambit f3 (n[12], n[13], c_n, reset_n, was[6],  now[6],  now_n[6]);    // column 11 14511, 14779
    gime_sambit f4 (n[14], n[15], c_n, reset_n, was[7],  now[7],  now_n[7]);    // column 15 17466, 18478
    gime_sambit f5 (n[0],  n[1],  d_n, reset_n, was[8],  now[8],  now_n[8]);    // column 14 11733, 11883
    gime_sambit f6 (n[2],  n[3],  d_n, reset_n, was[9],  now[9],  now_n[9]);    // column 14 12188, 12325
    gime_sambit r1 (n[8],  n[9],  d_n, reset_n, was[10], now[10], now_n[10]);   // column 11 14163, 14324: speed, by elimination
endmodule
