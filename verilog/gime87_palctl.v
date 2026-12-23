// Palette control of the 1987 GIME: address select, read control and write strobe, read from the die
// (NOTES: "THE PALETTE'S WRITE SIGNAL"). E and Q are the CPU clock pins, rw the R/W pin (high = read).
// t  = address FFB0-FFBF (its gates are read elsewhere in NOTES).
// e2 = outside the picture AND FF91 bit 2 (undocumented).
module gime87_palctl (input e, q, rw, t, e2, output cpu_addr, rd, wr);
    assign cpu_addr = t & (e | q);           // the CPU's A0-A3 address the palette: the mark on the screen
    wire m  = ~(e & q & t);                  // 24 17210
    wire ws = ~(m | rw);                     // 19 13720
    assign wr = ~(~ws);                      // 19 13826 and 19 13894, row 13951
    assign rd = ~(m | ~rw) | e2;             // 17 13858, 19 13474
endmodule
