// The CoCo 1/2 SAM register of the 1987 GIME, FFC0-FFDF: address decoding and the twelve set/clear pairs, read from
// the die (NOTES: "1987: V1 FOUND" and "THE A2 / A3 DECODER IS COMPLETE"). Uses gime_sambit of gime_regsel.v.

// A2, A3 -> one of four groups of numbers, outputs low when picked. Column 26 14175-14515.
module gime87_group (input a2, a3, output [3:0] g_n);
    assign g_n[0] = ~(~a3 & ~a2);     // row 14437 -> column 27: numbers 0-3
    assign g_n[1] = ~(~a3 &  a2);     // row 14367 -> column 19: 4-7
    assign g_n[2] = ~( a3 & ~a2);     // row 14332 -> column 32: 8-B
    assign g_n[3] = ~( a3 &  a2);     // row 14262 -> column 31: C-F
endmodule

// A0, A1 and an enable -> one of four numbers, outputs low when picked. Four copies: columns 27, 19, 32, 31.
// Numbers 2 and 3 are two NAND3s back to back that share one gate line; a third gate sits on number 2's own row, so number 3 takes NOT number 2
// in place of A0. That gives the same function as taking A0, whichever way the inner metal runs.
module gime87_numdec (input a0, a1, en_n, output [3:0] n);
    wire en = ~en_n;
    assign n[0] = ~(en & ~a1 & ~a0);  // -14
    assign n[1] = ~(en & ~a1 &  a0);  // +120
    assign n[2] = ~(en &  a1 & ~a0);  // +195
    assign n[3] = ~(en &  a1 & n[2]); // +335
endmodule

// c_n / d_n: strobes of FFC0-FFCF / FFD0-FFDF, low when selected.
// e = the CPU clock pin E, followed to the pad. rw = the R/W pin (high = read), followed to the pad too.
// A bit changes as soon as E goes high in a write cycle.
// Q has no part in it, unlike the palette and the mapper registers (gime87_palctl.v: E and Q both high).
// Order as in gime_sam: V0 V1 V2 F0 F1 F2 F3 F4 F5 F6 R1. ty = all-RAM (FFDE/FFDF).
module gime87_sam (input [15:0] a, input e, rw, reset_n, input [11:0] was, output [11:0] now, now_n);
    wire pg = &a[15:8] & a[7] & a[6] & ~a[5] & e & ~rw;
    wire c_n = ~(pg & ~a[4]);         // 32 18640 (NAND7), buffer 31 19758
    wire d_n = ~(pg &  a[4]);         // 32 18326 (NAND7), buffer 33 16135
    wire [3:0] g_n;  wire [15:0] n;
    gime87_group g (.a2(a[2]), .a3(a[3]), .g_n(g_n));
    gime87_numdec n03 (.a0(a[0]), .a1(a[1]), .en_n(g_n[0]), .n(n[3:0]));      // column 27
    gime87_numdec n47 (.a0(a[0]), .a1(a[1]), .en_n(g_n[1]), .n(n[7:4]));      // column 19
    gime87_numdec n8b (.a0(a[0]), .a1(a[1]), .en_n(g_n[2]), .n(n[11:8]));     // column 32
    gime87_numdec ncf (.a0(a[0]), .a1(a[1]), .en_n(g_n[3]), .n(n[15:12]));    // column 31
    //              even   odd                                                        set / clear cell
    gime_sambit v0 (n[0],  n[1],  c_n, reset_n, was[0],  now[0],  now_n[0]);    // 28 13928 / 13754
    gime_sambit v1 (n[2],  n[3],  c_n, reset_n, was[1],  now[1],  now_n[1]);    // 27 15466 / 15594
    gime_sambit v2 (n[4],  n[5],  c_n, reset_n, was[2],  now[2],  now_n[2]);    // 19 20176 / 19966
    gime_sambit f0 (n[6],  n[7],  c_n, reset_n, was[3],  now[3],  now_n[3]);    // 18 20564 / 20736
    gime_sambit f1 (n[8],  n[9],  c_n, reset_n, was[4],  now[4],  now_n[4]);    // 35 14348 / 14486
    gime_sambit f2 (n[10], n[11], c_n, reset_n, was[5],  now[5],  now_n[5]);    // 33 15502 / 15290
    gime_sambit f3 (n[12], n[13], c_n, reset_n, was[6],  now[6],  now_n[6]);    // 33 14908 / 15080
    gime_sambit f4 (n[14], n[15], c_n, reset_n, was[7],  now[7],  now_n[7]);    // 31 14346 / 14172
    gime_sambit f5 (n[0],  n[1],  d_n, reset_n, was[8],  now[8],  now_n[8]);    // 30 14870 / 14696
    gime_sambit f6 (n[2],  n[3],  d_n, reset_n, was[9],  now[9],  now_n[9]);    // 27 15852 / 15988
    gime_sambit r1 (n[8],  n[9],  d_n, reset_n, was[10], now[10], now_n[10]);   // 36 14314 / 14486: speed
    gime_sambit ty (n[14], n[15], d_n, reset_n, was[11], now[11], now_n[11]);   // 26 17072 / 17244: all-RAM
endmodule
