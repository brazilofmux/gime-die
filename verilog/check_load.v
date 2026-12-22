// Test only, not chip logic. Counts register loads in 64 crystal clocks (8 ring pulses) in every documented mode.
// A row lasts 1024 crystal clocks for the 16/32/64/128 byte widths and 1280 for 20/40/80/160, so one load per byte means
// 1, 2, 4 or 8 loads per 64 clocks. Second test: pixels per byte = dot clocks between loads.
// The load count is checked for all 32 values of FF99 in CoCo 3 mode. The pixel test leaves out CRES = 3, more than 640 pixels, and
// 16 colours in 16 or 20 bytes. Neither covers HRES2 on in CoCo 1/2 mode (see NOTES.md).
module check_load (input wire coco, bp, ag, v0, input wire [2:0] gm, input wire [4:0] ff99, output wire ok);
    wire txt, c, g, cr1, s14, s7, s3; wire [2:1] h;
    gime_mode m (.coco(coco), .bp(bp), .ff99(ff99), .ag(ag), .gm(gm), .v0(v0), .coco3(), .text(txt), .attr_en(c), .graphics(g), .hres(h), .cres1(cr1));
    gime_dotrate r (.hres(h), .cres({cr1, c}), .gfx(g), .txt(txt), .sel14(s14), .sel7(s7), .sel3(s3));
    wire [7:0] l, idle; genvar i;
    generate for (i = 0; i < 8; i = i + 1) begin : p
        wire [2:0] n = i;
        gime_load u (.pulse_n(1'b0), .n1(n[0]), .c32(n[1]), .c64(n[2]), .hres(h), .gfx(g), .txt(txt), .load(l[i]));
        gime_load v (.pulse_n(1'b1), .n1(n[0]), .c32(n[1]), .c64(n[2]), .hres(h), .gfx(g), .txt(txt), .load(idle[i]));
    end endgenerate
    reg [3:0] loads; integer k;
    always @* begin loads = 0; for (k = 0; k < 8; k = k + 1) loads = loads + l[k]; end
    wire [5:0] dots = s14 ? 32 : s7 ? 16 : s3 ? 8 : 4;              // dot clocks in 64 crystal clocks
    wire v16 = gm == 0 | gm == 1 | gm == 3 | gm == 5;               // CoCo 1/2 modes that need V0 = 1 (16 bytes)
    reg [3:0] want, ppb; reg known, fits;
    always @* begin
        if (!coco) begin
            want = bp ? (4'd1 << ff99[4:3]) : (ff99[4] ? 4 : 2);    // text: characters
            ppb = bp ? (4'd8 >> ff99[1:0]) : 8;
            known = 1;
            // no dot rate is slow enough for 16 colours in 16 or 20 bytes (32 or 40 pixels), or fast enough above 640
            fits = !bp | (ff99[1:0] != 3 & !(ff99[4:3] == 3 & ff99[1:0] == 0) & !(ff99[4:3] == 0 & ff99[1:0] == 2));
        end else begin
            want = !ag ? 2 : v16 ? 1 : 2;
            ppb = !ag ? 8 : (gm == 7 | gm == 1 | gm == 3 | gm == 5) ? 8 : 4;
            known = !ff99[4] & (!ag | v0 == v16); fits = known;
        end
    end
    assign ok = idle == 0 & (~known | (loads == want & (~fits | dots == loads * ppb)));
endmodule
