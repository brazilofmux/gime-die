// Test only, not chip logic. The 1987 attribute, underline and blink gates equal the 1986's for every input.
module check_textdot87 (input wire pixel, attr6, attr7, attr_en, blink_on, input wire [2:0] lpr, input wire [3:0] row, output wire ok);
    wire u86, u87, f86, f87;
    gime_rowdecode   a (.lpr(lpr), .row(row), .underline(u86));
    gime87_underline b (.lpr(lpr), .row(row), .underline(u87));
    gime_textpixel c (.row3(row[3]), .reset_n(1'b1), .pixel(pixel), .underline(u86), .attr6(attr6), .attr7(attr7), .attr_en(attr_en), .blink_on(blink_on), .fg(f86));
    gime87_textdot d (.pixel(pixel), .underline(u87), .attr6(attr6), .attr7(attr7), .attr_en(attr_en), .blink_on(blink_on), .fg(f87));
    assign ok = f86 == f87 & u86 == u87;
endmodule
