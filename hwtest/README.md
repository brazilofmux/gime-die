# Hardware test: GIME text rows 8 and up (LPRTEST.BAS)

## Why
- The die shows that the font ROM stores only rows 0–7 of each glyph. Its column select is the 3-bit glyph row plus bit 0 of the character code.
- When lines per row is set above 8 ($FF98 bits 2–0), logic outside the ROM decides what scan lines 8 and up show. Two possibilities:
  - blank;
  - a repeat of rows 0–3, if the row counter is just cut to 3 bits.
- Same question for where the underline attribute lands.
- Tracing that logic on the die stalled (see FINDINGS.md), so the hardware is the quicker answer.
- Note for VCC: its "text modes 3–63" can't occur. For text, Bpp is forced to 0 and only Stretch 0/1 result, so those switch cases are unreachable. The behaviour that matters is lines per row.

## Running it
1. Type in or load LPRTEST.BAS on a real CoCo 3, then RUN.
2. It sets WIDTH 40 and prints four lines. Each line has T, H and _ characters, then the same T and H with the underline attribute.
3. Then it steps $FF98 through LPR = 0…7. The label shows the current value; press a key for the next one. At the end it restores the screen with WIDTH 40.

Assumptions:
- WIDTH 40 leaves $FF98 = $03 (text, LPR = 3 = 8 lines). So the LPR 3 screen should look the same as the starting screen. If it doesn't, BASIC uses other bits in $FF98; tell me and I'll adjust the POKE.
- Text colours are left at the ATTR 0,0 default. If the underlined text is invisible, change line 70 to the colours you normally use.
- If you have both, run it on a 1986 GIME and a 1987 GIME.

## What to record
For each LPR value 0–7, ideally with a phone photo of the screen:
1. **Text rows:** roughly how tall each one is (fewer text rows fit as LPR grows).
2. **Below each glyph:** blank lines, or does the bar of the **T** (row 0) reappear underneath? A repeated bar means rows 8+ show rows 0–3 again.
3. **Underline:** which scan line it lands on, and whether it's there at all.
4. **LPR 7:** anything odd (VCC treats it as 16 lines).

## VCC's current behaviour, for comparison
| LPR ($FF98 & 7) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| lines per row | 1 | 1 | 2 | 8 | 9 | 10 | 11 | 16 |
| underline row | – | – | – | 7 | 8 | 8 | 9 | – |

VCC takes rows above 7 from its own 12-row font table (`cc3Fontdata8x12`), not from a 3-bit wrap.

## Results so far
- **LPR 0** (one photo, chip revision not stated): one scan line per text row, only font row 0 visible, no underline. The coloured stripes filling most of the screen at this step are normal: the text takes only 24 scan lines, and the rest is RAM after the text screen shown as text.
- **All settings, 1986 GIME (Craig, real CoCo 3, text report).** Craig added CHR$(128), the C with cedilla, whose last font row (7) is a single dot.
  - Below the glyphs: blank. The C shows one dot under it in every mode; no part of the glyph repeats.

  | LPR | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |---|---|---|---|---|---|---|---|---|
  | underline row seen | none | none | none | 7 | 8 | 8 | 9 | 9 |
  | underline row predicted from the die | none | none | none | 7 | 8 | 8 | 9 | 9 |

  - VCC differs only at LPR 7, where it draws no underline (Craig reports the same).
- **Still open:** the same test on a 1987 GIME.
