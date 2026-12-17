# eFPGA: Architecture document set

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Architecture entry point

Read [master design](master-design.md), [decisions](decisions.md) and [diagrams](diagrams/README.md). The portable architecture is separated from technology-dependent physical views, host integration and user bitstreams. The first implementable slice is one LUT4 tile, then routing and a generated static mesh. Keep the compiler routing model synchronized with hardware resource IDs.

The paragraph above is the original entry note for this directory and still applies. The rest of this file adds the sections that the EoS v10.2.1 [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md) requires. The existing design files ([master-design.md](master-design.md), [decisions.md](decisions.md), [diagrams/README.md](diagrams/README.md)) are linked and reconciled below rather than copied.

The adoption map row for eFPGA asks for the **short variant** ("Short variant; extends the existing `docs/architecture/`; cite local records as EFPGA-001 to EFPGA-009"). Template rule 7 sets the variant as a minimum and the project as the depth: every one of the 22 subsystems found at 6bcd116 has its own subsection in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#subsystems), and the set is traced to the organisation's design flows in [Design-flow traceability](#design-flow-traceability). The executable code is small: one Python tool of 99 lines ([`tools/cli/efpga.py`](../../tools/cli/efpga.py)), its 13 unit tests ([`tests/test_starter.py`](../../tests/test_starter.py)), two SystemVerilog design files, one testbench, a demo script and a Makefile. Most of the repository is specifications and scope notes for planned work, and the set says so wherever it describes them.

```mermaid
flowchart LR
  R["README.md (this file)"] --> SO["SYSTEM-OVERVIEW.md"]
  R --> CD["COMPONENT-DESIGN.md: 22 subsystems"]
  R --> DF["DATA-FLOW.md: formats, flow-matrix rows"]
  R --> DG["DEPENDENCY-GRAPH.md"]
  R --> EF["EXECUTION-FLOW.md: CI, diagrams 05, 07, 08"]
  R --> EH["ERROR-HANDLING.md"]
  R --> SA["SECURITY-ARCHITECTURE.md: zones, F28 to F34"]
  R --> MD["master-design.md (v0.1 proposal)"]
  R --> DEC["decisions.md (EFPGA-001 to EFPGA-009)"]
  R --> DIA["diagrams/ (Graphviz DOT and SVG)"]
  R -.-> ORG["embeddedos-org/.github docs/ecosystem"]
```

## Role in the ecosystem

