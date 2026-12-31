# eFPGA: Execution flow

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The two target toolchains (manufacturing and user programming) and the proposed configuration lifecycle are described in [master-design.md](master-design.md) §5 and §6 and drawn in [diagrams/README.md](diagrams/README.md) (`pipelines`, `configuration`). Neither toolchain exists yet ([`tools/README.md`](../../tools/README.md): "Only the demo CLI is implemented"). This file covers what runs today and where the repository sits in the organisation's build, update and qualification flows.

## Entry points

| Entry point | Command | Defined in | Output |
| --- | --- | --- | --- |
| Validate profiles | `python3 tools/cli/efpga.py validate` or `make validate` | `main` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py); [`Makefile`](../../Makefile) | "Validated 12 proposed profiles" |
| Unit tests | `python3 -m unittest discover -s tests -v` or `make test` (runs `validate` first) | [`tests/test_starter.py`](../../tests/test_starter.py); [`Makefile`](../../Makefile) | 13 test results |
| Pack a demo packet | `python3 tools/cli/efpga.py pack --lut 0x6996 [--registered] --output <path>` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | `Wrote demo packet: <path>` |
| Inspect a demo packet | `python3 tools/cli/efpga.py inspect <path>` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | Indented JSON |
| Demo script | `sh examples/standalone/run_demo.sh` | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) | `build/parity.demo` and its JSON |
| RTL smoke test | `make rtl-test`: `mkdir -p build`, `iverilog -g2012 -s tb_demo_tile -o build/tb rtl/primitives/lut/efpga_lut4.sv rtl/tiles/efpga_demo_tile.sv verification/unit/tb_demo_tile.sv`, `vvp build/tb` | [`Makefile`](../../Makefile); [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) | `PASS: LUT4 demo tile` or a `$fatal` stop |

There is no service, boot path, daemon or library package. The RTL has no top level beyond the testbench.

## Main sequence diagrams

Validator and tests (the only path CI runs):

```mermaid
sequenceDiagram
  participant U as Developer or CI
  participant C as efpga.py main
  participant V as validate_catalog
  participant P as validate_profile
  participant F as configs/ files
  U->>C: validate
  C->>V: validate_catalog(ROOT)
  V->>F: read catalog.json
  loop each catalog entry
    V->>V: check id, path, status against derived map
    V->>F: read profile file
    V->>P: validate_profile(data)
    P-->>V: product_id or ValueError
  end
  V->>V: require all 12 IDs seen
  V-->>C: sorted IDs
  C-->>U: "Validated 12 proposed profiles", exit 0
```

Demo packet and RTL demonstration (two separate paths):

```mermaid
sequenceDiagram
  participant U as Developer
  participant C as efpga.py
  participant FS as build/parity.demo
  participant TB as tb_demo_tile
  participant T as efpga_demo_tile
  U->>C: pack --lut 0x6996 --output build/parity.demo
  C->>C: pack_demo: struct.pack header + CRC32
  C->>FS: write 12 bytes
  U->>C: inspect build/parity.demo
  C->>FS: read bytes
  C->>C: unpack_demo: length, magic, version, flags, CRC
  C-->>U: decoded JSON
  Note over C,T: No connection: the RTL does not read the packet
  U->>TB: make rtl-test (optional, needs Icarus Verilog)
  TB->>T: reset, then cfg_load with 16'h6996
  TB->>T: drive a = 0..15, check y equals parity
  TB->>T: cfg_load registered with 16'hAAAA, check clear, capture, hold, second capture
  TB->>T: second reset
  TB-->>U: "PASS: LUT4 demo tile" or $fatal
```

## Build, test and release flow through the allowlisted workflows

The only workflow is [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml): name "Starter validation", trigger `on: [push, pull_request]`, one job `python` on `ubuntu-latest` with four steps: `actions/checkout@v4`, `actions/setup-python@v5` (`python-version: '3.11'`), `run: python3 tools/cli/efpga.py validate`, `run: python3 -m unittest discover -s tests -v`. It sets no `timeout-minutes` and uploads no artifact.

| Step | Where it runs today | Allowlisted file in the organisation policy |
| --- | --- | --- |
| Validator and 13 Python tests on push and pull request | `validate.yml` job `python` | `validate.yml` is not on the allowlist; jobs belong in `ci.yml` (organisation `governance/workflows.json`; [eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1)) |
| RTL simulation with iverilog and verilator lint | Not in CI; local `make rtl-test` only, no lint | `ci.yml` (ADR-206 verification table; end-to-end flow stage 3 "eFPGA `ci.yml`: RTL simulation (EFPGA-1, job TBD)"; architecture.md §12.1 names `ci.yml:rtl-sim` as proposed) |
| Pinned epu reference check | Not present | `ci.yml` (ADR-206 verification table; EI21) |
| Workflow guard and approval gate | Not present | `ci.yml` calling the organisation reusable guard and approval gate |
| Typed results for each job | Not present | `ci.yml` (EI28; ADR-208 decision 2) |
| Release | No release workflow and no tag; [`releases/README.md`](../../releases/README.md): "This draft has no signed release" | `release.yml` (EI27; ADR-205 decision 8) |

