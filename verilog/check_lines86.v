// The 1986's lines-per-row gates against the 1987's (whose table check_lines87.py proves), and the text shift register against
// the order seen on the 1987: empty cell, five dots, empty cell; zeros behind.
module check_lines86 (input coco, ag, load, input [2:0] v, gm, lpr, input [4:0] p, input [6:0] q, output ok);
    wire [2:0] c6, c7; wire [6:0] d;
    gime_lines   a (.coco3(~coco), .ag(ag), .v(v), .lpr(lpr), .code(c6));
    gime87_lines b (.coco(coco), .ag(ag), .v(v), .gm(gm), .lpr(lpr), .code(c7), .old1_n(), .old2_n());
    gime_textshift s (.load(load), .p(p), .q(q), .d(d));
    assign ok = c6 == c7 && d == (load ? {1'b0, p, 1'b0} : {q[5:0], 1'b0});
endmodule
