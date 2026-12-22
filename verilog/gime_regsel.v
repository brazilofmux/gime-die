// Which register a processor write reaches (1986 GIME, columns 12-17). Read from the die.
//
// Each register has its own 4-input NAND on A0-A3 (true or inverted). A NOR3 lets its low output through
// only while the page strobe is low and `rst` is low. The NOR3 outputs go to the clock buffers of the latches.
//
// Read, decoder to latch clock: FF90, FF91, FF94, FF95 (its low four bits), FF98, FF9A, FF9E, FF9F, FF22, FF23.
// Read, decoder only: numbers 9, B and C. FF99's clock has not been followed back to number 9.
// Not found: the decoder for number D (FF9D), and FF92 / FF93.
//
// Inferred names: `ph` (V 6523) and `q` (V 5220) are timing or read/write signals of unknown source.
// `rst` is the wire that also reaches the latches' clear pins. Some inverted address wires are named by use.

module gime_regsel (
    input  [15:0] a,
    input  ph, q, rst,
    output [15:0] wr9x,     // write clock for FF90 + n; bits not read are 0
    output wr22, wr23,      // write clocks for FF22 / FF23 (A4 is not looked at)
    output mmu_sel          // V 10729: the mapper takes its register number from A0-A3
);
    wire ff = &a[15:8];                                          // V 6797
    wire page9x_n = ~(ff & a[7] & ~a[6] & ~a[5] & a[4] & ph);    // V 7416, column 16 13261, NAND6
    wire page2x_n = ~(ff & ~a[7] & ~a[6] & a[5] & q);            // V 7873, column 16 12716, NAND5
    wire pageax_n = ~(ff & a[7] & ~a[6] & a[5] & q);             // V 7481, column 16 14565, NAND5

    wire n0 = ~(~a[3] & ~a[2] & ~a[1] & ~a[0]);   // column 16 11528
    wire n1 = ~(~a[3] & ~a[2] & ~a[1] &  a[0]);   // column 16 11311
    wire n4 = ~(~a[3] &  a[2] & ~a[1] & ~a[0]);   // column 16 11876
    wire n5 = ~(~a[3] &  a[2] & ~a[1] &  a[0]);   // column 16 10936
    wire n8 = ~( a[3] & ~a[2] & ~a[1] & ~a[0]);   // column 13 14993
    wire nA = ~( a[3] & ~a[2] &  a[1] & ~a[0]);   // column 13 15762
    wire nE = ~( a[3] &  a[2] &  a[1] & ~a[0]);   // column 15 12963
    wire nF = ~( a[3] &  a[2] &  a[1] &  a[0]);   // column 15 13171

    assign wr9x = { ~(nF | page9x_n | rst), ~(nE | page9x_n | rst), 3'b000, ~(nA | page9x_n | rst), 1'b0,
                    ~(n8 | page9x_n | rst), 2'b00, ~(n5 | page9x_n | rst), ~(n4 | page9x_n | rst), 2'b00,
                    ~(n1 | page9x_n | rst), ~(n0 | page9x_n | rst) };

    wire n22 = ~(~a[3] & ~a[2] & a[1] & ~a[0] & ph);   // column 15 12370
    wire n23 = ~(~a[3] & ~a[2] & a[1] &  a[0] & ph);   // column 15 11985
    assign wr22 = ~(n22 | page2x_n | rst);             // column 15 12810
    assign wr23 = ~(n23 | page2x_n | rst);             // column 15 12196

    assign mmu_sel = ~pageax_n;                        // column 13 13285, FFA0-FFBF
endmodule

// The chip's own copy of FF22 (CoCo 1/2 video mode). Like the PIA, FF22 is stored only while FF23 bit 2 is 1.
module gime_ff22 (input wr22, wr23, input [7:0] d, output reg [7:2] vdg);
    reg ddr;                                           // column 14 12795, data bit 2
    always @* if (wr23) ddr = d[2];
    wire clk = wr22 & ddr;                             // column 14 12502 -> V 9998
    always @* if (clk) vdg = d[7:2];                   // latches 99 111 100 103 98 97 = D7..D2
endmodule
