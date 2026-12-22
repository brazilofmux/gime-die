// Mapper on: array bit n is address bit 13+n at the pins. Mapper off: A13-A15 come from the processor. A1-A12 are never mapped.
module check_mmu(input wire mmuen, input wire ena2, input wire [5:0] d, input wire [15:1] cpu, input wire [2:0] off,
                 input wire [18:1] vid, output wire ok);
    wire [18:13] m; gime_mmu u(mmuen, ena2, d, cpu[15:13], off[0], off[1], off[2], m);
    wire [8:0] z0, z1;
    gime_zmux m0(1'b0, 1'b1, {m, cpu[12:1]}, vid, z0);
    gime_zmux m1(1'b1, 1'b1, {m, cpu[12:1]}, vid, z1);
    wire [18:1] seen = {z1[8], z0[8], z1[7:0], z0[7:0]};
    wire on = mmuen & ena2;
    assign ok = (seen[12:1] == cpu[12:1])
              & (!on | seen[18:13] == d)
              & (on | (seen[15:13] == cpu[15:13] & seen[18:16] == off));
endmodule
