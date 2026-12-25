// Which register a processor write or read reaches on the 1987 GIME, read from the die. NOTES.md "THE 1987 REGISTER WRITES".
//
// Built differently from the 1986 and proved to do the same (check_regsel87.py). The 1986 gives every number its own NAND4 and every register a NOR3 with NOT E;
// here A2/A3 pick one of four groups (cell 26 14175), four identical cells pick one of four numbers in each (27 15045, 19 20495, 32 14387, 31 14630), and
// ONE gate for the whole page (25 17286) holds the timing: `x` is low only while FF90-FF9F is written with E high. Each register is a NOR2 of x and its number.
// The strobes on the die are low when written (an inverter follows each NOR2); here they are high.
module gime87_regsel (
    input [15:0] a, input e, rw,       // pin E; R/W high = read
    output [15:0] wr9x,                // write clock of FF90 + n; there is no gate for 6, 7 and B
    output wr22, wr23, rd92, rd93
);
    wire e_n = ~e, r_n = ~rw;
    wire ff = &a[15:8];                                              // 28 16338
    wire p9_n = ~(ff &  a[7] & ~a[6] & ~a[5] &  a[4]);               // 32 19190, address only
    wire p2_n = ~(ff & ~a[7] & ~a[6] &  a[5] & ~a[4]);               // 32 18946
    wire x = e_n | p9_n | rw;                                        // 25 17286, a NOR3 and an inverter
    wire [3:0] g_n; wire [15:0] n;                                   // low when picked; both modules are in gime87_sam.v, the SAM bits use them too
    gime87_group grp (.a2(a[2]), .a3(a[3]), .g_n(g_n));
    gime87_numdec d0 (.a0(a[0]), .a1(a[1]), .en_n(g_n[0]), .n(n[3:0])),   d4 (.a0(a[0]), .a1(a[1]), .en_n(g_n[1]), .n(n[7:4])),
                  d8 (.a0(a[0]), .a1(a[1]), .en_n(g_n[2]), .n(n[11:8])),  dc (.a0(a[0]), .a1(a[1]), .en_n(g_n[3]), .n(n[15:12]));
    assign wr9x = { ~(x | n[15]),      // 31 15082
                    ~(x | n[14]),      // 28 14278
                    ~(x | n[13]),      // 35 14242
                    ~(x | n[12]),      // 33 14800
                    1'b0,
                    ~(x | n[10]),      // 33 14696
                    ~(x | n[9]),       // 36 14034
                    ~(x | n[8]),       // 36 14208
                    2'b00,
                    ~(x | n[5]),       // 18 18712
                    ~(x | n[4]),       // 18 18572
                    ~(x | n[3]),       // 19 18782
                    ~(x | n[2]),       // 20 19478
                    ~(x | n[1]),       // 30 15466
                    ~(x | n[0]) };     // 30 15012
    assign wr22 = ~(e_n | p2_n | (rw | n[2]));                       // 26 16896, OR2 25 16930. Then gated by FF23 bit 2 (25 15084)
    assign wr23 = ~(e_n | p2_n | (rw | n[3]));                       // 25 16584, OR2 25 16756
    assign rd92 = ~(e_n | p9_n | (r_n | n[2]));                      // 24 17808, OR2 24 17524
    assign rd93 = ~(e_n | p9_n | (r_n | n[3]));                      // 24 18610, OR2 25 17104
endmodule
