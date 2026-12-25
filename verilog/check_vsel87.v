// The 1987 row length decoder: equal to the 1986's for every input, and the documented length in every mode, exactly one select on.
module check_vsel87(input [2:1] hres, input attr, gfx, txt, output ok);
  wire [3:0] m6, m7;
  gime_vsel   u6(hres, attr, gfx, txt, m6[0], m6[1], m6[2], m6[3]);
  gime87_vsel u7(hres, attr, gfx, txt, m7[0], m7[1], m7[2], m7[3]);
  wire [7:0] want = txt ? 8'd32 << {hres[2] & attr, hres[2] ^ attr} : 8'd16 << hres;
  assign ok = m6 == m7 && (gfx == txt || m7 == want[7:4]);
endmodule
