# eFPGA: Dependency graph

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

| Dependency | Used by | Version and where pinned |
| --- | --- | --- |
| Python 3 standard library: `argparse`, `json`, `struct`, `sys`, `zlib`, `pathlib` | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | `python-version: '3.11'` in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) (step `actions/setup-python@v5`). The root [`README.md`](../../README.md) says "Python 3.9+"; no file tests 3.9. This document re-ran the tool and tests with local Python 3.15.0 |
| Python 3 standard library: `copy`, `importlib.util`, `json`, `struct`, `unittest`, `zlib`, `pathlib` | [`tests/test_starter.py`](../../tests/test_starter.py) | As above |
| `actions/checkout` | CI job `python` | Tag `@v4` in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| `actions/setup-python` | CI job `python` | Tag `@v5` in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| GitHub-hosted runner | CI job `python` | `runs-on: ubuntu-latest` |
| Icarus Verilog (`iverilog -g2012`, `vvp`) | `make rtl-test` | Not pinned; not installed by CI; command line in [`Makefile`](../../Makefile). Not present in the environment used for this document |
| POSIX `sh` | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) | Not pinned (`set -eu`) |
| GNU Make | [`Makefile`](../../Makefile) | Not pinned |
| Graphviz `dot` | Regenerating the SVGs in [diagrams/](diagrams/README.md) | Not pinned ([diagrams/README.md](diagrams/README.md), [`docs/developer-guide/README.md`](../../docs/developer-guide/README.md)) |

There is no lock file because there are no package dependencies: no `requirements.txt`, `pyproject.toml`, `package.json` or HDL package manifest exists at 6bcd116.

### Vendored and candidate third-party components

No third-party source is vendored ([`third-party/README.md`](../../third-party/README.md): "No upstream source is bundled"; [`LICENSE`](../../LICENSE): "No upstream code is bundled at this time"). [`third-party/candidates.md`](../../third-party/candidates.md) lists candidates that are "not installed, bundled or verified":

| Candidate | Proposed evaluation | Subsystem that would use it |
| --- | --- | --- |
| FABulous, OpenFPGA | Fabric generator architecture and flow | `tools/fabric-generator/` |
| Yosys | User synthesis and mapping | `tools/synthesis/`, `tools/technology-mapping/` |
| nextpnr, VTR | Placement, routing and architecture research | `tools/placement/`, `tools/routing/`, `research/architectures/` |
| Verilator, Icarus, cocotb | RTL simulation and testbench | `verification/`, `sim/` |
| SymbiYosys | Formal verification | `verification/formal/` |
| OpenROAD, LibreLane, KLayout | ASIC flow and layout inspection | `physical-design/`, `platforms/asic/` |
| LiteX, Amaranth | SoC prototypes and hardware construction | `integrations/`, `examples/third-party-soc/` |
| CIRCT, MLIR | Later compiler infrastructure | `tools/` |
| OpenTitan | Security architecture reference | `rtl/security/`, `specs/security/` |

Vendor FPGA tools and ASIC PDKs (SKY130, GF180MCU, IHP SG13G2) are named only as future, user-installed dependencies ([`platforms/asic/README.md`](../../platforms/asic/README.md), [`docs/vendor-support/README.md`](../../docs/vendor-support/README.md)); none is bundled.

## Organisation repositories consumed and consuming

| Repository | Direction | Today | Target |
| --- | --- | --- | --- |
| epu | Consumed (roadmap data) | Copied table in [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) and [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md); neither records an epu commit | Pinned epu commit reference checked in `ci.yml` (ADR-206 decision 2 and verification table; EI21) |
| epu | Consuming (fabric IP) | Proposed only: [`integrations/epu/README.md`](../../integrations/epu/README.md), [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) | Exact eFPGA release, commit, artifact digest, profile and interface revision (EFPGA-007) |
| eos | Consuming (EC04, FPGA adapter) | Proposed only: [`integrations/eos/README.md`](../../integrations/eos/README.md) | EC04 HSI consumed by `eos/hal` and `eos/drivers` (ADR-206 decision 3); "eos FPGA adapter" in register entry L07 |
| EoSim | Consuming (EC04, behavioural model) | Proposed only: [`integrations/EoSim/README.md`](../../integrations/EoSim/README.md), [`platforms/virtual/README.md`](../../platforms/virtual/README.md) | EC04 consumer |
| ebuild | Consuming (RTL fixture) | Proposed only: [`integrations/ebuild/README.md`](../../integrations/ebuild/README.md) | Pinned RTL simulation or synthesis fixture for the silicon adapter (EB:B17) |
| eBoot | Consuming (reset and configuration contract) | Proposed only: [`integrations/eBoot/README.md`](../../integrations/eBoot/README.md) | No organisation contract names eFPGA with eBoot (see gaps) |
| eAI | Consuming (accelerator capabilities) | Proposed only: [`integrations/eAI/README.md`](../../integrations/eAI/README.md) | No organisation contract or catalog row places fabric accelerators (see gaps) |
| eIPC, EoStudio | Consuming | Proposed notes: [`integrations/eIPC/README.md`](../../integrations/eIPC/README.md), [`integrations/EoStudio/README.md`](../../integrations/EoStudio/README.md) | No organisation contract names eFPGA with these repositories |
| ePhysicalAI-PCB-Hardware-Designs | Peer (EC04 co-producer) | Not referenced by code | Board facts and board HSI stay there (ADR-206 decision 1) |
| `.github` | Governance | CI file not on the allowlist ([eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1)) | Allowlisted `ci.yml` and `release.yml`, reusable approval gate |

