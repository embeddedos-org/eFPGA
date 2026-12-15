# eFPGA: Architecture document set

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Architecture entry point

Read [master design](master-design.md), [decisions](decisions.md) and [diagrams](diagrams/README.md). The portable architecture is separated from technology-dependent physical views, host integration and user bitstreams. The first implementable slice is one LUT4 tile, then routing and a generated static mesh. Keep the compiler routing model synchronized with hardware resource IDs.

The paragraph above is the original entry note for this directory and still applies. The rest of this file adds the sections that the EoS v10.2.1 [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md) requires. The existing design files ([master-design.md](master-design.md), [decisions.md](decisions.md), [diagrams/README.md](diagrams/README.md)) are kept unchanged and are linked from the new files rather than copied into them.

This set uses the **short variant**, scaled to the code that exists: one Python tool of 99 lines ([`tools/cli/efpga.py`](../../tools/cli/efpga.py)), its 13 unit tests ([`tests/test_starter.py`](../../tests/test_starter.py)), two SystemVerilog design files, one testbench, twelve profile files and scope notes for planned work. The adoption map row for eFPGA reads "Has `docs/architecture/`" and names no other variant.

```mermaid
flowchart LR
  R["README.md (this file)"] --> SO["SYSTEM-OVERVIEW.md"]
  R --> CD["COMPONENT-DESIGN.md"]
  R --> DF["DATA-FLOW.md"]
  R --> DG["DEPENDENCY-GRAPH.md"]
  R --> EF["EXECUTION-FLOW.md"]
  R --> EH["ERROR-HANDLING.md"]
  R --> SA["SECURITY-ARCHITECTURE.md"]
  R --> MD["master-design.md (existing v0.1 proposal)"]
  R --> DEC["decisions.md (local records EFPGA-001 to EFPGA-009)"]
  R --> DIA["diagrams/ (Graphviz DOT and SVG)"]
  R -.-> ORG["embeddedos-org/.github docs/ecosystem"]
```

## Role in the ecosystem

