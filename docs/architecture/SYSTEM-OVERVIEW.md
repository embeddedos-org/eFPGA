# eFPGA: System overview

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eFPGA is the research home for a vendor-neutral, parameterized FPGA and embedded FPGA (eFPGA) fabric. ADR-206 decision 2 makes it the owner of the configurable fabric in the organisation, and the [component catalog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md) row "Silicon/RTL/IP/analog/PDK" names it as the home for "fabric/bitstream", with output "qualified RTL/netlist/bitstream" under the X gates. The [master design](master-design.md) §1 states the intended scope: reusable programmable logic IP for standalone research, embedded SoC integration, FPGA-on-FPGA emulation, virtual platforms and later chiplets, starting from a small synchronous static fabric.

What the repository holds at 6bcd116:

- A profile catalog of twelve proposed fabric profiles, three families (S, M, L) times four research generations (G1 to G4): [`configs/catalog.json`](../../configs/catalog.json) and `configs/<small|medium|large>/gen<N>.yaml`, described by [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json).
- A standard-library Python tool that validates the catalog and writes and reads a 12-byte educational demo packet (EFPD v1): [`tools/cli/efpga.py`](../../tools/cli/efpga.py), format in [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md), with 13 unit tests in [`tests/test_starter.py`](../../tests/test_starter.py).
- One LUT4 primitive and one demo tile in SystemVerilog: [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv), [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv), with a testbench in [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv).
- Draft specifications and scope notes for planned work under `specs/`, `rtl/`, `tools/`, `software/`, `sim/`, `verification/`, `platforms/`, `physical-design/`, `ip/`, `integrations/`, `delivery/`, `benchmarks/` and `research/`. 173 of the 236 files tracked at 6bcd116 are `README.md` scope notes. Each subsystem is described in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystems).

## Out of scope

- Processor cores, ISA and NoC: owned by epu (ADR-206 decision 2; [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) "EPU owns its processor, SoC glue and NoC").
- Board designs, board HSI and V0 to V4 hardware validation: owned by ePhysicalAI-PCB-Hardware-Designs (ADR-206 decision 1; [master-design.md](master-design.md) §7).
- HAL and drivers: extend `eos/hal` and `eos/drivers`, not a repository here (ADR-206 decision 3; [`integrations/eos/README.md`](../../integrations/eos/README.md)). The scope notes in `software/hal/` and `software/drivers/` conflict with this and are recorded as a gap.
- Model admission and inference software: owned by eAI ([`integrations/eAI/README.md`](../../integrations/eAI/README.md); ADR-207 decision 3).
- Replacing vendor FPGA tools ([master-design.md](master-design.md) §1).
- Any claim of fabric synthesis, device timing, vendor port, EPU integration, foundry signoff or silicon ([`README.md`](../../README.md), section "Status").

## Context diagram

```mermaid
flowchart LR
  subgraph EFPGA["eFPGA (this repository, zone Z5)"]
    CAT["Profile catalog (configs/)"]
    CLI["efpga.py validate / pack / inspect"]
    RTL["LUT4 + demo tile RTL"]
    SPEC["Draft specs (specs/)"]
  end
  DEV["Researcher / CI runner"] --> CLI
  CLI --> CAT
  DEV -.->|"optional: Icarus Verilog"| RTL
  EPU["epu (processor research)"] -.->|"roadmap copied today, pin is the target (EI21)"| EFPGA
  EFPGA -.->|"pinned fabric IP (target, EFPGA-007)"| EPU
  EFPGA -.->|"EC04 HSI (target, none today)"| EOS["eos HAL, drivers, FPGA adapter (L07)"]
  EFPGA -.->|"EC04 HSI (target)"| EOSIM["EoSim"]
  EFPGA -.->|"pinned RTL fixture (target, EB:B17)"| EBUILD["ebuild adapters"]
  HW["ePhysicalAI-PCB-Hardware-Designs"] -.->|"board facts (target)"| EFPGA
  EXT["Third-party SoC hosts"] -.->|"published contracts only (master-design §7)"| EFPGA
  EFPGA -.->|"release via release.yml (target, EI27)"| ORG[".github release signer"]
```

Dashed edges are proposed or target relationships; none of them is implemented or tested at 6bcd116 ([`integrations/README.md`](../../integrations/README.md): "No host integration has been executed").

## Position in the organisation design