```mermaid
flowchart LR
  PUSH["push or pull_request"] --> VAL["validate.yml job python (ubuntu-latest)"]
  VAL --> S0["checkout@v4, setup-python@v5 3.11"]
  S0 --> S1["efpga.py validate"]
  S1 --> S2["unittest discover -s tests -v"]
  S2 --> RES["pass or fail in Actions log"]
  LOCAL["make rtl-test (local, optional)"] -.->|"target: ci.yml rtl-sim + verilator lint (EI13)"| RES
  RES -.->|"target: typed results (EI28)"| EV["evidence store (EI18)"]
  TAG["tag (none today)"] -.->|"target: release.yml (EI27)"| SIGN["independent signer (flow F24)"]
```

## Place in the organisation flows

### Build DAG (diagram 05)

[`diagrams/05-build-dag.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/05-build-dag.mmd) has no node for RTL simulation, fabric generation or bitstream compilation, although [diagram 01](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/01-ecosystem.mmd) names "RTL" in its build node and EB:B17 asks for a pinned RTL fixture. The nearest nodes are:

| Diagram 05 node | eFPGA input it would take | State |
| --- | --- | --- |
| `ENV` "Pinned host, tools and SDK" | Pinned simulator, lint tool and, later, synthesis tools | Not implemented: Icarus Verilog unpinned ([`Makefile`](../../Makefile)) |
| `HSI` "Pinned HSI and board bindings" | EC04 register description of the fabric host interface | Not implemented: prose only ([`specs/registers/README.md`](../../specs/registers/README.md)) |
| `VERIFY` "Declared test suites + artifact manifests" | RTL simulation and Python test results | Partial: Python tests in CI; RTL not in CI |
| `REL` "Release candidate + SBOM + provenance" | eFPGA component manifest (EC07) | Not implemented |

The missing RTL and fabric lane in diagram 05 is recorded as a design-package gap.

### Update and feedback loop (diagram 07)

[`diagrams/07-update-feedback.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/07-update-feedback.mmd) applies in two halves:

