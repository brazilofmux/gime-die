// Through to the pins, for any contents of the 16 registers:
// mapper on:  register {tr, A15-A13} supplies A13-A18, and that is the register found at FFA0 + 8*task + block.
// mapper off: A13-A15 come from the processor and A16-A18 are 1 (blocks 38-3F). A1-A12 are never mapped.
// FF90 D3 (mc3) = 1: FE00-FEFF always goes to 7FE00-7FEFF, whatever the registers hold. No other address is affected (page FF is never RAM).
module check_mmu(input wire mmuen, input wire mc3, input wire tr, input wire [95:0] regs, input wire [15:1] cpu,
                 input wire [3:0] n, input wire [18:1] vid, output wire ok);
    wire [3:0] rd, wr;
    gime_mmu_addr ar(1'b0, tr, cpu[15:13], 4'b0000, rd);
    gime_mmu_addr aw(1'b1, tr, cpu[15:13], n, wr);
    wire [5:0] d = regs[rd*6 +: 6];
    wire [18:13] m; gime_mmu u(mmuen, mc3, d, cpu[15:8], m);
    wire [8:0] z0, z1;
    gime_zmux m0(1'b0, 1'b1, {m, cpu[12:1]}, vid, z0);
    gime_zmux m1(1'b1, 1'b1, {m, cpu[12:1]}, vid, z1);
    wire [18:1] seen = {z1[8], z0[8], z1[7:0], z0[7:0]};
    wire high = ({cpu, 1'b0} >= 16'hFE00) & ({cpu, 1'b0} < 16'hFF00);
    wire on = mmuen & !(mc3 & high);
    wire [5:0] at_n = regs[wr*6 +: 6];               // what a write to FFA0+n reaches
    wire same = (n == {tr, cpu[15:13]});
    assign ok = (seen[12:1] == cpu[12:1])
              & (!(on & same) | seen[18:13] == at_n)
              & (on | (seen[15:13] == cpu[15:13] & seen[18:16] == 3'b111))
              & (!(mc3 & high) | seen == {3'b111, cpu});
endmodule
