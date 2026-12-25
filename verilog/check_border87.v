// The documented colours (as in check_border.v), and the same colours as the 1986 gates.
module check_border87 (input border, coco, blank, input [5:0] palette, ff9a, input ag, gm2, gm1, css, output ok);
    wire framed = gm2 & ~gm1;
    wire [5:0] want = ag ? (css ? 6'h3f : 6'h12) : framed ? (css ? 6'h26 : 6'h12) : 6'h00;
    wire [5:0] rgb; wire bn, gln, ghn, rn, r, gh, gl, b;
    gime87_border u (border, coco, blank, palette, ff9a, ag, gm2, gm1, css, rgb);
    gime87_oldborder n (ag, gm2, gm1, css, r, gh, gl, b);
    gime_oldborder o (ag, gm2, gm1, css, bn, gln, ghn, rn);
    assign ok = rgb == (blank ? 6'h00 : border ? (coco ? want : ff9a) : palette) && {r, gh, gl, b} == ~{rn, ghn, gln, bn};
endmodule
