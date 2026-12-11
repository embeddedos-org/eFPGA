# eFPGA — EmbeddedOS programmable logic research

**Embedded Operating Systems Research Foundation (EmbeddedOS / EoS)**

Architecture and engineering starter package | draft v0.1.0 | 2026-12-11

An independent, vendor-neutral, parameterized FPGA/eFPGA fabric research project. It is usable independently of EPU and EoS. EPU is the first intended integration consumer, not a prerequisite.

## What this package contains

- A complete proposed repository layout with subsystem design notes and verification gates.
- Three base fabric families (S/M/L), four independent research generations and 12 configuration profiles.
- Architecture drawings in SVG plus editable Graphviz sources; detailed contracts, register and bitstream proposals.
- A deliberately small, executable LUT4 demonstrator, a host-side demo packet tool, profile validator and tests. The demonstrator is not a complete FPGA fabric.
- Proposed EPU compatibility matrix, host adapters, toolchain plans, vendor-platform and ASIC delivery notes.

## Start here

1. [Architecture overview](docs/architecture/README.md) and [master design](docs/architecture/master-design.md).
2. [Product families](docs/fabric/product-families.md), [EPU matrix](docs/integration/epu-compatibility.md), [design diagrams](docs/architecture/diagrams/README.md).
3. [Development roadmap](ROADMAP.md), [specifications](specs/README.md), [verification](verification/README.md).
4. [License](LICENSE): CERN-OHL-P-2.0 for hardware design sources (`rtl/`, `ip/`, `physical-design/`), Apache-2.0 for everything else; [security](SECURITY.md) before deployment.

## Quick start (Python 3.9+; no third-party packages)

From the repository root:

```sh
python3 tools/cli/efpga.py validate
python3 -m unittest discover -s tests -v
python3 tools/cli/efpga.py pack --lut 0x6996 --output /tmp/lut.demo
python3 tools/cli/efpga.py inspect /tmp/lut.demo
```

The optional SystemVerilog smoke test requires Icarus Verilog with SystemVerilog support:

```sh
iverilog -g2012 -s tb_demo_tile -o /tmp/efpga_tb rtl/primitives/lut/efpga_lut4.sv rtl/tiles/efpga_demo_tile.sv verification/unit/tb_demo_tile.sv
vvp /tmp/efpga_tb
```

## Maturity and limitations

`DRAFT` means a design proposal. `DEMO` means limited reference code. `PLANNED` means not implemented. No fabric synthesis, device timing, vendor port, security validation, EPU integration, foundry signoff, or silicon is claimed. Profile counts are illustrative engineering targets, not measured specifications. No upstream code is bundled. Source repository: <https://github.com/embeddedos-org/eFPGA>.

The `specs/` directory is the intended normative source after review; `docs/` explains it. The starter uses generation-specific configuration files, not separately maintained RTL forks. Release artifacts should be content-addressed, built from locked tools and published separately from source.
