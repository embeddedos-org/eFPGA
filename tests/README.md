# Starter tests

Run `python3 -m unittest discover -s tests -v`. Tests cover profile schema consistency, 12 product IDs, invalid fields and demo packet corruption. They do not simulate RTL, prove security or validate actual device resources.

`tests/test_starter.py` loads `tools/cli/efpga.py` by file path, so no install step is needed.

| Class | Covers |
| --- | --- |
| `ProfileTests` | The full catalog validates. A wrong LUT count, wrong product ID, unknown field, boolean in an integer field and unknown host interface are each rejected. The EPU generation targets (`core`, `pro`, `max`) in `releases/compatibility/epu-targets.json` match the expected values. |
| `PacketTests` | Pack/unpack round trip for four LUT values (including `0x0000` and `0xffff`) in both output modes. The parity truth table `0x6996`. A flipped bit, a truncated packet, unknown flags and out-of-range LUT values are each rejected. |

The RTL is tested separately by the SystemVerilog testbench in `verification/unit/tb_demo_tile.sv`. Run it with `make rtl-test` (needs Icarus Verilog). See the [developer guide](../docs/developer-guide/README.md#local-checks).
