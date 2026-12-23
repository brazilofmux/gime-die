// GIME (1987) composite video: hue, grey, active and level gates. NOTES.md "THE 1987 COMPOSITE IS READ".
// Same function as the 1986 (check_composite87 proves it), but the hue is picked by two 8-way selectors and a
// 2-way switch where the 1986 has fifteen 5-input NANDs.
//
// NOT read, so inputs here or taken from the 1986:
//  - the latch behind burst_win; mono's latch is column 37 14114, data D4, same strobe as bpi's; bpi's latch is column 37 14664, whose data
//    wire is followed to D5; that its register is FF98 is by use (Luc Dion's test of FF98 bit 5 on both chips),
//  - whether the burst takes T5 or its inverse, relative to the hues (the wire at the XOR is NOT T5),
//    (the phase line's clock IS read: V 17230 <- driver 10 9650 <- the crystal/8 stage 13 6291, 3.58 MHz)
//  - inversions through the selectors and the switch (the same for all hues, so they cannot mix hues up).

module gime87_mux8 (input [2:0] s, input [7:0] d, output y);
    assign y = d[s];                 // read transistor by transistor earlier (tools/mux87.py)
endmodule

module gime87_composite (
    input [7:0] line,                // line[k] = latch T(k+1): 8 8687, 8 8938, 7 7466, 7 7752, 9 8031, 9 8310, 9 8589, 8 8408
    input [5:0] pal, input mono, bpi, burst_win, blank, csync,
    output a, b, c);
    // each latch gives its true output (rows +86 of a flipped type 328) and its inverse (+16)
    wire [7:0] t = line, n = ~line;
    wire lo, hi;
    // column 7 8050, output 8064. Pins 8587 (level not known), 8694, 8728, 8834, 8900, 8975, 9004, 9148
    gime87_mux8 m0 (pal[2:0], {t[0], n[7], n[6], n[5], n[4], n[3], n[2], 1'b0}, lo);
    // column 8 7283, output 7297. Pins 7820, 7927, 7961, 8067, 8133, 8208, 8237, 8381
    gime87_mux8 m1 (pal[2:0], {n[1], n[0], t[7], t[6], t[4], t[3], t[2], t[1]}, hi);
    wire chroma = pal[3] ? hi : lo;                       // switch 9 7848, select V 16174 = D3

    wire hue0   = ~(pal[0] | pal[1] | pal[2]);            // NOR3 12 8068
    wire hue0_n = ~(hue0 & ~pal[3]);                      // NAND3 11 8432 (third input 8482 not named)
    wire all1_n = ~&pal;                                  // NAND6 12 8278
    wire mono_n = ~mono;                                  // V 20022
    wire grey   = ~(hue0_n & all1_n & mono_n);            // NAND3 12 8536, output 8656
    wire col    = ~grey;                                  // inverter 11 4730
    wire active = ~(csync | blank);                       // NOR2 10 10386, output 10438 = V 17478
    wire burst_on_n = ~(burst_win & mono_n);              // NAND2 11 8222
    wire burst_on   = ~burst_on_n;                        // inverter 11 6508
    wire burst      = line[4] ^ bpi;                      // XOR column 10 8995 (9076, 9181), out 9006; NOTES "THE 1987 BURST GATE"
    wire i1 = pal[5], i0 = pal[4], i1_n = ~i1, i0_n = ~i0; // inverters 11 5498, 11 5114

    // a: seven-input NAND 11 6230-6500 -> V 18364 -> 12486 -> V 20208
    assign a = ~&{ ~(active & grey & i1 & i0),            // 11 5742
                   ~(burst & burst_on),                   // 10 7488
                   ~(blank & burst_on_n & ~csync),        // 10 10526
                   ~(active & grey & i1_n),               // 11 5360
                   ~(active & col & i1 & i0_n),           // 11 5568
                   ~(active & col & i1_n & i0),           // 11 4554
                   ~(chroma & i0 & i1 & col & active) };  // 10 7792
    // b: five-input NAND 11 6590 -> V 18548 -> 5375
    assign b = ~&{ burst_on_n,
                   ~(active & grey & i0),                 // 10 7348
                   ~(active & col & i1),                  // 11 7140
                   ~(active & col & i1_n & i0_n),         // 11 4940
                   ~(active & grey & i1 & i0_n) };        // 11 6056
    // c: three-input NAND 10 10656 -> V 17910 -> 12905 -> V 19421
    assign c = ~&{ ~(active & grey & i1),                 // 10 9828
                   ~(active & i1 & i0),                   // 10 10108
                   ~(active & col & chroma) };            // 10 8014
endmodule

// To the CVIDEO pad (16908, 1190): one strong inverter (type 156) each.
module gime87_composite_drv (input a, b, c, output pad_left, pad_mid, pad_right);
    assign pad_left  = ~a;  // 35 13556, out 13631 -> V 19676 -> 12837 -> V 21164 -> 2246
    assign pad_mid   = ~b;  // 10 5196, out 5270 -> V 17502 -> 2500
    assign pad_right = ~c;  // 35 13348, out 13422 -> V 19607 -> 12905 / 12875 -> V 21137 -> 2281
endmodule
