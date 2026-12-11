# Standalone demo: 4-input parity

The truth table 0x6996 returns the XOR of all four input bits. Run `sh examples/standalone/run_demo.sh` to create and inspect a 12-byte packet. The host CLI does not upload to hardware. The RTL testbench independently loads this same truth table over local signals and checks all 16 inputs when a simulator is available. `0xAAAA` implements input bit 0 for the registered-mode test.
