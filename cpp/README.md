# The GIME as a C++ model

Both chips, 1986 and 1987, as plain C++14. You need a C++ compiler and `make`, nothing else: no Python, no yosys, no AI.
(Built and tested with clang on macOS. It should build with g++ on Linux, WSL and MinGW. Visual C++ has not been tried.)

```
cd cpp
make examples              # builds gimerun, draws colours.ppm and split.ppm
./gimerun 87 my_test.txt   # your own script
./gimerun gaps             # what was not read from the dies
```

## Where it comes from

`model86/top.cc` and `model87/top.cc` are **generated from the Verilog** in `../verilog`, which was read from the dies gate by gate. Nobody wrote chip behaviour by hand here.
Every statement has the lines of Verilog it comes from above it, with the component's name: `[top.vstep] gime_vcount.v:67 ...`. The files are long and not pretty. To *understand* a circuit, read the Verilog module that the comment names; to *run* it, use this.

Places that were not read from that chip's die are marked in the source with `GAP n` and a kind:

- **ASSUMED**: filled in so that the model can run;
- **INFERRED**: the circuit is read, but a level, a name or one connection is decided by what the chip does.

No circuit is borrowed from the other chip's die any more (the first version had three such places in the 1986, marked TAKEN; the numbers of the gaps have changed since).

The list is at the head of each model file, and `./gimerun gaps` prints it. The heads of the Verilog files hold smaller doubts.

## A test without a ROM: gimerun

A chip with 512K of RAM, driven by a script of processor bus cycles. The commands are at the top of `gimerun.cc`. `WATCH` is the useful one: it prints every change of a wire inside the chip, or of the RGB pins, with the line and the exact dot (14.3 MHz dots, 912 to a line).
`examples/split.txt` asks on which dot a register write shows:

```
UNTIL 240 300        # idle until line 240, dot 300 or just after
WATCH RGB
W ff9a 24            # border red
W ff9a 12            # border green
```
```
line 240 dot 309  RGB 0 -> 300
line 240 dot 325  RGB 300 -> 30
```

`examples/ruler.txt` shows the mark that a palette access leaves in the picture, on a ruler of 2-dot stripes.

`./gimerun 86 wires` lists all wires that can be watched.

## Inside your own program

`gime.h` is the whole interface: set the input pins, call `half_clock()`, read the output pins. Link `gime.cc`, `gime86.o` and `gime87.o`. `gimerun.cc` shows how the RAM and the data wires are connected. It is exact, not fast: use it to check an emulator, not as one.

## A whole CoCo 3

`make coco` builds `coco86` and `coco87`: the chip with a 6809, the PIAs and a keyboard. The ROM is not part of this project; use an image of your own (32768 bytes).

```
mkdir out
./coco87 coco3.rom ../rom/gimecharset.bin out 4 'WIDTH80
PRINT PEEK(&HFF80)
' 0.9
```

The arguments: ROM, font, folder for the pictures (one each quarter second), seconds to run, keys to type, when to start typing (BASIC is ready after 0.75 s; `~` waits a second). One CoCo second takes about half a minute. `DISKROM=` and `DISK=` in the environment add a floppy; see `../verilog/boot86.py`.
The processor, PIAs and floppy controller are ordinary emulator code and not read from any chip.

## What it leaves out

No gate delays (everything settles at once, twice per crystal clock), no voltages (RGB 0-3, composite 0-7).

## After a change to the Verilog

`YOSYS=path python make_cpp.py`, then `YOSYS=path python check_cpp.py`, which compares random pictures dot for dot with the bench used by the project's own checks. The project's checks and proofs are `../verilog/check_*.py`.

## Licence and credits

MIT, like the rest of the code. `cxxrtl/` is the runtime of [Yosys](https://github.com/YosysHQ/yosys)' CXXRTL by whitequark, ISC licence (in the files). The font in `../rom` is not MIT; it was transcribed by Sean Riddle. The die photos behind all this are the work of Sean Riddle, Erik Gavriluk and Roger Taylor.
The idea for this folder is Craig's.
