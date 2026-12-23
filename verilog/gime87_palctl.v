// Palette control of the 1987 GIME: address select, read control and write strobe, read from the die
// (NOTES: "THE PALETTE'S WRITE SIGNAL"). E and Q are the CPU clock pins, rw the R/W pin (high = read).
// t  = address FFB0-FFBF (its gates are read elsewhere in NOTES).
// e2 = CPU read AND FF91 bit 2 (undocumented). Until 23 December 2026 this said "outside the picture": a false join.
module gime87_palctl (input e, q, rw, t, e2, output cpu_addr, rd, wr);
    assign cpu_addr = t & (e | q);           // the CPU's A0-A3 address the palette: the mark on the screen
    wire m  = ~(e & q & t);                  // 24 17210
    wire ws = ~(m | rw);                     // 19 13720
    assign wr = ~(~ws);                      // 19 13826 and 19 13894, row 13951
    assign rd = ~(m | ~rw) | e2;             // 17 13858, 19 13474
endmodule

// Which addresses reach the two arrays (strong inverters after two five-input gates of the same decoder bank).
module gime87_arraysel (input [15:0] a, output pal, map);
    wire ff = &a[15:8];                                      // 28 16338
    assign pal = ~(~(ff & a[7] & ~a[6] & a[5] &  a[4]));     // 36 20272, 36 20145
    assign map = ~(~(ff & a[7] & ~a[6] & a[5] & ~a[4]));     // 33 19548, 31 18746
endmodule
// The mapper's twin of gime87_palctl: 24 17386, 19 13614, 17 13754. No FF91 bit in its read control.
module gime87_mapctl (input e, q, rw, map, output rd, wr);
    wire m = ~(e & q & map);
    assign wr = ~(m | rw);
    assign rd = ~(m | ~rw);
endmodule
