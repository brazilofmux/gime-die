// One CPU cycle in quarters: 0 = E and Q low, 1 = Q high, 2 = both high, 3 = E high only.
// Assumed: the array takes the CPU's data for as long as wr is high, and that data is already valid.
module check_palctl87 (input rw, t, input [5:0] old, data, input [15:0] a, input e, q, output ok);
    wire [3:0] ca, wr;
    genvar p;
    generate for (p = 0; p < 4; p = p + 1) begin : ph
        gime87_palctl u (.e(p >= 2), .q(p == 1 || p == 2), .rw(rw), .t(t), .e2(1'b0), .cpu_addr(ca[p]), .rd(), .wr(wr[p]));
    end endgenerate
    // the entry's colour in each quarter
    wire [5:0] c0 = wr[0] ? data : old;
    wire [5:0] c1 = wr[1] ? data : c0;
    wire [5:0] c2 = wr[2] ? data : c1;
    wire [5:0] c3 = wr[3] ? data : c2;
    wire [5:0] fin = (t && !rw) ? data : old;
    // the mark lasts 3 quarters; a write shows the old colour for the first, the new one for the other two
    // addresses: palette FFB0-FFBF, MMU registers FFA0-FFAF; the MMU is written while E and Q are both high
    wire pal, map, mrd, mwr;
    gime87_arraysel s (.a(a), .pal(pal), .map(map));
    gime87_mapctl m (.e(e), .q(q), .rw(rw), .map(map), .rd(mrd), .wr(mwr));
    wire good = pal == (a >= 16'hFFB0 && a <= 16'hFFBF) && map == (a >= 16'hFFA0 && a <= 16'hFFAF)
             && mwr == (map && e && q && !rw) && mrd == (map && e && q && rw);
    assign ok = good && ca == (t ? 4'b1110 : 4'b0000) && c1 == old && c2 == fin && c3 == fin
             && wr == (t && !rw ? 4'b0100 : 4'b0000);   // the write ends when Q falls
endmodule
