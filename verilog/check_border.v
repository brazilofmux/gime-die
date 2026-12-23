// The documented colours: FF9A in CoCo 3 mode; in CoCo 1/2 mode green 12 or buff 3F round graphics, black round text,
// and with GM2 = 1, GM1 = 0 a green (12) or orange (26) border round text. Blanking always gives black.
// Red in CoCo 1/2 mode is not read: its input is given the value the documented colours need.
module check_border(input [5:0] ff9a, input coco, ag, gm2, gm1, css, hblank, vblank, hborder, vborder, output ok);
  wire framed = gm2 & ~gm1;
  wire [5:0] old = ag ? (css ? 6'h3f : 6'h12) : framed ? (css ? 6'h26 : 6'h12) : 6'h00;
  wire [5:0] c; wire inside, blank;
  gime_border u(ff9a, coco, ag, gm2, gm1, css, ~old[5], hblank, vblank, hborder, vborder, c, inside, blank);
  assign ok = c == (hblank | vblank ? 6'h00 : coco ? old : ff9a)
           && old[5] == old[2] && old[3] == old[0]        // why one wire is enough for red and one for blue, but green needs two
           && inside == (~hborder & ~vborder) && blank == (hblank | vblank);
endmodule