| Dimension | Placement | Source |
| --- | --- | --- |
| Runtime layer | L1 silicon and physical ("epu and eFPGA research") | architecture.md §1.2 |
| Service family | L hardware ("ePhysicalAI-PCB-Hardware-Designs/epu/eFPGA/eos/EoSim") | Component catalog, "Mapping the 12 service families" |
| Catalog cluster | Silicon/RTL/IP/analog/PDK, home for fabric and bitstream | Component catalog |
| Gates | X1 to X4 research; artifact class "Configurable fabric and bitstreams" at X2 | architecture.md §4.3; ADR-206 decision 2 |
| Zone | Z5 engineering and CI for everything in the repository today | ADR-207; architecture.md §5.3 |
| End-to-end stages | Stage 3 (owning repo, RTL simulation lane), stage 4 (EB:B17), stage 12 (EFPGA- prefix) | [end-to-end flow](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md) |

The full traceability table is in [README.md](README.md#design-flow-traceability).

## Deployment or build targets

| Target | What it produces | Evidence |
| --- | --- | --- |
| Host Python (CI uses Python 3.11) | Validator output, demo packets | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml), [`Makefile`](../../Makefile) targets `validate`, `test` |
| RTL simulation (Icarus Verilog, `-g2012`) | `build/tb` simulation binary and a PASS line | [`Makefile`](../../Makefile) target `rtl-test`; not run in CI; not verified (no simulator in the verification environment for this document) |
| Vendor FPGA ports (AMD, Intel, Lattice, Microchip, Gowin) | None; templates with null fields | `platforms/*/port.template.json` (status `unvalidated`) |
| ASIC flows (SKY130, GF180MCU, IHP SG13G2) | None; notes only | [`platforms/asic/README.md`](../../platforms/asic/README.md), [`physical-design/README.md`](../../physical-design/README.md) |
| Virtual platform (EoSim behavioural model) | None; note only | [`platforms/virtual/README.md`](../../platforms/virtual/README.md) |

## Current state

- Code that runs: the validator and packet tool ([`tools/cli/efpga.py`](../../tools/cli/efpga.py)) and its 13 unit tests ([`tests/test_starter.py`](../../tests/test_starter.py)). Re-run for this document at 6bcd116: `python3 tools/cli/efpga.py validate` printed "Validated 12 proposed profiles"; `python3 -m unittest discover -s tests` reported "Ran 13 tests ... OK".
- RTL: one LUT4 and one demo tile with no inter-tile routing, host bus, DMA or configuration controller ([`rtl/README.md`](../../rtl/README.md), [master-design.md](master-design.md) §9). The repository's own [`verification/validation-report.md`](../../verification/validation-report.md) records that RTL simulation was not run; [`verification/requirements.csv`](../../verification/requirements.csv) row R-01 has status `not-executed-here`.
- CI: [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) runs the validator and Python tests on push and pull request; it does not run the RTL testbench.
- Profiles are labelled targets, not capacities: each profile carries the note "Illustrative unvalidated target" (for example [`configs/small/gen1.yaml`](../../configs/small/gen1.yaml)).

## Target state (v10.2.1)

- eFPGA stays an independent research home for the fabric at layer L1, with X1 to X4 research milestones and no product-gate dependency (ADR-206 decision 2; architecture.md §4.3).
- The configurable fabric and bitstreams are verified by "RTL simulation in CI (EFPGA-1), timing, board test separately" at gate X2 (architecture.md §4.3 artifact table; EI13). Register entries HW26 ("Named board/bitstream and measured timing/workload") and L07 ("Qualify signed bitstream and hardware interface in a defined experiment; preserve conventional fallback") give the X2 acceptance.
- The epu roadmap is consumed by pinned reference, not a copied table (ADR-206 decision 2; EI21).
- Local records are cited as EFPGA-001 to EFPGA-009 (ADR-206 decision 6; EI02).
- eFPGA produces its share of the EC04 hardware/software interface when a register block exists (contract index EC04; EI13).
- One pinned RTL simulation or synthesis fixture is available to the ebuild silicon adapter (EB:B17).
- Releases go through `release.yml` with an EC07 component manifest (EI27); CI results are typed (EI28).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL simulation does not run in CI (EFPGA-1) | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) has only Python steps | EI13 |
| epu roadmap is a copied table, not a pinned reference | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | EI21 |
| No EC04 HSI artifact | [`specs/registers/README.md`](../../specs/registers/README.md) is a prose table marked "not implemented" | EI13 |
| No tagged release; release identity fields are null | No git tag; [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) has `source_commit: null`, `graph_sha256: null` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI27) |
| Register entry L07 ("eFPGA research + eos FPGA adapter") and HW26 are allocated to no backlog item, and neither says whether "bitstream" means the outer vendor bitstream of an FPGA emulation board or the inner fabric configuration | Capability register L07, HW26; [`platforms/README.md`](../../platforms/README.md) "separate outer and inner bitstreams"; backlog has no L07 or HW26 reference | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| `software/hal/` and `software/drivers/` conflict with ADR-206 decision 3 | [`software/README.md`](../../software/README.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
