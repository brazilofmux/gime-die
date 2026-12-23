// p = place in the line, 0 to 113, for any p. The counter must read 0, 0, 1, 2 ... 112 and then start again.
module check_hline(input [6:0] p, input s_old, output ok);
  wire [6:0] h  = p < 2 ? 7'd0 : p - 7'd1;
  wire       q  = p == 0;
  wire [6:0] pn = p == 113 ? 7'd0 : p + 7'd1;
  wire [6:0] hn; wire qn;
  gime_hstep u(h, q, 1'b1, hn, qn);
  wire ok_step = (hn == (pn < 2 ? 7'd0 : pn - 7'd1)) && (qn == (pn == 0));
  // Sync after the open half of count p: set at 112, cleared at 8 to 15, else kept. Both halves of the latch must agree with that.
  wire eol_n, eight_n; gime_hline_gates g(h, eol_n, eight_n);
  wire want = h >= 112 ? 1'b1 : (h >= 8 && h < 16) ? 1'b0 : s_old;
  wire sync, other;
  gime_hsync l(1'b0, eol_n, eight_n, 1'b1, want, ~want, sync, other);
  wire ok_latch = sync == want && other == ~want;
  // A wrong state must not hold where a decode is active.
  wire sb, ob; gime_hsync m(1'b0, eol_n, eight_n, 1'b1, ~want, want, sb, ob);
  wire ok_change = (h >= 112 || (h >= 8 && h < 16)) ? (sb != ~want || ob != want) : 1'b1;
  // Closed (ck_n high): keeps either state.
  wire sc, oc; gime_hsync c(1'b1, eol_n, eight_n, 1'b1, s_old, ~s_old, sc, oc);
  assign ok = p > 113 || (ok_step && ok_latch && ok_change && sc == s_old && oc == ~s_old);
endmodule

// Any state gets into the line: from reset, or from any count, the next step is a legal one.
module check_hreset(input [6:0] h, input q, output ok);
  wire [6:0] hn; wire qn;
  gime_hstep u(h, q, 1'b0, hn, qn);
  assign ok = hn == 0 && qn == 0;
endmodule

// The gates between the sync wires and the outputs: pins low during sync, composite sync = exactly one of the two.
module check_syncout(input hs, vs, output ok);
  wire h, v, c; gime_syncout u(hs, vs, h, v, c);
  assign ok = h == ~hs && v == ~vs && c == (hs != vs);
endmodule
