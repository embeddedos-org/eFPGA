# eFPGA: Dependency graph

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

| Dependency | Used for | Version and where pinned |
| --- | --- | --- |
| Python 3 standard library (`argparse`, `json`, `struct`, `sys`, `zlib`, `pathlib`, `unittest`, `importlib`, `copy`) | Validator, packet tool, tests | CI uses `python-version: '3.11'` in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml). The README states "Python 3.9+"; no file pins or tests 3.9 |
| GitHub Actions `actions/checkout`, `actions/setup-python` | CI | Major-version tags `@v4` and `@v5` in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| Icarus Verilog with `-g2012` | Optional RTL simulation (`make rtl-test`) | Not pinned; not installed by CI; command line in [`Makefile`](../../Makefile) |
| GNU Make | Convenience targets | Not pinned ([`Makefile`](../../Makefile)) |
| Graphviz `dot` | Regenerating diagram SVGs | Not pinned ([`diagrams/README.md`](diagrams/README.md)) |
| Candidate tools (FABulous, OpenFPGA, Yosys, nextpnr, VTR, Verilator, cocotb, SymbiYosys, OpenROAD, LiteX, CIRCT and others) | Future flows | Not installed, bundled or verified ([`third-party/candidates.md`](../../third-party/candidates.md)) |

No third-party source is vendored ([`third-party/README.md`](../../third-party/README.md), [`LICENSE`](../../LICENSE)). There is no lock file because there are no package dependencies.

## Organisation repositories consumed and consuming

| Repository | Direction | Today | Target |
| --- | --- | --- | --- |
| epu | Consumed (roadmap data) | Copied table in [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) and [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | Pinned epu commit reference (ADR-206; EI21) |
| epu | Consuming (fabric IP) | Proposed only: [`integrations/epu/README.md`](../../integrations/epu/README.md), [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) | Exact eFPGA release, commit, artifact digest, profile and interface revision (EFPGA-007) |
| eos | Consuming (EC04) | Proposed only: [`integrations/eos/README.md`](../../integrations/eos/README.md) | EC04 HSI consumed by `eos/hal` and `eos/drivers` (ADR-206 decision 3) |
| EoSim | Consuming (EC04, behavioural model) | Proposed only: [`integrations/EoSim/README.md`](../../integrations/EoSim/README.md), [`platforms/virtual/README.md`](../../platforms/virtual/README.md) | EC04 consumer |
| ebuild | Consuming (RTL fixture) | Proposed only: [`integrations/ebuild/README.md`](../../integrations/ebuild/README.md) | Pinned RTL simulation or synthesis fixture for the silicon adapter (EB:B17) |
| eBoot, eAI, eIPC, EoStudio | Consuming | Proposed notes under `integrations/` | No organisation contract names eFPGA with these repositories |
| ePhysicalAI-PCB-Hardware-Designs | Peer (EC04 co-producer) | Not referenced by code | Board facts and HSI for boards stay there (ADR-206 decision 1) |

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
  EPU["epu"] -.->|"copied table today, pin is the target"| ROAD["releases/compatibility/epu-targets.json"]
  ROAD --> TESTS
  SIM -.->|"target: pinned fixture (EB:B17)"| EBUILD["ebuild"]
  HSI["EC04 register description (target)"] -.-> EOS["eos"]
  HSI -.-> EOSIM["EoSim"]
```

## Licence notes

- `rtl/`, `ip/` and `physical-design/` are under CERN-OHL-P-2.0; everything else is Apache-2.0 ([`LICENSE`](../../LICENSE), [`LICENSE-CERN-OHL-P-2.0`](../../LICENSE-CERN-OHL-P-2.0), [`LICENSE-APACHE-2.0`](../../LICENSE-APACHE-2.0)).
- [`docs/licensing/README.md`](../../docs/licensing/README.md) records this as a decision of 2026-12-11 and asks for counsel review of patent grants and commercial integration. [decisions.md](decisions.md) EFPGA-009 still reads "Pending owner review", and the release manifest says `pending-owner-approval`.
- Restricted PDKs and vendor tools are excluded from public releases ([`docs/licensing/README.md`](../../docs/licensing/README.md), [`CONTRIBUTING.md`](../../CONTRIBUTING.md)). EB:B17 adds "License checks for user-installed vendor tooling" as an acceptance criterion.

## Current state

The repository has no build-time or runtime dependency on any organisation repository. Its only external inputs are the Python standard library, two GitHub Actions and, for the optional RTL step, an unpinned Icarus Verilog. The one organisation relationship that exists in files is the copied epu table.

## Target state (v10.2.1)

- epu roadmap consumed by pinned reference, checked in eFPGA `ci.yml` (ADR-206 verification table; EI21).
- RTL simulation with a pinned simulator in CI, plus verilator lint (ADR-206 verification table; EI13); the simulator version is part of the evidence record (ADR-208 decision 2).
- A pinned RTL fixture is consumable by the ebuild silicon adapter, with licence checks for any user-installed vendor tool (EB:B17).
- Dependencies are pinned to exact versions and recorded with licence and provenance ([`third-party/README.md`](../../third-party/README.md); EFPGA-007).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| epu roadmap copied, not pinned | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | EI21 |
| No pinned simulator and no pinned RTL fixture for ebuild | [`Makefile`](../../Makefile) `rtl-test` has no version; CI does not install a simulator | EB:B17 |
| README Python floor (3.9+) not verified; CI runs only 3.11 | [`README.md`](../../README.md) "Quick start"; [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) step "Keep README claims consistent with evidence" |
| Licence status disagrees between files | [`docs/licensing/README.md`](../../docs/licensing/README.md), [decisions.md](decisions.md), [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
