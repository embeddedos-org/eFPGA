# eFPGA — EmbeddedOS programmable logic research

**EmbeddedOS (EoS) Research Foundation**

Research and design starter for a vendor-neutral, parameterized FPGA/eFPGA (embedded FPGA) fabric. The repository holds architecture proposals, 12 proposed configuration profiles, a single LUT4 demonstration tile in SystemVerilog, and a small Python tool that validates the profiles and builds a demo configuration packet.

Version: `0.1.0-draft` (2026-12-11), the only release recorded in [CHANGELOG.md](CHANGELOG.md).

## Status

**Research / early draft.** Most of the repository is design documentation. What exists as code:

| Item | Status | Where |
|---|---|---|
| Architecture, specifications, roadmap | Draft proposals, not yet reviewed | `docs/`, `specs/`, `ROADMAP.md` |
| 12 configuration profiles (S/M/L x G1–G4) | Proposed targets, checked by the validator | `configs/` |
| LUT4 primitive and one demo tile | Demo RTL (one LUT4, optional registered output, local config load) | `rtl/primitives/lut/`, `rtl/tiles/` |
| Profile validator and demo packet tool | Working, standard-library Python | `tools/cli/efpga.py` |
| Unit tests | 13 Python tests; 1 SystemVerilog testbench | `tests/`, `verification/unit/` |
| Routing fabric, fabric generator, user compiler, real bitstream | Planned, not implemented | `ROADMAP.md` |
| Vendor FPGA ports, ASIC flows, host integrations (EPU, eos, EoSim, ...) | Planned, not implemented or tested | `platforms/`, `physical-design/`, `integrations/` |

No fabric synthesis, device timing, vendor port, security validation, EPU integration, foundry signoff or silicon is claimed. Profile sizes are illustrative engineering targets, not measured capacities. Most subdirectories contain only a short README that describes intended scope.

## What it does today

- **Profile catalog.** `configs/catalog.json` lists 12 profiles: three fabric families (S, M, L) times four research generations (G1–G4). Each profile file (`configs/<small|medium|large>/gen<N>.yaml`) is written as JSON-compatible YAML so it can be parsed with the Python standard library (ADR 006 in [docs/architecture/decisions.md](docs/architecture/decisions.md)).
- **Profile validation.** `efpga.py validate` checks every catalog entry: required fields, product ID format, LUT4-only architecture, `rows x columns x luts_per_tile` matching the stated LUT count, routing topology, and allowed host interface names.
- **Demo LUT4 tile.** `efpga_lut4` is a 16-bit truth table indexed by a 4-bit input. `efpga_demo_tile` adds a synchronous reset, a config-load port and an optional registered output. It has no inter-tile routing, host bus, DMA or security controller.
- **Demo packet format (EFPD v1).** `efpga.py pack` / `inspect` write and decode a fixed 12-byte packet (magic, version, flags, LUT truth table, CRC32), specified in [specs/bitstream/demo-format.md](specs/bitstream/demo-format.md). The CRC only detects accidental corruption; the packet is not authenticated and is not a production bitstream. The RTL does not parse this packet.

### Proposed profile sizes

| Family | Intended use | Grid | Reference LUT4 count | BRAM / DSP targets (G1 → G2–G4) |
|---|---|---:|---:|---|
| eFPGA-S | Sensors, MCUs, IoT, peripherals | 8 x 8 | 256 | 0 → 4 / 4 |
| eFPGA-M | Edge, robotics, EPU, DSP | 32 x 32 | 4,096 | 0 → 32 / 32 |
| eFPGA-L | Infrastructure and larger SoCs | 128 x 128 | 65,536 | 0 → 128 / 128 |

Generation themes: G1 static logic and initial tool flow; G2 routing, embedded memory and DSP; G3 partitioned/partial reconfiguration and AI operators; G4 multi-fabric and chiplet research. See [docs/fabric/product-families.md](docs/fabric/product-families.md). These are research targets only; M and L are not recommended as first synthesis targets.

## Where it fits in EoS

eFPGA is a standalone hardware research project and does not depend on EoS or EPU. The EPU processor research is the first intended consumer of a released fabric; host-side adapters for eos, eBoot, eAI, eIPC, EoSim, EoStudio and ebuild are described as proposals under `integrations/`. None of these integrations has been built or tested.

## Quick start

Requirements: Python 3.9+ (standard library only). Run from the repository root.

```sh
python3 tools/cli/efpga.py validate                  # prints "Validated 12 proposed profiles"
python3 -m unittest discover -s tests -v            # 13 tests
python3 tools/cli/efpga.py pack --lut 0x6996 --output /tmp/lut.demo   # 4-input parity function
python3 tools/cli/efpga.py inspect /tmp/lut.demo
```

Equivalent Makefile targets: `make validate`, `make test` (runs validate, then the unit tests).

