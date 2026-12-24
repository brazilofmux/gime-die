// The counter steps on one edge of step_clk. Over all divider states: one step per 16 crystal clocks in blanking, whatever the mode;
// in the visible line one step per two bytes of the row: 16, 32, 64, 128 clocks for 128, 64, 32, 16 bytes.
module edge_at(input wire vis, p, q, input wire [6:0] d, output wire e);
    wire a, b; wire [6:0] n = d + 7'd1;
    gime_xclk x(vis, p, q, d, a), y(vis, p, q, n, b);
    assign e = a & ~b;
endmodule
module check_xclk(input wire vis, attr, gfx, input wire [2:1] hres, input wire [6:0] d, k, output wire ok);
    wire m16, m32, m64, m128;
    gime_vsel sel(hres, attr, gfx, ~gfx, m16, m32, m64, m128);
    wire p = ~&{~&{gfx, ~hres[2]}, ~&{~gfx, ~hres[2], ~attr}};
    wire q = ~&{~&{gfx, ~hres[1]}, ~&{~gfx, hres[2], ~attr}, ~&{~gfx, ~hres[2], attr}};
    wire [7:0] per = !vis ? 8'd16 : m128 ? 8'd16 : m64 ? 8'd32 : m32 ? 8'd64 : 8'd128;
    wire e0, ek, ep, any; wire [6:0] dk = d + k, dp = d + per[6:0];
    edge_at u(vis, p, q, d, e0), v(vis, p, q, dk, ek), w(vis, p, q, dp, ep);
    wire [127:0] all; genvar i;
    generate for (i = 0; i < 128; i = i + 1) begin : g edge_at z(vis, p, q, i[6:0], all[i]); end endgenerate
    assign ok = |all && e0 == ep && !(e0 && ek && k != 0 && {1'b0, k} < per);
endmodule
