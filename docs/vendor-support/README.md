# Platform support policy

AMD/Xilinx, Intel/Altera, Lattice, Gowin and Microchip are target platform families, not tested ports. Commercial FPGA devices can emulate eFPGA RTL; their native bitstreams program the outer device, not the inner emulated fabric. Maintain a per-board device/tool/version lock, primitive wrappers, pin/clock constraints, test report and license evidence. ASIC profiles use separate authorized PDK and physical libraries. Never imply universal binary compatibility.
