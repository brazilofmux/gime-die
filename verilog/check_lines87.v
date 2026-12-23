// CoCo 1/2: one code for text, one for each group of SAM V bits. CoCo 3: the FF98 code goes through unchanged.
// Lines in the comments: the old SAM's table; that the codes give these counts is inferred (see gime87_lines.v).
// The four-colour terms are compared with the 1986 ones of gime_mode.v.
module check_lines87 (input coco, ag, input [2:0] v, gm, lpr, output ok);
    wire [2:0] code; wire o1, o2;
    gime87_lines u (.coco(coco), .ag(ag), .v(v), .gm(gm), .lpr(lpr), .code(code), .old1_n(o1), .old2_n(o2));
    reg [2:0] want;
    always @* begin
        if (!coco) want = lpr;
        else if (!ag) want = 3'd6;                         // 12 lines
        else case (v)
            3'd0, 3'd1, 3'd2: want = 3'd2;                 // 3 lines (the old SAM: 12 for V = 0)
            3'd3, 3'd4:       want = 3'd1;                 // 2 lines
            default:          want = 3'd0;                 // 1 line
        endcase
    end
    wire attr;                                             // 1986, with FF99 bit 0 off
    gime_mode m (.coco(coco), .bp(1'b0), .ff99(5'd0), .ag(ag), .gm(gm), .v0(v[0]), .coco3(), .text(),
                 .attr_en(attr), .graphics(), .hres(), .cres1());
    assign ok = code == want && attr == ~(o1 & o2);
endmodule
