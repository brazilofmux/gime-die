// Who drives the inner data bus in each kind of processor cycle. Uses the 1986's drive and RAM gates.
module check_cpuport (input wire clk, input wire [15:0] a, input wire [18:15] m, input wire ty, mc3, rw, e1, e2,
              input wire pin, input wire q, output wire ok);
    wire ram, drive, out_en, out, in_en, in;
    gime_ramsel r (.nff(~&a[15:8]), .fe(&a[15:9] & ~a[8]), .m(m), .ty(ty), .mc3(mc3), .ram(ram));
    gime_cpurd  c (.a(a), .ram(ram), .rw(rw), .e1(e1), .e2(e2), .drive(drive));
    // an inner bus wire keeps its last value when nobody drives it (its own capacitance); q = the RAM latch's bit
    reg held = 0;
    wire bus = ram ? q : in_en ? pin : held;
    always @(posedge clk) held <= bus;
    gime_cpuport p (.s(drive), .pin(pin), .bus(bus), .out_en(out_en), .out(out), .in_en(in_en), .in(in));
    wire ff = &a[15:8];
    assign ok = (out_en == drive) & (!drive | out == bus)      // the pin follows the bus when S is high, else off
              & (in_en == ~drive) & (!in_en | in == pin)       // the bus follows the pin when S is low
              & (!(ram & in_en) | ~rw)                         // both drivers at once: only in a write to RAM
              & (!(ram & ~rw) | in_en)                         // and in every write to RAM
              & (!ff | ~ram)                                   // never in FF00-FFFF, where all the registers are
              & (!(drive & ~ram) | out == held);               // a read with no other source returns the last byte
endmodule
