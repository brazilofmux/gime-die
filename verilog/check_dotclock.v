// From register bits to dot clock pulses. Counts the pulses in one full turn of the divider (16 half-periods of crystal/2) and
// compares with the documented modes: 512 and 640 pixels want 8 pulses, 256 and 320 want 4, 128 and 160 want 2, fewer want 1.
// CoCo 3: pixels = bytes per row * 8 / bits per pixel. CoCo 1/2: the VDG modes, with the SAM's V0 set as each mode needs.
module check_dotclock (input wire coco, bp, ag, v0, input wire [2:0] gm, input wire [4:0] ff99, output wire ok);
    wire txt, attr_en, graphics, cres1, sel14, sel7, sel3;
    wire [2:1] hres;
    gime_mode m (.coco(coco), .bp(bp), .ff99(ff99), .ag(ag), .gm(gm), .v0(v0), .text(txt), .attr_en(attr_en),
                 .graphics(graphics), .hres(hres), .cres1(cres1));
    gime_dotrate r (.hres(hres), .cres({cres1, attr_en}), .gfx(graphics), .txt(txt), .sel14(sel14), .sel7(sel7), .sel3(sel3));
    wire [15:0] d;
    genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : phase
        wire [3:0] n = i;
        gime_dotclock c (.f2(n[0]), .f1(n[1]), .t(n[2]), .n1(n[3]), .sel14(sel14), .sel7(sel7), .sel3(sel3), .dot(d[i]));
    end endgenerate
    reg [4:0] pulses; integer k;
    always @* begin pulses = 0; for (k = 0; k < 16; k = k + 1) pulses = pulses + d[k]; end

    reg [10:0] px; reg defined;
    always @* begin
        if (!coco) begin
            case (ff99[4:2]) 0: px = 16; 1: px = 20; 2: px = 32; 3: px = 40; 4: px = 64; 5: px = 80; 6: px = 128; default: px = 160; endcase
            px = (px << 3) >> ff99[1:0];
            if (!bp) px = ff99[4] ? 640 : 320;                      // 64/80 or 32/40 columns
            defined = !bp | (ff99[1:0] != 3 & px <= 640);           // CRES = 3 and more than 640 pixels are not documented
        end else begin
            case (gm) 0: px = 64; 7: px = 256; default: px = 128; endcase
            if (!ag) px = 256;                                      // 32 column text
            // CG1, RG1, RG2 and RG3 fetch 16 bytes per row (V0 = 1), the others 32. FF99 bit 4 must be 0: it is not gated off.
            defined = !ff99[4] & (!ag | v0 == (gm == 0 | gm == 1 | gm == 3 | gm == 5));
        end
    end
    wire [4:0] want = px >= 512 ? 8 : px >= 256 ? 4 : px >= 128 ? 2 : 1;
    assign ok = ~defined | (pulses == want);
endmodule
