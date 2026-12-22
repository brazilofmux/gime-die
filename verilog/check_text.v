// Test only, not chip logic: joins the text modules and compares them with the DOCUMENTED behaviour of CoCo 3 hi-res text.
module check_text (
    input wire [2:0] lpr, input wire [3:0] row, input wire pixel, blink_on, cres0, ag, input wire [7:0] attr,
    output wire ok
);
    wire underline, coco3, text, attr_en, fg, color0, color0_d;
    gime_rowdecode r (.lpr(lpr), .row(row), .row_end(), .count11_n(), .underline(underline));
    gime_mode m (.coco(1'b0), .bp(1'b0), .cres0(cres0), .ag(ag), .legacy1_n(1'b1), .legacy2_n(1'b1),
                 .coco3(coco3), .text(text), .attr_en(attr_en));
    gime_textpixel p (.row3(row[3]), .reset_n(1'b1), .pixel(pixel), .underline(underline), .attr6(attr[6]), .attr7(attr[7]),
                      .attr_en(attr_en), .blink_on(blink_on), .shift_clr_n(), .fg(fg));
    gime_textcolor0 c (.fg(fg), .invert(1'b0), .coco3(coco3), .text(text), .attr_en(attr_en), .attr0(attr[0]), .attr3(attr[3]),
                       .other_n(1'b1), .kill(1'b0), .color0(color0), .color0_d(color0_d));

    // documented: attributes off = palette 1 on 0. On = attribute byte: 7 blink, 6 underline, 5-3 foreground, 2-0 background.
    // The underline rows are the ones seen on a real CoCo 3.
    wire ul_row = (lpr == 3) ? row == 7 : (lpr == 4 || lpr == 5) ? row == 8 : (lpr >= 6) ? row == 9 : 1'b0;
    wire ink    = (pixel | (attr[6] & ul_row)) & (~attr[7] | blink_on);
    wire want   = cres0 ? (ink ? attr[3] : attr[0]) : pixel;
    assign ok = coco3 & text & (color0 == want) & (color0_d == ~want);
endmodule
