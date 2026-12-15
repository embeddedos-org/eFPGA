# eFPGA: System overview

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eFPGA is the research home for a vendor-neutral, parameterized FPGA and embedded FPGA (eFPGA) fabric. ADR-206 makes it the owner of the configurable fabric in the organisation. The [master design](master-design.md) §1 states the intended scope: reusable programmable logic IP for standalone research, embedded SoC integration, FPGA-on-FPGA emulation, virtual platforms and later chiplets, starting from a small synchronous static fabric.

What the repository holds at 6bcd116:

- A profile catalog of twelve proposed fabric profiles, three families (S, M, L) times four research generations (G1 to G4): [`configs/catalog.json`](../../configs/catalog.json) and `configs/<small|medium|large>/gen<N>.yaml`.
- A standard-library Python tool that validates the catalog and writes and reads a 12-byte educational demo packet (EFPD v1): [`tools/cli/efpga.py`](../../tools/cli/efpga.py), format in [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md).
- One LUT4 primitive and one demo tile in SystemVerilog: [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv), [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv), with a testbench in [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv).
- Draft specifications and scope notes for planned work under `specs/`, `rtl/`, `tools/`, `software/`, `platforms/`, `physical-design/`, `integrations/` and `research/` (most are a short README).

## Out of scope

- Processor cores, ISA and NoC: owned by epu (ADR-206; [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) "EPU owns its processor, SoC glue and NoC").
- Board designs and V0 to V4 hardware validation: owned by ePhysicalAI-PCB-Hardware-Designs (ADR-206; [master-design.md](master-design.md) §7).
- HAL and drivers: extend `eos/hal` and `eos/drivers`, not a repository here (ADR-206 decision 3; [`integrations/eos/README.md`](../../integrations/eos/README.md)).
- Replacing vendor FPGA tools ([master-design.md](master-design.md) §1).
- Any claim of fabric synthesis, device timing, vendor port, EPU integration, foundry signoff or silicon ([`README.md`](../../README.md), section "Status").

## Context diagram

```mermaid
flowchart LR
  subgraph EFPGA["eFPGA (this repository)"]
    CAT["Profile catalog (configs/)"]
    CLI["efpga.py validate / pack / inspect"]
    RTL["LUT4 + demo tile RTL"]
    SPEC["Draft specs (specs/)"]
  end
  DEV["Researcher / CI runner"] --> CLI
  CLI --> CAT
  DEV -.->|"optional: Icarus Verilog"| RTL
  EPU["epu (processor research)"] -.->|"roadmap copied today, pin is the target (EI21)"| EFPGA
  EFPGA -.->|"EC04 HSI (target, none today)"| EOS["eos HAL and drivers"]
  EFPGA -.->|"EC04 HSI (target)"| EOSIM["EoSim"]
  EFPGA -.->|"pinned RTL fixture (target, EB:B17)"| EBUILD["ebuild adapters"]
  HW["ePhysicalAI-PCB-Hardware-Designs"] -.->|"board facts (target)"| EFPGA
  EXT["Third-party SoC hosts"] -.->|"published contracts only (master-design §7)"| EFPGA
```

Dashed edges are proposed or target relationships; none of them is implemented or tested at 6bcd116 ([`integrations/README.md`](../../integrations/README.md): "No host integration has been executed").

## Deployment or build targets

| Target | What it produces | Evidence |
| --- | --- | --- |
| Host Python (CI uses Python 3.11) | Validator output, demo packets | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml), [`Makefile`](../../Makefile) targets `validate`, `test` |
| RTL simulation (Icarus Verilog, `-g2012`) | `build/tb` simulation binary and a PASS line | [`Makefile`](../../Makefile) target `rtl-test`; not run in CI; not verified (no simulator in the verification environment for this document) |
| Vendor FPGA ports (AMD, Intel, Lattice, Microchip, Gowin) | None; templates with null fields | `platforms/*/port.template.json` (status `unvalidated`) |
| ASIC flows (SKY130, GF180MCU, IHP SG13G2) | None; notes only | [`platforms/asic/README.md`](../../platforms/asic/README.md), [`physical-design/README.md`](../../physical-design/README.md) |

## Current state

- Code that runs: the validator and packet tool ([`tools/cli/efpga.py`](../../tools/cli/efpga.py)) and its 13 unit tests ([`tests/test_starter.py`](../../tests/test_starter.py)). Running `python3 tools/cli/efpga.py validate` at 6bcd116 printed "Validated 12 proposed profiles"; `python3 -m unittest discover -s tests` reported "Ran 13 tests ... OK".
- RTL: one LUT4 and one demo tile with no inter-tile routing, host bus, DMA or configuration controller ([`rtl/README.md`](../../rtl/README.md), [master-design.md](master-design.md) §9). The repository's own [`verification/validation-report.md`](../../verification/validation-report.md) records that RTL simulation was not run; [`verification/requirements.csv`](../../verification/requirements.csv) row R-01 has status `not-executed-here`.
- CI: [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) runs the validator and Python tests on push and pull request; it does not run the RTL testbench.
- Profiles are labelled targets, not capacities: each profile file carries the note "Illustrative unvalidated target" (for example [`configs/small/gen1.yaml`](../../configs/small/gen1.yaml)).

## Target state (v10.2.1)

- eFPGA stays an independent research home for the fabric at layer L1, with X1 to X4 research milestones and no product-gate dependency (ADR-206 decision 2; architecture.md §4.3).
- The configurable fabric and bitstreams are verified by "RTL simulation in CI (EFPGA-1), timing, board test separately" at gate X2 (architecture.md §4.3 artifact table; EI13).
- The epu roadmap is consumed by pinned reference, not a copied table (ADR-206 decision 2; EI21).
- Local records are cited as EFPGA-001 to EFPGA-009 (ADR-206 decision 6; EI02).
- eFPGA produces its share of the EC04 hardware/software interface when a register block exists (contract index EC04; EI13).
- One pinned RTL simulation or synthesis fixture is available to the ebuild silicon adapter (EB:B17).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL simulation does not run in CI (EFPGA-1) | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) has only Python steps | EI13 |
| epu roadmap is a copied table, not a pinned reference | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | EI21 |
| No EC04 HSI artifact | [`specs/registers/README.md`](../../specs/registers/README.md) is a prose table marked "not implemented" | EI13 |
| No tagged release; release identity fields are null | `git tag` is empty; [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) has `source_commit: null`, `graph_sha256: null` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
