// The 1987 mapper gates against the 1986's, for every input. The 1987 has page FE ready made from its decoder; here it comes from the address.
module check_mmu87 (input [15:0] cpu, input tr, mmuen, mc3, input [5:0] d, output ok);
    wire pal, map; gime87_arraysel s (.a(cpu), .pal(pal), .map(map));
    wire [3:0] r6, r7; wire [18:13] a6, a7;
    gime_mmu_addr   x6 (.regsel(cpu[15:4] == 12'hffa), .tr(tr), .cpu(cpu[15:13]), .a(cpu[3:0]), .r(r6));
    gime87_mmu_addr x7 (.map(map), .tr(tr), .cpu(cpu[15:13]), .a(cpu[3:0]), .r(r7));
    gime_mmu   y6 (.mmuen(mmuen), .mc3(mc3), .d(d), .cpu(cpu[15:8]), .a(a6));
    gime87_mmu y7 (.mmuen(mmuen), .mc3(mc3), .fexx(cpu[15:8] == 8'hfe), .d(d), .cpu(cpu[15:13]), .a(a7));
    assign ok = r6 == r7 & a6 == a7;
endmodule
