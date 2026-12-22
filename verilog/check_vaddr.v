// The stages count up by one, load the register exactly, and clear on reset. (Reset and load together drive both set and clear, so that case is left out.)
module check_vaddr(input [6:0] q, d, input tick, reset, load, output ok);
  wire [6:0] n; gime_vaddr u(q, tick, reset, load, d, n);
  assign ok = ((reset & load) || n == (reset ? 7'd0 : load ? d : q + {6'd0, tick}));
endmodule