| Field | Value | Source |
| --- | --- | --- |
| Role | FPGA fabric research | [Adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) |
| Layer | L1 (silicon and physical), whose scope names "epu and eFPGA research" | [architecture.md §1.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#12-stable-runtime-layers) |
| Ownership | eFPGA owns the configurable fabric; epu owns processor cores; RTL in the hardware repository is validation fixtures only | ADR-206 decision 2 |
| Catalog cluster | Silicon/RTL/IP/analog/PDK, home for "fabric/bitstream" | [Component catalog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md) |
| Milestones | X1 to X4 parallel research; the artifact class "Configurable fabric and bitstreams" is gated at X2; no product gate depends on them | architecture.md §4.3; [glossary](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/glossary.md) |
| Zone | Z5 engineering and CI for everything in the repository today | ADR-207; [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#trust-boundaries-and-zones-adr-207) |
| Version in this repository | `0.1.0-draft` (2026-12-11), recorded in [`CHANGELOG.md`](../../CHANGELOG.md); no git tag exists at 6bcd116 | [`CHANGELOG.md`](../../CHANGELOG.md), `git tag` (empty) |

The repository README states that eFPGA "is a standalone hardware research project and does not depend on EoS or EPU" ([`README.md`](../../README.md), section "Where it fits in EoS").

## Audited maturity

**Experimental** (Phase 1 audit of 2026-12-15, as printed in the adoption map). ADR-208 decision 4 sets the proposed evidence floor for Experimental as "cataloged or described; architecture set started". The next level, Alpha, needs "build and host tests in required CI jobs; complete architecture set; a working release path"; the repository has host tests in CI but no allowlisted required job and no release path. This document set does not change the maturity level. The public audit ID printed in the adoption map for this repository is EFPGA-1 (RTL simulation in CI).

## Document index

| File | Content |
| --- | --- |
| [README.md](README.md) | This entry point, traceability, reconciliation and coverage |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, position in the organisation design, build targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | One subsection per subsystem with path, interface, structure, dependencies and tests |
| [DATA-FLOW.md](DATA-FLOW.md) | Profile fields, EFPD layout, draft register map, flow-matrix rows, evidence records |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Pinned versions and where, candidate tools, organisation neighbours, licences |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Entry points, CI job, place in diagrams 05, 07 and 08, ROADMAP to X-gate reading, stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Exact error messages and exit codes, testbench failures, pass, fail and not run |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, zones, controls present and required, forbidden flows F28 to F34 |
| [master-design.md](master-design.md) | Existing v0.1 design proposal (layers, fabric, control plane, lifecycle, toolchains) |
| [decisions.md](decisions.md) | Existing local decision records EFPGA-001 to EFPGA-009 |
| [diagrams/README.md](diagrams/README.md) | Existing conceptual diagrams (ecosystem, fabric, pipelines, profiles, configuration) |

### Reconciliation of in-repository design documents

Every design document and local decision record found at 6bcd116 is listed here. "Agrees" means it is consistent with this set and the organisation design; "superseded" means the organisation design replaces it; "conflict" means it disagrees with this set or an organisation ADR, which is a gap.

| Document | Verdict | Note |
| --- | --- | --- |
| [master-design.md](master-design.md) | Agrees | §7 ownership matches ADR-206 and ADR-205 (eBoot selects authorized boot configuration; EoS uses host driver interfaces). §2 assigns configuration software to `software/`; see the `software/` row |
| [decisions.md](decisions.md) | Agrees in substance; numbering superseded | Rows 001 to 009 are cited as EFPGA-001 to EFPGA-009 (ADR-206 decision 6; EI02). EFPGA-009 status conflicts with the licence files (EI35) |
| [diagrams/README.md](diagrams/README.md) and the five `.dot` sources | Agrees | Target-state conceptual drawings. `ecosystem.dot` draws "epu -> efpga" as "pinned IP" (EFPGA-007) and the contract node between eos and the fabric; EC04 lists eFPGA as producer and eos as consumer, which the drawing does not contradict |
| [`docs/README.md`](../../docs/README.md) | Agrees | Index; "specs/ defines contracts" |
| [`docs/configuration/README.md`](../../docs/configuration/README.md) | Agrees | Separate artifact types for profile, bitstream, firmware and weights, consistent with EC09, EC11 and EC16 separation |
| [`docs/developer-guide/README.md`](../../docs/developer-guide/README.md) | Agrees | Profile changes need schema and validation changes |
| [`docs/fabric/README.md`](../../docs/fabric/README.md), [`docs/fabric/product-families.md`](../../docs/fabric/product-families.md) | Agrees | Profiles are targets, not capacities (ADR-208 decision 8) |
| [`docs/integration/README.md`](../../docs/integration/README.md) | Agrees | Host-independent core, host-specific adapters |
| [`docs/integration/epu-compatibility.md`](../../docs/integration/epu-compatibility.md) | Superseded | The copied epu table is replaced by a pinned epu reference (ADR-206 decision 2; EI21) |
| [`docs/licensing/README.md`](../../docs/licensing/README.md) | Conflict (internal) | Records a licence decision that EFPGA-009 and the release manifest still call pending (EI35); no organisation ADR conflict |
| [`docs/roadmap/README.md`](../../docs/roadmap/README.md), [`ROADMAP.md`](../../ROADMAP.md) | Agrees | No X-gate mapping; [EXECUTION-FLOW.md](EXECUTION-FLOW.md#qualification-lanes-diagram-08-and-baseline-diagrams-07-and-08) offers one for review (gap) |
| [`docs/specifications/README.md`](../../docs/specifications/README.md) | Agrees | Register map and bitstream formats are proposals |
| [`docs/vendor-support/README.md`](../../docs/vendor-support/README.md) | Agrees | Distinguishes outer vendor bitstreams from the inner fabric; the organisation's L07 and HW26 do not (gap) |
| [`specs/README.md`](../../specs/README.md) and the eight `specs/*/README.md`, [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) | Agrees | Drafts. `specs/registers/` is a partial, prose EC04 producer share; `specs/ip-contracts/` matches EC07 fields except SBOM and provenance; `specs/bitstream/` matches EFPGA-008 and ADR-205 |
| [`software/README.md`](../../software/README.md), [`software/hal/README.md`](../../software/hal/README.md), [`software/drivers/README.md`](../../software/drivers/README.md) | Conflict (org ADR) | A fabric HAL and drivers planned here; ADR-206 decision 3 keeps HAL and drivers in eos and register entry L07 names an eos FPGA adapter |
| `integrations/*/README.md` (11 hosts) | Agrees | Ownership statements match ADR-205, ADR-206 and ADR-207; the eBoot, eAI and epu relationships have no organisation contract (gap) |
| [`verification/README.md`](../../verification/README.md), [`verification/validation-report.md`](../../verification/validation-report.md) | Agrees | Records "RTL simulation was not run" (ADR-208 decision 3) |
| [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) | Agrees | Issue-to-ADR intake for stage 12 |
| [`FILE_INDEX.md`](../../FILE_INDEX.md), [`SHA256SUMS`](../../SHA256SUMS) | Superseded by the Git history | Describe the original package; stale (eFPGA#4) |

No `decisions/`, `adr/`, `design*.md` or `ARCHITECTURE*.md` exists elsewhere in the repository.

### Subsystem coverage

| Subsystem | Path | Where described | Status at 6bcd116 |
| --- | --- | --- | --- |
| Profile catalog and profiles | `configs/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#profile-catalog-and-profiles-configs), [DATA-FLOW](DATA-FLOW.md#profile-fields-and-the-rules-that-check-them) | Described; data implemented |
| Host tool | `tools/cli/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#host-tool-toolscli), [ERROR-HANDLING](ERROR-HANDLING.md#python-tool), [EXECUTION-FLOW](EXECUTION-FLOW.md#entry-points) | Described; implemented |
| Planned fabric and user toolchain | `tools/` (10 folders) | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#planned-fabric-and-user-toolchain-tools) | Described; planned |
| Fabric RTL | `rtl/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#fabric-rtl-rtl), [ERROR-HANDLING](ERROR-HANDLING.md#rtl-design) | Described; two modules implemented, rest planned |
| Python tests | `tests/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#python-tests-tests) | Described; implemented |
| Verification | `verification/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#verification-verification), [ERROR-HANDLING](ERROR-HANDLING.md#rtl-testbench) | Described; testbench present, not in CI |
| Simulation plan | `sim/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#simulation-plan-sim) | Described; planned |
| Specifications | `specs/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#specifications-specs), [DATA-FLOW](DATA-FLOW.md#draft-host-register-map) | Described; drafts |
| Host software | `software/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#host-software-software) | Described; planned; conflict recorded |
| Host integrations | `integrations/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#host-integrations-integrations), [DEPENDENCY-GRAPH](DEPENDENCY-GRAPH.md#organisation-repositories-consumed-and-consuming) | Described; none executed |
| Platforms | `platforms/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#platforms-platforms) | Described; templates |
| Physical design | `physical-design/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#physical-design-physical-design) | Described; planned |
| User IP library | `ip/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#user-ip-library-ip) | Described; planned; no design placement (gap) |
| Examples | `examples/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#examples-examples), [EXECUTION-FLOW](EXECUTION-FLOW.md#entry-points) | Described; one script implemented |
| Benchmarks | `benchmarks/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#benchmarks-benchmarks), [DATA-FLOW](DATA-FLOW.md#data-objects-and-formats) | Described; template |
| Releases | `releases/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#releases-releases), [DATA-FLOW](DATA-FLOW.md#data-objects-and-formats) | Described; draft data |
| Delivery | `delivery/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#delivery-delivery) | Described; planned |
| Research | `research/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#research-research) | Described; notes |
| Documentation | `docs/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#documentation-docs), [reconciliation](#reconciliation-of-in-repository-design-documents) | Described; reconciled |
| Third-party policy | `third-party/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#third-party-policy-third-party), [DEPENDENCY-GRAPH](DEPENDENCY-GRAPH.md#vendored-and-candidate-third-party-components) | Described; nothing vendored |
| Build and CI | `Makefile`, `.github/` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#build-and-ci-makefile-github), [EXECUTION-FLOW](EXECUTION-FLOW.md#build-test-and-release-flow-through-the-allowlisted-workflows) | Described; implemented |
| Root metadata | `README.md`, `ROADMAP.md`, `CHANGELOG.md`, `LICENSE*`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `FILE_INDEX.md`, `SHA256SUMS` | [COMPONENT-DESIGN](COMPONENT-DESIGN.md#root-metadata), [DEPENDENCY-GRAPH](DEPENDENCY-GRAPH.md#licence-notes) | Described |

## Design-flow traceability

This table traces the repository to the organisation's design flows (template rule 8). Status values: implemented, partial, not implemented, not applicable. "Not placed" marks a place where the design is silent about this repository; each such row has a gap below. Register IDs are capability register entries; flows are written "flow Fnn" (baseline flow matrix).

| Kind | Item | Role or node for eFPGA | Status | Evidence or reason |
| --- | --- | --- | --- | --- |
| Catalog cluster | Silicon/RTL/IP/analog/PDK | Home for "fabric/bitstream"; output "qualified RTL/netlist/bitstream" | Partial | Demo RTL in [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv), [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv); no fabric, netlist or production bitstream; no X gate reached |
| Catalog cluster | Build/SDK/CI (ebuild, .github, EoStudio) | Supplies one pinned RTL fixture (EB:B17) | Not implemented | No fixture; [`integrations/ebuild/README.md`](../../integrations/ebuild/README.md) is a note |
| Catalog cluster | Simulation/HIL (EoSim) | Supplies a behavioural model | Not implemented | [`platforms/virtual/README.md`](../../platforms/virtual/README.md), [`integrations/EoSim/README.md`](../../integrations/EoSim/README.md) are notes |
| Catalog cluster | Accelerator worker (eAI delegates) | Fabric-hosted accelerator IP | Not placed | [`ip/accelerators/README.md`](../../ip/accelerators/README.md); hardware reference §11 "AI accelerator" names epu RTL only |
| Catalog cluster | BSP/HAL, Drivers (eos) | Consumer of the fabric HSI; not an owner here | Not applicable (conflict) | ADR-206 decision 3; [`software/hal/README.md`](../../software/hal/README.md) plans a HAL here |
| Catalog cluster | Interconnect/clock/reset/DMA (hardware + eos) | Fabric-internal adapter, clock and reset only | Not applicable | Owner is elsewhere; fabric scope notes in `rtl/interconnect/`, `rtl/clock/`, `rtl/reset/` |
| Service family | L hardware | One of five homes | Partial | Component catalog "Mapping the 12 service families" |
| Register | L07 FPGA runtime: configuration and management | Owner "eFPGA research + eos FPGA adapter", X2 | Not implemented | No signed bitstream or loader; [`specs/configuration/README.md`](../../specs/configuration/README.md) and [`software/runtime/README.md`](../../software/runtime/README.md) are drafts; no backlog item references L07 |
| Register | HW26 FPGA constraints and bitstream | Owner "eFPGA research", X2 | Not implemented | `platforms/*/port.template.json` have null board and constraints; no backlog item references HW26 |
| Register | HW23 RTL style, lint and simulation | Owner "hardware research" (no repository named) | Partial for eFPGA RTL | `` `default_nettype none ``, self-checking testbench, `make rtl-test`; no lint; not in CI |
| Register | HW24 Assertions, formal, CDC and RDC | Owner "hardware verification" (no repository named) | Not implemented | [`verification/formal/README.md`](../../verification/formal/README.md), [`verification/cdc/README.md`](../../verification/cdc/README.md) are notes |
| Register | HW25 Functional and code coverage, V&V | Owner "hardware verification" (no repository named) | Partial | [`verification/requirements.csv`](../../verification/requirements.csv) traces ten requirements; no coverage measured |
| Register | HW03 HSI and register map versioning | EC04 co-producer for the fabric block | Not implemented | [`specs/registers/README.md`](../../specs/registers/README.md) defines `ABI_REV` in prose only |
| Register | HW05 Interconnect access control (X2) | Fabric DMA must be host-authorized | Not applicable as owner | Owner ePhysicalAI-PCB-Hardware-Designs + eos; fabric rule in [`specs/interfaces/README.md`](../../specs/interfaces/README.md) |
| Register | HW28 ASIC synthesis, DFT, physical signoff | Register owner "conditional epu"; architecture.md §4.3 says "epu / eFPGA with partners" | Not implemented | `physical-design/*/README.md` notes; owner mismatch is a gap |
| Register | HW29 Fab, package, silicon characterization | Register owner "conditional epu/partner"; architecture.md §4.3 says "epu / eFPGA with partners" | Not applicable before X3 | No silicon; [`physical-design/tapeout/README.md`](../../physical-design/tapeout/README.md) |
| Register | HW32 Separation of dev and production authority | Must not self-sign (flow F31) | Partial | No signing in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml); owner .github, ebuild, eSec |
| Register | V1026 EPU hypothesis and measured comparison | Supplies FPGA measurements distinct from silicon | Not applicable as owner | Owner epu and eAI; [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv) has `measured_or_estimated` |
| Register | V1033 Standards, licensing and data rights | PDK and licence rights for the fabric | Partial | [`LICENSE`](../../LICENSE), [`docs/licensing/README.md`](../../docs/licensing/README.md); status disagreement (EI35) |
| Register | V1035 Heterogeneous research capability taxonomy | FPGA is one listed class | Not applicable as owner | Owner eAI and ePhysicalAI-PCB-Hardware-Designs |
| Flow | flow F24 Z5 CI to Z5 independent signer | Produce candidate and evidence | Not implemented | No release lane; CI keeps no artifact |
| Flow | flow F25 Z5 signer to Z6 artifact service | Release subject | Not implemented | No tag; `source_commit: null` in [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) |
| Flow | flow F31 Z5 CI identity to production signing key | Deny | Partial | No signing step or key in CI; required control in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-to-deny) |
| Flow | flow F19, flow F20, flow F21 artifact, install and result | Carry a fabric configuration (target) | Not implemented; not placed | Draft lifecycle in [`specs/configuration/README.md`](../../specs/configuration/README.md); the design names no updater for fabric configuration |
| Flow | flow F02 Z0 control to Z0 output driver | Fabric outputs under one owner (target) | Not implemented; not placed | [master-design.md](master-design.md) §4 |
| Flow | flow F28, flow F29, flow F30, flow F32, flow F33, flow F34 (forbidden) | Deny (target) | Not applicable today | No runtime component; required controls in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-to-deny) |
| Diagram | `diagrams/00-end-to-end-flow.mmd` node `S3` "Hardware design and validation"; `S12` | Owning repository; local record series | Partial | Stage 3 lane not implemented; stage 12 template exists |
| Diagram | `diagrams/01-ecosystem.mmd` node `SW` "Build: native SDKs, eos, firmware, AI, RTL" | RTL build (not named) | Not implemented | No RTL build in CI |
| Diagram | `diagrams/02-ownership-and-dependencies.mmd` node `HW` "ePhysicalAI-PCB-Hardware-Designs + epu + eFPGA" | Named; edges `SPEC --> HW`, `HW --> BUILD` | Partial | Contracts not consumed; no fixture for ebuild |
| Diagram | `diagrams/04-hardware-authorization.mmd` | V0 to V4 is board-owned | Not applicable | Pattern only (signed manifest, separate flash approval) |
| Diagram | `diagrams/05-build-dag.mmd` | No node | Not placed | No RTL or fabric lane; see [EXECUTION-FLOW.md](EXECUTION-FLOW.md#build-dag-diagram-05) |
| Diagram | `diagrams/06-runtime.mmd` | No node | Not placed | Configured fabric has no zone; see [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#trust-boundaries-and-zones-adr-207) |
| Diagram | `diagrams/07-update-feedback.mmd` nodes `ISSUE` to `APPROVE` | Change control | Partial | Design issue template; CI not allowlisted; no release |
| Diagram | `diagrams/08-qualification-lanes.mmd` node `X` "X1-X4: native, epu, eFPGA research" | Named | Partial | Research only; no X2 evidence |
| Diagram | `diagrams/09-storage-and-silicon.mmd` nodes `IP` "... eFPGA fabric", `HSI`, `FPGA` | Named in `IP` | Partial | Demo RTL only; no EC04; no V and V |
| Diagram | `baseline/diagrams/07-engineering.mmd` nodes `S` and `F` "FPGA verification and benchmark" | Source RTL; FPGA verification | Partial | Demo RTL; no FPGA verification |
| Diagram | `baseline/diagrams/08-gates.mmd` node `X2` "FPGA X2" | Gate | Not implemented | No X2 evidence |
| Diagram | `baseline/diagrams/05-update.mmd`, `06-control-authority.mmd` | Pattern for a future configuration lifecycle | Not applicable today | [`specs/configuration/README.md`](../../specs/configuration/README.md) has the same shape |
| Diagram | `diagrams/03`, `baseline/diagrams/01` to `04` | No eFPGA role | Not applicable | Adoption journeys, system, board hardware, storage, daemons |
| Stage | Stage 3 Hardware design and validation | Owning repository; RTL simulation lane | Not implemented | No `ci.yml` |
| Stage | Stage 4 Native build | EB:B17 fixture | Not implemented | No fixture |
| Stage | Stage 5 Verification | Typed receipts | Not implemented | CI log only (EI28) |
| Stage | Stage 7 Release | Component release | Not implemented | No `release.yml` (EI27) |
| Stage | Stages 8 to 11 | None stated | Not placed | No runtime role for a configured fabric |
| Stage | Stage 12 Feedback and change | Prefixed local series | Partial | [decisions.md](decisions.md) unprefixed; [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) |
| Contract | EC04 Hardware/software interface | Producer | Not implemented | [`specs/registers/README.md`](../../specs/registers/README.md) is prose |
| Contract | EC06 Test receipt | Producer as domain owner of RTL simulation | Not implemented | No receipts (EI28) |
| Contract | EC07 Component release | Producer ("each producer repository") | Not implemented | [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md) proposes the fields (EI27) |
| Contract | EC17 Status/error | Future producer of fabric status codes | Not implemented | Draft `STATUS` and `ERROR` registers |
| Contract | EC11 Model bundle and task | Cited by EB:B17 for the model half | Not applicable | Producers are eAI and eLLM |
| Contract | EC09 Programming and installation | Would carry fabric configuration loads | Not applicable as producer; not placed | Producers eFirmware and eBoot; fabric configuration not named |
| Contract | Fabric configuration bitstream and release identity | Producer | Not placed | No contract-index row; [`specs/bitstream/README.md`](../../specs/bitstream/README.md) |

Heuristic seeds checked: L07, HW26, Silicon/RTL/IP/analog/PDK, EC04 and diagrams 02, 08 and 09 are all real matches. Added after reading the design: HW03, HW05, HW23 to HW25, HW28, HW29, HW32, V1026, V1033, V1035, flows F02, F19 to F21, F24, F25, F28 to F34, diagrams 00, 01, 04 to 07 and baseline 05 to 08, contracts EC06, EC07, EC09, EC11, EC17.

```mermaid
flowchart LR
  CAT["Catalog: Silicon/RTL/IP/analog/PDK"] --> REG["Register: L07, HW26 (eFPGA); HW23 to HW25 (unmapped)"]
  REG --> X2["Gate X2: RTL sim in CI, timing, board test"]
  X2 --> EC04["EC04 HSI (producer)"]
  X2 --> EC07["EC07 release via flow F24, F25"]
  EC04 --> EOS["eos FPGA adapter (L07)"]
  EC07 --> EPU["epu pins eFPGA (EFPGA-007)"]
  X2 -.->|"only qualified outputs"| G9["G9 (diagram 08)"]
  CFG["Fabric configuration bitstream"] -.->|"no contract, no zone (gaps)"| EOS
```

## Organisation ADRs

| ADR | Relation | Record in this repository | Status |
| --- | --- | --- | --- |
| [ADR-206](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-206-hardware-silicon-and-low-level-homes.md) Hardware, silicon and low-level homes | Ratify (R) | `decisions/RATIFY-ADR-206.md` (not present; no `decisions/` directory exists) | Not ratified |
| [ADR-203](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-203-one-composer-one-contract-index-domain-owned-schemas.md), [ADR-205](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-205-separate-draft-evidence-generation-signing-and-field-authority.md), [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md), [ADR-208](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-208-typed-evidence-per-target-operation-and-artifact.md) | Cited by these documents (schemas, signing, trust zones, evidence) | None required by the adoption map | Proposed at organisation level |

ADR-206 names three consequences for eFPGA: a pinned epu roadmap reference, the EFPGA- prefix for local records, and RTL simulation in CI. Its verification table adds "eFPGA RTL simulation with iverilog and verilator lint" and "eFPGA roadmap reference resolves to a pinned epu commit", both in eFPGA `ci.yml`.

## Contracts produced and consumed

| Contract | Role of eFPGA | Today |
| --- | --- | --- |
| EC04 Hardware/software interface | Producer (with ePhysicalAI-PCB-Hardware-Designs and epu); consumers are eos (HAL/drivers) and EoSim | No HSI artifact. [`specs/registers/README.md`](../../specs/registers/README.md) is a prose register table marked "not implemented" |
| EC06 Test receipt | Producer as a domain owner | None; CI log only |
| EC07 Component release | Producer | None; no release |

eFPGA consumes no organisation contract today. Backlog item EB:B17 also cites EC11 (model bundle and task) for its model-backend criterion, whose producers are eAI and eLLM; eFPGA's share of EB:B17 is the pinned RTL fixture, which relates to EC04. The fabric configuration bitstream has no contract-index row (gap).

## Backlog items owned

| Item | Title | Issue | Share for eFPGA |
| --- | --- | --- | --- |
| EB:B17 | Silicon and model compilation adapters | [embeddedos-org/ebuild#567](https://github.com/embeddedos-org/ebuild/issues/567) | Co-owner: "One pinned RTL simulation/synthesis fixture" |
| EI13 | Silicon and accelerator research interface | [embeddedos-org/epu#3](https://github.com/embeddedos-org/epu/issues/3) | Co-owner: "eFPGA CI runs an RTL simulation step (EFPGA-1)"; eFPGA owns the fabric |
| EI21 | Component boundary migrations | [embeddedos-org/eOffice#140](https://github.com/embeddedos-org/eOffice/issues/140) | Co-owner: "eFPGA consumes the epu roadmap by pinned reference instead of a copied table" |
| EI27 | Component release-lane conformance | [embeddedos-org/.github#60](https://github.com/embeddedos-org/.github/issues/60) | Co-owner: one tag-triggered path in `release.yml` with checksums, SBOM, provenance and EC07 manifest |
| EI28 | Typed results and not-run reporting in component repositories | [embeddedos-org/.github#61](https://github.com/embeddedos-org/.github/issues/61) | Co-owner: typed results for CI jobs; skipped or missing tools reported as not run |
| EI35 | Licence and version metadata consistency | [embeddedos-org/eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142) | Co-owner: one licence statement and one version source |

Related item not owned here: EI02 (contract index and namespaces, [embeddedos-org/embeddedos-stack#67](https://github.com/embeddedos-org/embeddedos-stack/issues/67)) carries the acceptance criterion that eFPGA local ADRs are prefixed EFPGA-001 to EFPGA-009.

## Repository-local ADRs

The local records live in [decisions.md](decisions.md) as rows numbered 001 to 009. Organisation documents cite them as EFPGA-001 to EFPGA-009 (ADR-206 decision 6); this document set uses that form.

| Local record | Decision (from [decisions.md](decisions.md)) | Status in the file | Reconciliation with organisation ADRs |
| --- | --- | --- | --- |
| EFPGA-001 | Separate eFPGA from EPU | Proposed from conversation | Agrees with ADR-206 decision 2 |
| EFPGA-002 | S/M/L profiles, four generations | Proposed | Agrees; profiles are targets (ADR-208 decision 8) |
| EFPGA-003 | LUT4 baseline | Draft | No organisation position |
| EFPGA-004 | Static configuration first | Draft | Agrees with ADR-205 decision 1 (field installation authority) |
| EFPGA-005 | Stable graph and bit mapping | Draft | No organisation contract carries the graph identity (gap) |
| EFPGA-006 | JSON-compatible YAML profiles | Draft | Agrees with ADR-203 (domain-owned schemas); schema not yet the validation source |
| EFPGA-007 | Pin exact integration releases | Draft | Agrees with ADR-206 and EC07 |
| EFPGA-008 | Separate demo and production packet formats | Draft | Agrees with ADR-205 and register entry L07 |
| EFPGA-009 | License approval before public distribution | Pending owner review | Conflicts with [`docs/licensing/README.md`](../../docs/licensing/README.md) (EI35) |

## How to keep the set current

1. When code, CI or a contract changes, update the affected file and the "Last verified against" line with the new commit.
2. Every current-state statement cites a path that exists at that commit; check with `ls` or `rg` before merging.
3. When a subsystem is added or removed, update the coverage table above and its subsection in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md).
4. When the organisation design changes (register, flow matrix, diagrams, contract index), re-check the traceability table.
5. Lint with `npx -y markdownlint-cli2 "docs/architecture/*.md"` using the organisation configuration (`MD013` off), and parse the Mermaid blocks.
6. New gaps go into the file's Gaps table with a backlog item or issue, or "untracked" and a new issue.
7. Security findings never go into these files; see [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md).

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [embeddedos-org/eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3)
- Architecture documents issue: [embeddedos-org/eFPGA#6](https://github.com/embeddedos-org/eFPGA/issues/6)
- Backlog issues: [EB:B17 ebuild#567](https://github.com/embeddedos-org/ebuild/issues/567), [EI13 epu#3](https://github.com/embeddedos-org/epu/issues/3), [EI21 eOffice#140](https://github.com/embeddedos-org/eOffice/issues/140), [EI27 .github#60](https://github.com/embeddedos-org/.github/issues/60), [EI28 .github#61](https://github.com/embeddedos-org/.github/issues/61), [EI35 eOffice#142](https://github.com/embeddedos-org/eOffice/issues/142)

## Gap tracking

The first-pass gaps that no backlog item fully covered are tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4), one checklist whose items are related to EI28 (typed evidence), EI27 (release identity), EI35 (licence status), EI33 (owners) and EI17 (stale `FILE_INDEX.md` and `SHA256SUMS`). Gaps marked "design package" below need a change in the organisation design rather than in this repository. Gaps found in the second pass (2026-12-16, design-flow traceability) are in the "Second pass" section of [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4); those whose fix belongs in the organisation design are tracked there by EI36 to EI40 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml) or by open decisions OD-13 to OD-16 ([open decisions](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/open-decisions.md)).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| ADR-206 ratification record absent; no `decisions/` directory | `ls decisions` fails at 6bcd116 | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) |
| Local records numbered 001 to 009 without the EFPGA- prefix | [decisions.md](decisions.md) column "ADR" | EI02 |
| Named owners and CODEOWNERS absent | `.github/` holds only `workflows/` and `ISSUE_TEMPLATE/` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI33; OD-7) |
| Licence status disagrees between files | [`CHANGELOG.md`](../../CHANGELOG.md) and [`docs/licensing/README.md`](../../docs/licensing/README.md) record a decision on 2026-12-11; [decisions.md](decisions.md) EFPGA-009 says "Pending owner review"; [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) says `pending-owner-approval` | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI35) |
| `FILE_INDEX.md` and `SHA256SUMS` describe the original package only; recorded checksums no longer match edited files | [`FILE_INDEX.md`](../../FILE_INDEX.md), [`SHA256SUMS`](../../SHA256SUMS) (at 6bcd116, `shasum -a 256 -c` reports 4 mismatches: `README.md`, `docs/architecture/master-design.md`, `docs/architecture/diagrams/ecosystem.dot`, `docs/architecture/diagrams/ecosystem.svg`; this set adds mismatches for `docs/architecture/README.md` and `docs/architecture/decisions.md`, whose table separator rows were reformatted for the linter) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI17) |
| Register entries L07 and HW26 name eFPGA but no backlog item allocates them, and they do not say whether "bitstream" is the outer vendor bitstream or the inner fabric configuration | Capability register L07, HW26; backlog has no reference; [`platforms/README.md`](../../platforms/README.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| The contract index has no row for the fabric configuration bitstream and its release identity (fabric ID, graph digest, bit mapping) | [`specs/bitstream/README.md`](../../specs/bitstream/README.md), [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md); contract index EC04, EC09, EC16 | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| Register owners HW23 to HW25 are logical names that map to no repository, and HW28 and HW29 disagree with architecture.md §4.3 ("epu / eFPGA with partners") | Capability register; architecture.md §4.3 artifact table; `verification/` and `physical-design/` notes | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| A configured fabric and its configuration path have no zone, runtime node or updater in the design (ADR-207, diagram 06, diagram 07, stages 8 to 11) | [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#trust-boundaries-and-zones-adr-207); EI30 owner list | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| Diagram 05 build DAG has no RTL, fabric-generation or bitstream lane | Organisation `diagrams/05-build-dag.mmd`; EB:B17 | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| Fabric-hosted accelerator IP has no place in the accelerator path, and flow F33 refers to an accelerator contract that does not exist | [`ip/accelerators/README.md`](../../ip/accelerators/README.md); hardware reference §11; flow matrix F33 | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| `software/hal/` and `software/drivers/` conflict with ADR-206 decision 3 | [`software/README.md`](../../software/README.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| Profile schema is not the validation source and disagrees with the validator | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json), `validate_profile` | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| ROADMAP milestones carry no X-gate or register mapping | [`ROADMAP.md`](../../ROADMAP.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
