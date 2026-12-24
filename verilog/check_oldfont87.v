module check_oldfont87 (input wire coco3, ag, input wire [1:0] gm, input wire [6:5] s, r, output wire ok);
    wire [2:0] x, y;
    gime_oldfont   a (.coco3(coco3), .ag(ag), .gm(gm), .s(s), .r(r), .font6(x[2]), .font5(x[1]), .invert(x[0]));
    gime87_oldfont b (.coco3(coco3), .ag(ag), .gm(gm), .s(s), .r(r), .font6(y[2]), .font5(y[1]), .invert(y[0]));
    assign ok = x == y;
endmodule
