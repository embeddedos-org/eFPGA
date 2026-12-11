.PHONY: validate test rtl-test
validate:
	python3 tools/cli/efpga.py validate
test: validate
	python3 -m unittest discover -s tests -v
rtl-test:
	mkdir -p build
	iverilog -g2012 -s tb_demo_tile -o build/tb rtl/primitives/lut/efpga_lut4.sv rtl/tiles/efpga_demo_tile.sv verification/unit/tb_demo_tile.sv
	vvp build/tb
