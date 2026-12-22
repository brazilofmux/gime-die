// Counts dot clock pulses in 16 crystal/2 half-periods (one full turn of the divider) and compares with the documented modes.
// px = bytes per row * 8 / bits per pixel. 512 and 640 want 8 pulses, 256 and 320 want 4, 128 and 160 want 2, fewer want 1.
module check_dotclock (input wire [2:0] hres, input wire [1:0] cres, input wire txt, output wire ok);
    wire sel14, sel7, sel3;
    gime_dotrate r (.hres(hres[2:1]), .cres(cres), .gfx(~txt), .txt(txt), .sel14(sel14), .sel7(sel7), .sel3(sel3));
    wire [15:0] d;
    genvar i;
    generate for (i = 0; i < 16; i = i + 1) begin : phase
        wire [3:0] n = i;
        gime_dotclock c (.f2(n[0]), .f1(n[1]), .t(n[2]), .n1(n[3]), .sel14(sel14), .sel7(sel7), .sel3(sel3), .dot(d[i]));
    end endgenerate
    reg [4:0] pulses; integer k;
    always @* begin pulses = 0; for (k = 0; k < 16; k = k + 1) pulses = pulses + d[k]; end

    reg [10:0] px;
    always @* begin
        case (hres) 0: px = 16; 1: px = 20; 2: px = 32; 3: px = 40; 4: px = 64; 5: px = 80; 6: px = 128; default: px = 160; endcase
        px = (px << 3) >> cres;
        if (txt) px = hres[2] ? 640 : 320;                          // 64/80 or 32/40 columns
    end
    wire defined = txt | (cres != 3 & px <= 640);                   // CRES = 3 and more than 640 pixels are not documented
    wire [4:0] want = px >= 512 ? 8 : px >= 256 ? 4 : px >= 128 ? 2 : 1;
    assign ok = ~defined | (pulses == want);
endmodule
