// Test only, not chip logic: joins the text modules and compares them with the DOCUMENTED behaviour of CoCo 3 hi-res text.
module check_text (
    input wire [3:0] ff99hi, input wire [2:0] gm, input wire v0,   // free: none of these may matter in CoCo 3 text
    input wire [2:0] lpr, input wire [3:0] row, input wire pixel, blink_on, cres0, ag, k, m, n, input wire [7:0] attr,
    output wire ok
);
    wire underline, coco3, text, attr_en, fg;
    wire [3:0] color, color_d;
    gime_rowdecode rd (.lpr(lpr), .row(row), .row_end(), .count11_n(), .underline(underline));
    gime_mode md (.coco(1'b0), .bp(1'b0), .ff99({ff99hi, cres0}), .ag(ag), .gm(gm), .v0(v0),
                 .coco3(coco3), .text(text), .attr_en(attr_en));
    gime_textpixel tp (.row3(row[3]), .reset_n(1'b1), .pixel(pixel), .underline(underline), .attr6(attr[6]), .attr7(attr[7]),
                      .attr_en(attr_en), .blink_on(blink_on), .shift_clr_n(), .fg(fg));
    gime_textcolor tc (.fg(fg), .invert(1'b0), .coco3(coco3), .text(text), .attr_en(attr_en), .attr(attr[5:0]), .k(k), .m(m), .n(n),
                      .other0_n(1'b1), .other1_n(2'b11), .other2_n(1'b1), .other3_n(4'b1111), .kill(4'b0), .color(color), .color_d(color_d));

    // documented: attributes off = palette 1 on 0. On = attribute byte: 7 blink, 6 underline,
    // 5-3 foreground (palettes 8-15), 2-0 background (palettes 0-7).
    // The underline rows are the ones seen on a real CoCo 3.
    wire ul_row = (lpr == 3) ? row == 7 : (lpr == 4 || lpr == 5) ? row == 8 : (lpr >= 6) ? row == 9 : 1'b0;
    wire ink    = (pixel | (attr[6] & ul_row)) & (~attr[7] | blink_on);
    wire [3:0] want = cres0 ? (ink ? {1'b1, attr[5:3]} : {1'b0, attr[2:0]}) : {3'b0, pixel};
    assign ok = coco3 & text & (color == want) & (color_d == ~want);
endmodule
