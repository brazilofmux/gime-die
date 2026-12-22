// Test only, not chip logic. FF99 in CoCo 1/2 mode, against a hardware observation by Robert Gault on a 1986 GIME
// (https://nickmarentes.com/ProjectArchive/256mode.html): in PMODE 4, HRES = 1xx makes only bit 7 of each screen byte count,
// HRES = 0xx does nothing, and setting the SAM's video bits (FFC1, FFC3, FFC5) cures it.
// What the gates give: 7.16 MHz dots with HRES2 off, 1.79 MHz (four times too slow) with it on, 14.3 MHz with it on and V0 set.
module check_ff99old (input wire [4:0] ff99, input wire bp, v0, output wire ok);
    wire g, t, c, cr1, s14, s7, s3; wire [2:1] h;
    gime_mode m (.coco(1'b1), .bp(bp), .ff99(ff99), .ag(1'b1), .gm(3'd7), .v0(v0), .coco3(), .text(t), .attr_en(c), .graphics(g), .hres(h), .cres1(cr1));
    gime_dotrate r (.hres(h), .cres({cr1, c}), .gfx(g), .txt(t), .sel14(s14), .sel7(s7), .sel3(s3));
    wire [2:0] want = ff99[4] ? (v0 ? 3'b100 : 3'b000) : (v0 ? 3'b001 : 3'b010);   // 14.3, 7.16, 3.58; none = 1.79
    assign ok = {s14, s7, s3} == want;
endmodule
