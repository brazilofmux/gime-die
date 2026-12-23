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

# Hardware test: both colour bits on (CRESTEST.BAS)

## Why
- `$FF99` bits 1–0 (CRES) choose 2, 4 or 16 colours. The fourth setting, both bits on, is undocumented.
- The die says the pixel register never loads in that setting, so every graphics pixel should be palette 0 (NOTES.md, "Graphics pixels"). Nobody has tried it for this project yet.

## Running it
1. RUN it on a real CoCo 3. An RGB monitor gives the colours named below; on composite they differ, which doesn't matter.
2. It draws three solid bars on a red background. Red is palette 0.
3. Press a key for each next screen. The number of beeps is the screen number. The memory never changes, only `$FF99`.

| Screen | `$FF99` | Setting | Expected |
|---|---|---|---|
| 1 | `$14` | 2 colours | red, with two finely striped bars and one solid white bar |
| 2 | `$15` | 4 colours | red, with white, green and blue bars |
| 3 | `$16` | 16 colours | the same picture as screen 2 |
| 4 | `$17` | both bits on | **the die says: solid red, no bars** |
| 5 | `$15` | 4 colours again | the same as screen 2, proving the bars are still in memory |

## What to record
- Screen 4: solid red, or anything else? A photo is best if it isn't solid red.
- Whether screens 1, 2, 3 and 5 look as listed. If they don't, screen 4 proves nothing.
- The border may have its own colour. Ignore it.
- The GIME's year, 1986 or 1987.

VCC, for comparison: it returns without drawing anything when both bits are on (`tcc1014graphics.cpp`, the `Bpp=3` cases). Read from its source, not run.

# ROW32.BAS: does the 1987 GIME carry too often in 32-byte rows?
- The 1986 GIME loses a carry in 40-byte rows (ROW40.BAS). The 1987 die has one extra gate that supplies it, but the gate also works in 32-byte rows, where it should not.
- The program shows 32-byte text rows starting 24 bytes into the screen. **Look at the 8th row from the top.** D = the address is fine. G = one carry too many.
- Predicted from the dies: **1986 D, 1987 G.** **Confirmed by Luc Dion on real 1986 and 1987 machines.** First letter of each row, 1986: `AABBBCCDDDEEFFFGGHHHIIJJ`; 1987: `AABBBCCGGHHHIIJMNNNOOPPT` (it jumps at rows 8, 16 and 24). With the screen start at 0 both are normal.
- Every second character is an attribute byte shown as a character. That is normal.

# OLDROWS.BAS: how tall are CoCo 1/2 graphics rows with SAM V = 0?
- The 1987 die gives graphics with V = 0 the same row code as V = 1 and 2, which is 3 lines. The original SAM chip counts 12 lines there, and so does VCC (read from its source). NOTES.md, "THE OLD-MODE LINES PER ROW ARE READ". The same logic hasn't been traced on the 1986.
- One PMODE 4 picture, three screens, any key for the next, beeps = screen number. Only V1 and V2 change. V0 stays off throughout, because it also sets the row length.
- The picture has two bars: rows 1-2 and rows 20-31.

| Screen | V | Expected |
|---|---|---|
| 1 | 6 | a thin line at the top, a bar just below it |
| 2 | 2 | 3 lines per row: a thicker line at the top, a tall bar ending at mid-screen |
| 3 | 0 | **3 lines per row (the die): the same as screen 2.** 12 lines per row: one thick bar near the top and nothing below it |

- Record: is screen 3 the same as screen 2, or one thick bar, or something else (photo)? And the GIME's year. If screen 2 doesn't look as listed, screen 3 proves nothing.
- Not run yet, on hardware or in an emulator.