`examples/standalone/run_demo.sh` packs and inspects the same parity packet, writing it to `build/parity.demo` (ignored by git).

Optional RTL smoke test (needs Icarus Verilog with `-g2012` SystemVerilog support):

```sh
make rtl-test
# or, without writing into build/:
iverilog -g2012 -s tb_demo_tile -o /tmp/efpga_tb rtl/primitives/lut/efpga_lut4.sv rtl/tiles/efpga_demo_tile.sv verification/unit/tb_demo_tile.sv
vvp /tmp/efpga_tb    # expected output: "PASS: LUT4 demo tile"
```

The testbench checks reset, parity through the combinational path, and capture/hold in registered mode. The repository's own [validation report](verification/validation-report.md) records that the RTL simulation had not been run when the package was created.

A GitHub Actions workflow (`.github/workflows/ci.yml`) runs the validator and the Python unit tests on pushes to master, on tags, and on pull requests once they have an approving review. A second job, `rtl`, installs Icarus Verilog and runs the LUT4 demo tile testbench on the same trigger; it passes only when the output contains `PASS: LUT4 demo tile`.

## Repository layout

| Path | Contents |
|---|---|
| `configs/` | Profile catalog, 12 profiles, profile JSON schema (`configs/schema/`) |
| `rtl/` | SystemVerilog sources; currently only the LUT4 primitive and demo tile, other subfolders are placeholders |
| `tools/` | `cli/efpga.py`; other folders (synthesis, placement, routing, bitstream, ...) describe planned tools |
| `tests/`, `verification/` | Python tests, SystemVerilog testbench, requirements list, validation report |
| `specs/` | Intended normative contracts (bitstream, configuration, registers, routing, security, ...) |
| `docs/` | Architecture, fabric families, integration, vendor support, licensing, roadmap, diagrams |
| `integrations/` | Proposed host adapters (EPU gen1–gen4, eos, eBoot, eAI, eIPC, EoSim, EoStudio, ebuild, RISC-V, Arm, third-party) |
| `platforms/` | Planned vendor FPGA ports (AMD, Intel, Lattice, Microchip, Gowin, plus generic and virtual) and ASIC technology notes (SKY130, GF180MCU, IHP SG13G2) |
| `physical-design/` | Planned ASIC flow stages (floorplanning, placement, clock tree, routing, timing, DFT, signoff, tapeout) |
| `sim/`, `benchmarks/`, `examples/`, `ip/`, `software/` | Scope notes and templates for later work |
| `releases/` | Draft v0.1.0 release notes, release manifest and EPU target data |
| `delivery/` | Notes on separating source, soft-IP, hard-IP and demo deliverables |
| `third-party/` | Dependency policy and candidate tool list; no upstream code is bundled |
| `research/` | Research program notes (architectures, chiplets, reconfigurable AI, advanced materials, publications) |

[FILE_INDEX.md](FILE_INDEX.md) lists every file except itself and the checksum list. [SHA256SUMS](SHA256SUMS) holds checksums of the original package contents.

Generations are expressed as per-generation configuration files, not separately maintained RTL forks. `specs/` is intended to become the normative source after review; `docs/` explains it.

## Documentation

- [Architecture overview](docs/architecture/README.md) and [master design](docs/architecture/master-design.md)
- [Architecture decisions (ADRs)](docs/architecture/decisions.md)
- [Product families and generations](docs/fabric/product-families.md)
- [EPU compatibility matrix (proposed)](docs/integration/epu-compatibility.md)
- [Design diagrams](docs/architecture/diagrams/README.md) (SVG plus editable Graphviz `.dot` sources)
- [Specifications](specs/README.md) and [demo packet format](specs/bitstream/demo-format.md)
- [Verification plan](verification/README.md)
- [Roadmap](ROADMAP.md) and [changelog](CHANGELOG.md)
- [Developer guide](docs/developer-guide/README.md)

## Security

Treat every external bitstream as untrusted. The demo packet and demo tile are educational and must not be used as a configuration or update mechanism in a real product. See [SECURITY.md](SECURITY.md).

## Contributing

Discuss architecture changes in an issue and write an ADR when a contract or bitstream format changes. Keep pull requests focused, with tests and an explicit maturity label. Do not commit large generated binaries, restricted PDK files, private keys or proprietary IP. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## License

Copyright (c) 2026 EmbeddedOS (EoS) Research Foundation.

Dual-licensed by directory, as set out in [LICENSE](LICENSE):

- `rtl/`, `ip/`, `physical-design/` (hardware design sources): CERN Open Hardware Licence v2 – Permissive ([CERN-OHL-P-2.0](LICENSE-CERN-OHL-P-2.0))
- Everything else (software, tools, tests, specifications, documentation, configuration, diagrams): [Apache-2.0](LICENSE-APACHE-2.0)

Source repository: <https://github.com/embeddedos-org/eFPGA>.
