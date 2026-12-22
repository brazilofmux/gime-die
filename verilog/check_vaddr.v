// The stages count up by one, load the register exactly, and clear on reset. (Reset and load together drive both set and clear, so that case is left out.)
module check_vaddr(input [6:0] q, d, input tick, reset, load, input hven, h0, h1, c5, rp, input [4:0] src, output ok);
  wire [6:0] n; gime_vaddr u(q, tick, reset, load, d, n);
  // with HVEN on, stages 0-4 (A3-A7) get no clock whatever the rest does, and stage 5 (A8) can still be stepped by the row pulse
  wire [5:0] ck; gime_hven_clocks h(hven, src, h0, h1, c5, rp, ck);
  wire hv_ok = !hven || (ck[4:0] == 5'b11111 && (c5 == 0 || ck[5] == rp));
  wire run_ok = hven || !(h0 & h1) || ck[4:0] == ~src;
  assign ok = hv_ok && run_ok && ((reset & load) || n == (reset ? 7'd0 : load ? d : q + {6'd0, tick}));
endmodule
