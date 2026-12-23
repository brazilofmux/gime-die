// One CPU cycle in quarters: 0 = E and Q low, 1 = Q high, 2 = both high, 3 = E high only.
// Assumed: the array takes the CPU's data for as long as wr is high, and that data is already valid.
module check_palctl87 (input rw, t, input [5:0] old, data, output ok);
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
    assign ok = ca == (t ? 4'b1110 : 4'b0000) && c1 == old && c2 == fin && c3 == fin
             && wr == (t && !rw ? 4'b0100 : 4'b0000);   // the write ends when Q falls
endmodule
