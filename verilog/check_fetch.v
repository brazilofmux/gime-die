// Test only, not chip logic. Over 128 crystal clocks (8 slots): slots picked x 2 bytes = the bytes the mode needs, for every register
// setting except HRES2 on in CoCo 1/2 mode. Needed bytes = register loads (gime_load), twice that in text with attributes.
module check_fetch (input wire coco, bp, ag, v0, input wire [2:0] gm, input wire [4:0] ff99, output wire ok);
    wire txt, c, g, cr1; wire [2:1] h;
    gime_mode m (.coco(coco), .bp(bp), .ff99(ff99), .ag(ag), .gm(gm), .v0(v0), .coco3(), .text(txt), .attr_en(c), .graphics(g), .hres(h), .cres1(cr1));
    wire [7:0] s1, s3; wire [15:0] l; genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : p
        wire [3:0] n = i;
        gime_load u (.pulse_n(1'b0), .n1(n[0]), .c32(n[1]), .c64(n[2]), .hres(h), .gfx(g), .txt(txt), .load(l[i]));
        if (i % 2 == 0) gime_fetch f (.c32(n[1]), .c64(n[2]), .c128(n[3]), .hres(h), .attr(c), .gfx(g), .txt(txt), .slot1(s1[i/2]), .slot3(s3[i/2]));
    end endgenerate
    reg [4:0] loads; reg [3:0] slots; integer k;
    always @* begin loads = 0; slots = 0;
        for (k = 0; k < 16; k = k + 1) loads = loads + l[k];
        for (k = 0; k < 8; k = k + 1) slots = slots + (s1[k] | s3[k]); end
    wire [5:0] need = (txt & c) ? loads * 2 : loads;
    assign ok = (coco & ff99[4]) | (slots * 2 == need);
endmodule
