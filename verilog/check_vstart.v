// Loaded in CoCo 3 mode the stages hold FF9D:FF9E * 8; in CoCo 1/2 mode, SAM offset * 512 plus only FF9D bits 5-7 and FF9E bits 0-5. Otherwise they count and clear.
module check_vstart(input [18:9] q, input coco3, tick, reset, load, input [7:0] ff9d, ff9e, input [6:0] f, output ok);
  wire [18:3] start; wire [18:9] n;
  gime_vstart_src s(coco3, ff9d, ff9e, f, start);
  gime_vstart_hi h(q, tick, reset, load, start[18:9], n);
  wire [15:0] want = coco3 ? {ff9d, ff9e} : ({ff9d, ff9e} & 16'hE03F) + {3'b0, f, 6'b0};
  assign ok = start == want && ((reset & load) || n == (reset ? 10'd0 : load ? want[15:6] : q + {9'd0, tick}));
endmodule