| Field | Value | Source |
| --- | --- | --- |
| Role | FPGA fabric research | [Adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) |
| Layer | L1 (silicon and physical), whose scope names "epu and eFPGA research" | [architecture.md §1.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#12-stable-runtime-layers) |
| Ownership | eFPGA owns the configurable fabric; epu owns processor cores; RTL in the hardware repository is validation fixtures only | ADR-206 decision 2 |
| Milestones | X1 to X4 parallel research; no product gate depends on them | [Glossary](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/glossary.md) |
| Version in this repository | `0.1.0-draft` (2026-12-11), recorded in [`CHANGELOG.md`](../../CHANGELOG.md); no git tag exists at 6bcd116 | [`CHANGELOG.md`](../../CHANGELOG.md), `git tag` (empty) |

The repository README states that eFPGA "is a standalone hardware research project and does not depend on EoS or EPU" ([`README.md`](../../README.md), section "Where it fits in EoS").

## Audited maturity

**Experimental** (Phase 1 audit of 2026-12-15, as printed in the adoption map). ADR-208 sets the proposed evidence floor for Experimental as "cataloged or described; architecture set started". This document set does not change the maturity level. The public audit ID for this repository printed in the adoption map is EFPGA-1 (RTL simulation in CI).

## Document index

| File | Content |
| --- | --- |
| [README.md](README.md) | This entry point and link-back |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, build targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | Profile catalog, CLI, RTL, tests and planned blocks |
| [DATA-FLOW.md](DATA-FLOW.md) | Profile JSON, EFPD demo packet, roadmap data, release metadata |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Tooling, CI, licences and organisation neighbours |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | CLI, tests, RTL simulation, CI and end-to-end stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Validator and packet errors, exit codes, pass, fail and not run |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, boundaries, controls present and required |
| [master-design.md](master-design.md) | Existing v0.1 design proposal (layers, fabric, control plane, lifecycle, toolchains) |
| [decisions.md](decisions.md) | Existing local decision records 001 to 009 |
| [diagrams/README.md](diagrams/README.md) | Existing conceptual diagrams (ecosystem, fabric, pipelines, profiles, configuration) |

## Organisation ADRs

| ADR | Relation | Record in this repository | Status |
| --- | --- | --- | --- |
| [ADR-206](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-206-hardware-silicon-and-low-level-homes.md) Hardware, silicon and low-level homes | Ratify (R) | `decisions/RATIFY-ADR-206.md` (not present; no `decisions/` directory exists) | Not ratified |
| [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md), [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md), [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) | Cited by these documents (signing, trust zones, evidence) | None required by the adoption map | Proposed at organisation level |

ADR-206 names three consequences for eFPGA: a pinned epu roadmap reference, the EFPGA- prefix for local records, and RTL simulation in CI. Its verification table adds "eFPGA RTL simulation with iverilog and verilator lint" and "eFPGA roadmap reference resolves to a pinned epu commit", both in eFPGA `ci.yml`.

## Contracts produced and consumed

| Contract | Role of eFPGA | Today |
| --- | --- | --- |
| EC04 Hardware/software interface | Producer (with ePhysicalAI-PCB-Hardware-Designs and epu); consumers are eos (HAL/drivers) and EoSim | No HSI artifact exists. [`specs/registers/README.md`](../../specs/registers/README.md) is a prose register table marked "not implemented" |

eFPGA consumes no organisation contract today. Backlog item EB:B17 also cites EC11 (model bundle and task) for its model-backend criterion, whose producers are eAI and eLLM (contract index); eFPGA's share of EB:B17 is the pinned RTL fixture, which relates to EC04.

## Backlog items owned

| Item | Title | Issue | Share for eFPGA |
| --- | --- | --- | --- |
| EB:B17 | Silicon and model compilation adapters | [embeddedos-org/ebuild#567](https://github.com/embeddedos-org/ebuild/issues/567) | Co-owner: "one pinned RTL simulation/synthesis fixture" |
| EI13 | Silicon and accelerator research interface | [embeddedos-org/epu#3](https://github.com/embeddedos-org/epu/issues/3) | Co-owner: "eFPGA CI runs an RTL simulation step (EFPGA-1)"; eFPGA owns the fabric |
| EI21 | Component boundary migrations | [embeddedos-org/eOffice#140](https://github.com/embeddedos-org/eOffice/issues/140) | Co-owner: "eFPGA consumes the epu roadmap by pinned reference instead of a copied table" |

Related item not owned here: EI02 (contract index and namespaces, [embeddedos-org/embeddedos-stack#67](https://github.com/embeddedos-org/embeddedos-stack/issues/67)) carries the acceptance criterion that eFPGA local ADRs are prefixed EFPGA-001 to EFPGA-009.

## Repository-local ADRs

The local records live in [decisions.md](decisions.md) as rows numbered 001 to 009. Organisation documents cite them as EFPGA-001 to EFPGA-009 (ADR-206 decision 6); this document set uses that form.

| Local record | Decision (from [decisions.md](decisions.md)) | Status in the file |
| --- | --- | --- |
| EFPGA-001 | Separate eFPGA from EPU | Proposed from conversation |
| EFPGA-002 | S/M/L profiles, four generations | Proposed |
| EFPGA-003 | LUT4 baseline | Draft |
| EFPGA-004 | Static configuration first | Draft |
| EFPGA-005 | Stable graph and bit mapping | Draft |
| EFPGA-006 | JSON-compatible YAML profiles | Draft |
| EFPGA-007 | Pin exact integration releases | Draft |
| EFPGA-008 | Separate demo and production packet formats | Draft |
| EFPGA-009 | License approval before public distribution | Pending owner review |

## How to keep the set current

1. When code, CI or a contract changes, update the affected file and the "Last verified against" line with the new commit.
2. Every current-state statement cites a path that exists at that commit; check with `ls` or `rg` before merging.
3. Lint with `npx -y markdownlint-cli2 "docs/architecture/*.md"` using the organisation configuration (`MD013` off).
4. New gaps go into the file's Gaps table with a backlog item or issue, or "untracked" and a new issue.
5. Security findings never go into these files; see [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md).

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [embeddedos-org/eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3)
- Backlog issues: [EB:B17 ebuild#567](https://github.com/embeddedos-org/ebuild/issues/567), [EI13 epu#3](https://github.com/embeddedos-org/epu/issues/3), [EI21 eOffice#140](https://github.com/embeddedos-org/eOffice/issues/140)

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (one checklist; P1 gaps have their own linked issues). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| ADR-206 ratification record absent; no `decisions/` directory | `ls decisions` fails at 6bcd116 | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) |
| Local records numbered 001 to 009 without the EFPGA- prefix | [decisions.md](decisions.md) column "ADR" | EI02 |
| Named owners and CODEOWNERS absent | `.github/` holds only `workflows/` and `ISSUE_TEMPLATE/` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (OD-7) |
| Licence status disagrees between files | [`CHANGELOG.md`](../../CHANGELOG.md) and [`docs/licensing/README.md`](../../docs/licensing/README.md) record a decision on 2026-12-11; [decisions.md](decisions.md) EFPGA-009 says "Pending owner review"; [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) says `pending-owner-approval` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| `FILE_INDEX.md` and `SHA256SUMS` describe the original package only; they do not list this document set, and recorded checksums no longer match edited files | [`FILE_INDEX.md`](../../FILE_INDEX.md), [`SHA256SUMS`](../../SHA256SUMS) (at 6bcd116, `shasum -a 256 -c` reports 4 mismatches: `README.md`, `docs/architecture/master-design.md`, `docs/architecture/diagrams/ecosystem.dot`, `docs/architecture/diagrams/ecosystem.svg`; this document set adds `docs/architecture/README.md` and `docs/architecture/decisions.md`, whose table separator rows were reformatted for the linter) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