## Dependency diagram

Solid edges are current; dashed edges are target relationships.

```mermaid
flowchart LR
  PY["Python 3 standard library (CI 3.11)"] --> CLI["tools/cli/efpga.py"]
  CLI --> TESTS["tests/test_starter.py"]
  IV["Icarus Verilog (optional, unpinned)"] --> SIM["make rtl-test"]
  GHA["actions/checkout@v4, actions/setup-python@v5"] --> CI[".github/workflows/validate.yml"]
  CI --> CLI
  CI --> TESTS
  DOT["Graphviz dot (unpinned)"] --> SVG["docs/architecture/diagrams/*.svg"]
  EPU["epu"] -.->|"copied table today, pin is the target"| ROAD["releases/compatibility/epu-targets.json"]
  ROAD --> TESTS
  SIM -.->|"target: pinned fixture (EB:B17)"| EBUILD["ebuild"]
  HSI["EC04 register description (target)"] -.-> EOS["eos FPGA adapter (L07)"]
  HSI -.-> EOSIM["EoSim"]
  REL["eFPGA release (target, EC07)"] -.-> EPUC["epu SoC integration"]
  CAND["third-party/candidates.md (none installed)"] -.-> TOOLS["tools/, verification/, physical-design/"]
```

## Licence notes

- `rtl/`, `ip/` and `physical-design/` are under CERN-OHL-P-2.0; everything else is Apache-2.0 ([`LICENSE`](../../LICENSE), [`LICENSE-CERN-OHL-P-2.0`](../../LICENSE-CERN-OHL-P-2.0), [`LICENSE-APACHE-2.0`](../../LICENSE-APACHE-2.0)).
- [`docs/licensing/README.md`](../../docs/licensing/README.md) and [`CHANGELOG.md`](../../CHANGELOG.md) record this as a decision of 2026-12-11 and ask for counsel review of patent grants and commercial integration. [decisions.md](decisions.md) EFPGA-009 still reads "Pending owner review", and the release manifest says `pending-owner-approval` (EI35).
- Restricted PDKs and vendor tools are excluded from public releases ([`docs/licensing/README.md`](../../docs/licensing/README.md), [`CONTRIBUTING.md`](../../CONTRIBUTING.md)). EB:B17 adds "License checks for user-installed vendor tooling" as an acceptance criterion, and register entry V1033 asks for review of exact PDK and data rights.
- Soft cores mapped as user IP need licence review ([`ip/processors/README.md`](../../ip/processors/README.md)).

## Current state

The repository has no build-time or runtime dependency on any organisation repository. Its only external inputs are the Python standard library, two GitHub Actions (`@v4`, `@v5`) on an `ubuntu-latest` runner and, for the optional RTL step, an unpinned Icarus Verilog. The one organisation relationship that exists in files is the copied epu table, which records no epu commit.

## Target state (v10.2.1)

- The epu roadmap is consumed by pinned reference, checked in eFPGA `ci.yml` (ADR-206 verification table; EI21).
- RTL simulation with a pinned simulator in CI, plus verilator lint (ADR-206 verification table; EI13); the simulator version is part of the evidence record (ADR-208 decision 2).
- A pinned RTL fixture is consumable by the ebuild silicon adapter, with licence checks for any user-installed vendor tool (EB:B17).
- Dependencies are pinned to exact versions and recorded with licence and provenance ([`third-party/README.md`](../../third-party/README.md); EFPGA-007; architecture.md §4.3 "inputs stay reproducible, tool access stays licensed").
- eFPGA releases carry an SBOM and provenance in an EC07 component manifest (EI27).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| epu roadmap copied, not pinned; no epu commit recorded | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | EI21 |
| No pinned simulator and no pinned RTL fixture for ebuild | [`Makefile`](../../Makefile) `rtl-test` has no version; CI installs no simulator | EB:B17, EI13 |
| README Python floor (3.9+) not verified; CI runs only 3.11 | [`README.md`](../../README.md) "Quick start"; [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) step "Keep README claims consistent with evidence" |
| Licence status disagrees between files | [`docs/licensing/README.md`](../../docs/licensing/README.md), [decisions.md](decisions.md), [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI35) |
| No organisation contract covers the eBoot, eAI and epu consumption that `integrations/` describes | `integrations/eBoot/`, `integrations/eAI/`, `integrations/epu/` READMEs; contract index | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package; see [DATA-FLOW.md](DATA-FLOW.md#gaps)) |