- **Change control (nodes `ISSUE`, `PLAN`, `TEST`, `APPROVE`).** Design changes start as an issue from [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) and an ADR ([`CONTRIBUTING.md`](../../CONTRIBUTING.md)); local records are cited EFPGA-001 to EFPGA-009 (end-to-end flow stage 12). `TEST` "in allowlisted workflows" is not met (eFPGA#1). `APPROVE` "release signature" has no release path (EI27).
- **Field update (nodes `STAGE`, `COMP`, `TRIAL`, `COMMIT`, `REC`).** Not applicable today: no configuration is delivered to a device. The draft fabric lifecycle (RESET/ISOLATED, STAGED, VERIFIED, APPLYING, READY, error to isolated) in [`specs/configuration/README.md`](../../specs/configuration/README.md) has the same shape as `STAGE`, `COMP`, `TRIAL` and `REC`. Which updater carries a fabric configuration is not stated by the design (see gaps).

### Qualification lanes (diagram 08 and baseline diagrams 07 and 08)

eFPGA appears as node `X` "X1-X4: native, epu, eFPGA research" in [`diagrams/08-qualification-lanes.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/08-qualification-lanes.mmd), joined to `E5` (G9 profile expansion) by "only qualified outputs". In [`baseline/diagrams/07-engineering.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/diagrams/07-engineering.mmd) it is node `F` "FPGA verification and benchmark"; in [`baseline/diagrams/08-gates.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/diagrams/08-gates.mmd) it is `X2` "FPGA X2". The repository has reached none of these gates; no product gate depends on it (ADR-206 decision 2).

The repository's own [`ROADMAP.md`](../../ROADMAP.md) uses milestones v0.1 to v1.0 and states no X gate. The mapping below is this document's reading, offered for review, not a recorded decision:

| ROADMAP milestone | Exit evidence in ROADMAP.md | Nearest organisation gate and evidence |
| --- | --- | --- |
| v0.1 Architecture, profile schema, LUT demo | Profile tests; reviewed ADRs; licence decision | Experimental floor (ADR-208 decision 4); EFPGA-1 RTL simulation in CI (EI13) |
| v0.2 to v0.4 Logic tile, routing, generator, compiler and bitstream | RTL simulation, mux and routing tests; deterministic build; round-trip compile | X2 preparation: HW23 to HW25; roadmap X02 "FPGA RTL, UVM/assertions/CDC/RDC, HSI" |
| v0.5 Commercial FPGA emulation | Named board, constraints, measured timing and lab results | X2 exit: HW26 "Named board/bitstream and measured timing/workload" |
| v0.6 Memory and DSP tiles | Golden models and boundary tests | X2 |
| v0.7 Secure configuration and runtime | Threat model, authenticated update and recovery tests | L07 "Qualify signed bitstream and hardware interface in a defined experiment" |
| v0.8 EPU, EoS, EoSim integration | Pinned dependency, interface conformance and system tests | EC04, EI13 |
| v0.9 ASIC implementation research | PDK authorization, PPA estimates, DFT plan | X3 (architecture.md §4.3 "epu / eFPGA with partners") |
| v1.0 First reviewed IP release | Published scope, reproducibility and evidence | EC07 release through `release.yml` (EI27) |

```mermaid
flowchart LR
  V01["v0.1 today"] -.-> X1["X1 EPU study (epu)"]
  X1 -.-> X2["X2 FPGA: v0.2 to v0.8, HW23 to HW26, L07"]
  X2 -.-> X3["X3 conditional ASIC: v0.9, HW28"]
  X3 -.-> X4["X4 silicon: HW29"]
  X2 -.->|"only qualified outputs"| G9["G9 profile expansion"]
  X4 -.-> G9
```

## Place in the end-to-end flow

| Stage | What the flow says about eFPGA | Current state here |
| --- | --- | --- |
| Stage 3: Hardware design and validation | Owning repos include "epu and eFPGA (processor and fabric research, X1 to X4)"; gates list EI13; evidence lane "eFPGA `ci.yml`: RTL simulation (EFPGA-1, job TBD)" | Not implemented: no RTL simulation in CI; no `ci.yml` |
| Stage 4: Native build | EB:B17 "silicon and model adapters come later"; contracts EC04 | Not implemented: no fixture published for ebuild |
| Stage 5: Verification | Typed receipts (EC06) from domain owners | Not implemented: CI log only (EI28) |
| Stage 7: Release | Candidate, SBOM, provenance, release record | Not implemented: no tag, no `release.yml` (EI27) |
| Stages 8 to 11: Factory, deploy, operate, update | No eFPGA role stated | Not applicable today; a configured fabric has no runtime placement (see gaps) |
| Stage 12: Feedback and change | eFPGA has "a local series that must be prefixed, for example EFPGA-001" | Partial: design issue template exists; [decisions.md](decisions.md) still numbers 001 to 009 |

## Current state

Execution is limited to the Python tool, its tests, the demo script and an optional local RTL simulation. CI runs on every push and pull request without an approval gate, from a workflow file name that the organisation allowlist does not include. The RTL PASS line in the root README is an expected result; it was not reproduced for this document (no simulator in the verification environment: `which iverilog verilator` found neither), and [`verification/validation-report.md`](../../verification/validation-report.md) says RTL simulation was not run.

## Target state (v10.2.1)

- `ci.yml` runs the validator, the Python tests, RTL simulation with iverilog and verilator lint, and the pinned epu reference check (ADR-206 verification table; EI13; EI21), each emitting typed results (EI28).
- Pull-request CI/CD runs after an approving review, through the organisation workflow guard and approval gate (organisation workflow allowlist).
- Any release goes through `release.yml`; signing stays with the release signer and is not available to pull-request CI (ADR-205 decisions 1 and 8; EI27).
- RTL simulation results are typed evidence; a missing simulator is "not run", never "pass" (ADR-208 decision 3).
- One pinned RTL fixture is callable by the ebuild silicon adapter (EB:B17).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL simulation and verilator lint are not CI steps (EFPGA-1) | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | EI13 |
| Workflow file outside the allowlist; no guard or approval gate | `validate.yml` is the only workflow | [eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1) |
| No release path | No `release.yml`; no git tag | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI27) |
| Local records not prefixed (stage 12) | [decisions.md](decisions.md) | EI02 |
| Diagram 05 build DAG has no RTL, fabric-generation or bitstream lane, while diagram 01 and EB:B17 include RTL builds | Organisation `diagrams/05-build-dag.mmd`, `diagrams/01-ecosystem.mmd`; backlog EB:B17 | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| ROADMAP milestones are not mapped to X1 to X4 gates or to register entries HW23 to HW26 and L07 | [`ROADMAP.md`](../../ROADMAP.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| No updater or flow is named for delivering a fabric configuration to a device (diagram 07 field-update half; stages 8 to 11) | Organisation `diagrams/07-update-feedback.mmd`; end-to-end flow stages 8 to 11 name no eFPGA role | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
