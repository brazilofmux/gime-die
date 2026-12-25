# make            the script tool, gimerun (both chips)
# make coco       a whole CoCo 3 on each chip: coco86, coco87 (bring your own ROM; README.md)
# make examples   runs the example scripts
CXX ?= c++
CXXFLAGS ?= -O2
F = -std=c++14 $(CXXFLAGS) -I. -w
all: gimerun
gime86.o: gime86.cc model.h gime.h model86/top.cc
	$(CXX) $(F) -c gime86.cc
gime87.o: gime87.cc model.h gime.h model87/top.cc
	$(CXX) $(F) -c gime87.cc
gimerun: gimerun.cc gime.cc gime.h gaps.inc gime86.o gime87.o
	$(CXX) $(F) gimerun.cc gime.cc gime86.o gime87.o -o gimerun
resetcheck: resetcheck.cc gime.cc gime.h gaps.inc gime86.o gime87.o
	$(CXX) $(F) resetcheck.cc gime.cc gime86.o gime87.o -o resetcheck
coco: coco86 coco87
coco86 coco87: coco%: ../verilog/sim86_coco.cc ../verilog/sim86_chip.cc model%/top.cc
	$(CXX) $(F) -DPPM -DTOP=p_gime$*__chip -Imodel$* ../verilog/sim86_coco.cc -o $@
examples: gimerun
	./gimerun 86 examples/colours.txt
	./gimerun 87 examples/split.txt
	./gimerun 87 examples/ruler.txt
clean:
	rm -f *.o gimerun resetcheck coco86 coco87 *.ppm
