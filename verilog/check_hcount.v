// The first moment each gate fires as h counts up from 0, for both widths.
module check_hcount(input [6:0] h, input x5, output ok);
  wire ps, pe, bs, be;
  gime_hgates u(h, x5, 1'b1, ps, pe, bs, be);
  wire ps0, pe0, bs0, be0;
  gime_hgates v(h, x5, 1'b0, ps0, pe0, bs0, be0);
  wire [6:0] s = x5 ? 7'd19 : 7'd27;
  wire [6:0] e = x5 ? 7'd101 : 7'd93;
  assign ok = (h > s || ps == (h == s)) && (h > e || pe == (h == e))      // picture: 19 to 101, or 27 to 93
           && (bs == (h >= 16 && h <= 31)) && (h > 109 || be == (h == 109))
           && !ps0                                                         // the picture start does not repeat once its window is open
           && s + e == 7'd120;                                             // both widths have the same centre
endmodule
