// Below FF00 a read is answered by RAM exactly when no ROM is selected; in page FF only FF80-FFDF is driven.
module check_cpurd87 (input [15:0] a, input [18:14] m, input rw, ty, mc3, mc1, mc0, rst_n, e1, e2, output ok);
    wire ri, rx, ram, drive, d0, r0;
    gime87_romsel r (.a(a), .m(m), .rw(rw), .ty(ty), .mc3(mc3), .mc1(mc1), .mc0(mc0), .rom_int(ri), .rom_ext(rx));
    gime87_cpurd  c (.a(a), .m(m[18:15]), .rw(rw), .ty(ty), .mc3(mc3), .rst_n(rst_n), .e1(1'b0), .e2(1'b0), .ram(ram), .drive(drive));
    gime87_cpurd  x (.a(a), .m(m[18:15]), .rw(rw), .ty(ty), .mc3(mc3), .rst_n(rst_n), .e1(e1), .e2(e2), .ram(r0), .drive(d0));
    wire run  = rst_n | ~ty;                         // reset clears the all-RAM bit
    wire low  = (a < 16'hff00);
    wire regs = (a >= 16'hff80) && (a < 16'hffe0);
    wire main = low ? (!rw || (ram == !(ri || rx))) : !ram;      // RAM and ROM never both, never neither
    wire pins = drive == (rw && (low ? !(ri || rx) : regs));
    wire test = d0 == (rw && (drive || e1 || e2));               // FF91 bits 1, 2: every read, any address
    assign ok = !run || (main && pins && test);
endmodule
