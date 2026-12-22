// Every mode: the documented row length, exactly one select on, and agreement with the memory fetch gates (read separately):
// each fetch slot brings 2 bytes, so slots out of 8 times 16 must be the bytes per row.
module check_vsel(input [2:1] hres, input attr, txt, output ok);
  wire m16, m32, m64, m128;
  gime_vsel u(hres, attr, ~txt, txt, m16, m32, m64, m128);
  wire [7:0] want = txt ? 8'd32 << {hres[2] & attr, hres[2] ^ attr} : 8'd16 << hres;
  wire [7:0] s1, s3;
  genvar i;
  generate for (i = 0; i < 8; i = i + 1) begin : g
    wire [2:0] c = i;
    gime_fetch f(.c32(c[0]), .c64(c[1]), .c128(c[2]), .hres(hres), .attr(attr), .gfx(~txt), .txt(txt), .slot1(s1[i]), .slot3(s3[i]));
  end endgenerate
  wire [7:0] s = s1 | s3;
  wire [3:0] n = s[0] + s[1] + s[2] + s[3] + s[4] + s[5] + s[6] + s[7];
  assign ok = {m128, m64, m32, m16} == want[7:4] && {n, 4'd0} == want;
endmodule
