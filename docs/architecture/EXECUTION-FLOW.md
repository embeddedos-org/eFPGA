# eFPGA: Execution flow

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The two target toolchains (manufacturing and user programming) and the proposed configuration lifecycle are described in [master-design.md](master-design.md) §5 and §6 and drawn in [diagrams/README.md](diagrams/README.md) (`pipelines`, `configuration`). Neither toolchain exists yet ([`tools/README.md`](../../tools/README.md): "Only the demo CLI is implemented"). This file covers what runs today.

## Entry points

| Entry point | Command | Defined in |
| --- | --- | --- |
| Validate profiles | `python3 tools/cli/efpga.py validate` or `make validate` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) `main`; [`Makefile`](../../Makefile) |
| Unit tests | `python3 -m unittest discover -s tests -v` or `make test` (runs `validate` first) | [`tests/test_starter.py`](../../tests/test_starter.py); [`Makefile`](../../Makefile) |
| Pack a demo packet | `python3 tools/cli/efpga.py pack --lut 0x6996 --output <path>` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) |
| Inspect a demo packet | `python3 tools/cli/efpga.py inspect <path>` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) |
| Demo script | `sh examples/standalone/run_demo.sh` | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) |
| RTL smoke test | `make rtl-test` (Icarus Verilog `-g2012`, then `vvp build/tb`) | [`Makefile`](../../Makefile); [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) |

There is no service, boot path or library package. The RTL has no top level beyond the testbench.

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
  loop each of 12 entries
    V->>F: read profile file
    V->>P: validate_profile(data)
    P-->>V: product_id or ValueError
  end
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
  C->>FS: write 12 bytes (header + CRC32)
  U->>C: inspect build/parity.demo
  C->>FS: read bytes
  C-->>U: decoded JSON
  Note over C,T: No connection: the RTL does not read the packet
  U->>TB: make rtl-test (optional)
  TB->>T: reset, cfg_load with 0x6996
  TB->>T: drive a = 0..15, check y equals parity
  TB->>T: cfg_load registered with 0xAAAA, check capture and hold
  TB-->>U: "PASS: LUT4 demo tile" or fatal stop
```

## Build, test and release flow through the allowlisted workflows

| Step | Where it runs today | Allowlisted file in the organisation policy |
| --- | --- | --- |
| Validator and 13 Python tests on push and pull request | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) (job `python`) | `validate.yml` is not on the allowlist; jobs belong in `ci.yml` (organisation `governance/workflows.json`) |
| RTL simulation | Not in CI; local `make rtl-test` only | `ci.yml` (end-to-end flow stage 3: "eFPGA `ci.yml`: RTL simulation (EFPGA-1, job TBD)"; architecture.md §12 names `ci.yml:rtl-sim` as proposed) |
| Workflow guard and approval gate | Not present | `ci.yml` calling the organisation reusable guard and approval gate |
| Release | No release workflow and no tag; [`releases/README.md`](../../releases/README.md) says "This draft has no signed release" | `release.yml` |

```mermaid
flowchart LR
  PUSH["push or pull_request"] --> VAL["validate.yml job python"]
  VAL --> S1["efpga.py validate"]
  S1 --> S2["unittest discover -s tests"]
  S2 --> RES["pass or fail in Actions log"]
  LOCAL["make rtl-test (local, optional)"] -.->|"target: ci.yml rtl-sim (EI13)"| RES
```

## Place in the end-to-end flow

| Stage | What the flow says about eFPGA | Current state here |
| --- | --- | --- |
| Stage 3: Hardware design and validation | Owning repos include "epu and eFPGA (processor and fabric research, X1 to X4)"; gates list EI13 silicon research; evidence lane "eFPGA `ci.yml`: RTL simulation (EFPGA-1, job TBD)" | No RTL simulation in CI; no `ci.yml` |
| Stage 4: Native build | EB:B17 "silicon and model adapters come later" | No fixture published for ebuild |
| Stage 12: Feedback and change | eFPGA has "a local series that must be prefixed, for example EFPGA-001" | [decisions.md](decisions.md) still uses 001 to 009 |

## Current state

Execution is limited to the Python tool, its tests and an optional local RTL simulation. CI runs on every push and pull request without an approval gate, from a workflow file name that the organisation allowlist does not include ([`.github/workflows/validate.yml`](../../.github/workflows/validate.yml)). The RTL PASS line in the README is an expected result; it was not reproduced for this document (no simulator installed in the verification environment) and the repository's own [`verification/validation-report.md`](../../verification/validation-report.md) says RTL simulation was not run.

## Target state (v10.2.1)

- `ci.yml` runs the validator, the Python tests, RTL simulation with iverilog and verilator lint, and the pinned epu reference check (ADR-206 verification table; EI13; EI21).
- Pull-request CI/CD runs after an approving review, through the organisation workflow guard and approval gate (organisation workflow allowlist).
- Any release goes through `release.yml`; signing stays with the release signer under `.github` release rules and is not available to pull-request CI (ADR-205 decisions 1 and 8).
- RTL simulation results are typed evidence; a missing simulator is "not run", never "pass" (ADR-208 decision 3).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL simulation is not a CI step (EFPGA-1) | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | EI13 |
| Workflow file outside the allowlist; no guard or approval gate | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) is the only workflow | [eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1) |
| No verilator lint step named by ADR-206 verification | No verilator invocation in [`Makefile`](../../Makefile) or CI | EI13 |
| No release path | No `release.yml`, `git tag` empty | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| Local records not prefixed (stage 12) | [decisions.md](decisions.md) | EI02 |
