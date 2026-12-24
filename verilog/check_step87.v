// Four border lines with vertical sync, then border lines without it, then the picture. FF9D/FF9E may change on every line.
module check_step87 (input [18:3] q0, s0, s1, s2, s3, s4, s5, s6, m, input [6:0] re, output ok);
    wire [6:0] bo = 7'b0111111, vs = 7'b0001111;            // line 0 on the right: sync in lines 0-3, picture from line 6
    wire [111:0] s = {s6, s5, s4, s3, s2, s1, s0}; wire [127:0] q; wire [6:0] st; assign q[15:0] = q0;
    genvar i; generate for (i = 0; i < 7; i = i + 1) begin : l
        gime87_step  a (.border(bo[i]), .vsync(vs[i]), .row_end(re[i]), .step(st[i]));
        gime87_start b (.border(bo[i]), .step(st[i]), .start(s[16*i +: 16]), .moved(m), .q(q[16*i +: 16]), .q_next(q[16*(i+1) +: 16]));
    end endgenerate
    assign ok = q[16*4 +: 16] == s3 && q[16*6 +: 16] == s3  // the last line of sync counts, later writes do not
             && q[16*7 +: 16] == (re[6] ? m : s3);          // in the picture only the row end moves it
endmodule
