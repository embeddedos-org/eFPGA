# eFPGA: Data flow

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Data objects and formats

| Object | Format | Defined in | Cross-repository contract |
| --- | --- | --- | --- |
| Profile catalog | JSON, `schema_version: "0.1"`, `profiles[]` of `{id, path, status}` | [`configs/catalog.json`](../../configs/catalog.json); rules in `validate_catalog` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | None |
| Profile | JSON-compatible YAML (EFPGA-006), eleven fields (table below) | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json); rules in `validate_profile` | None |
| EFPD v1 demo packet | 12 bytes, little-endian (table below) | [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md); `pack_demo`, `unpack_demo` | None; educational format only |
| Decoded packet report | JSON object `{format: "EFPD-demo-v1", lut: "0x....", registered: bool, crc32: "........", authenticity: "not authenticated"}` | `unpack_demo` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | None |
| RTL tile configuration | Parallel signals `cfg_load`, `cfg_truth_table[15:0]`, `cfg_registered` sampled on `posedge clk` | [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) | None |
| Host register map (draft) | 32-bit little-endian words at offsets 0x00 to 0x2C (table below) | [`specs/registers/README.md`](../../specs/registers/README.md) | EC04 (eFPGA is a producer); not machine-readable |
| epu generation table | JSON, `status: proposed-not-tested`, `generations[]` of `{generation, core, pro, max, priority_families, multi_fabric_target}` | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) | Target: pinned epu reference (EI21), not a copy |
| Release manifest | JSON: `release`, `status`, `source_commit`, `architecture_revision`, `interface_revision`, `graph_sha256`, `license_status`, `artifact_status`, `validated_scope[]`, `unvalidated_scope[]` | [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | Target: EC07 component manifest (EI27) |
| Host dependency pin (example) | YAML: `dependencies.efpga.{repository, version, commit, artifact_sha256, graph_sha256, interface_revision, fabric_profile, integration}`, `interfaces`, `configuration` | [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) | Proposed shape for consumers; no EC row |
| Vendor port record | JSON: `status`, `vendor`, `board`, `part`, `toolchain`, `tool_version`, `constraints`, `source_commit`, `test_report` | `platforms/{amd,intel,lattice,microchip,gowin}/port.template.json` | None; evidence for register entry HW26 when filled |
| Requirements trace | CSV: `requirement_id, scope, requirement, evidence, status` | [`verification/requirements.csv`](../../verification/requirements.csv) | None |
| Benchmark result | CSV: `profile_id, source_commit, graph_sha256, workload, metric, value, unit, measured_or_estimated, tool_version, platform, conditions, notes` | [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv) | None |
| Fabric configuration bitstream (production) | Not present; required fields listed in [`specs/bitstream/README.md`](../../specs/bitstream/README.md) | Draft prose | None exists in the contract index (see gaps) |

### Profile fields and the rules that check them

| Field | Validator rule (`validate_profile`) | Schema rule ([`profile.schema.json`](../../configs/schema/profile.schema.json)) |
| --- | --- | --- |
| Top-level key set | Exactly the eleven fields, no others | `required` plus `additionalProperties: false` |
| `schema_version`, `status` | `"0.1"` and `"proposed"` | `const` |
| `generation` | Integer (not boolean), 1 to 4 | Integer, 1 to 4 |
| `family` | `S`, `M` or `L` | Enum |
| `product_id` | Equals `eFPGA-G<generation>-<family>` | Pattern `^eFPGA-G[1-4]-[SML]$` (no cross-field check) |
| `fabric.{rows, columns, luts_per_tile, lut_inputs, reference_lut_count}` | Integers at least 1; `lut_inputs` equals 4; `reference_lut_count` equals `rows * columns * luts_per_tile` | Integers at least 1; no equality checks |
| `routing.topology` | `directional-mesh` | `const` |
| `routing.tracks_per_channel_target`, `segment_lengths_target[]` | Integer at least 1; non-empty list of integers at least 1 | Same |
| `resources.{bram_blocks_target, dsp_blocks_target}` | Integers at least 0 | Same |
| `research_targets[]` | Non-empty strings, no duplicates | Strings, `uniqueItems` |
| `host_interfaces_target[]` | Non-empty strings, no duplicates, subset of `local`, `AXI4-Lite`, `APB`, `Wishbone`, `stream`, `DMA` | Enum items, `uniqueItems` |
| `note` | String | String |

The catalog rule adds: the catalog has exactly `schema_version` and `profiles`; each entry has exactly `id`, `path`, `status`; `path` equals `configs/<small|medium|large>/gen<N>.yaml`; `status` equals `proposed`; IDs are unique; all twelve are present.

### EFPD v1 packet layout

| Bytes | Field | Encoding |
| --- | --- | --- |
| 0 to 3 | Magic | ASCII `EFPD` |
| 4 | Version | `1` |
| 5 | Flags | Bit 0 = registered output; other bits must be zero |
| 6 to 7 | LUT4 truth table | Unsigned 16-bit, little-endian; bit index = 4-bit LUT input |
| 8 to 11 | CRC32 of bytes 0 to 7 | `zlib.crc32`, unsigned 32-bit, little-endian |

The CRC detects accidental corruption only; it is not a signature ([`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md)). The parity example `0x6996` produces CRC `29b036d8` (re-run at 6bcd116).

### Draft host register map

| Offset | Register | Access | Intended meaning |
| --- | --- | --- | --- |
| 0x00 | `ID` | RO | Project-defined IP identity |
| 0x04 | `ABI_REV` | RO | Interface revision |
| 0x08 | `CAPS` | RO | Implemented capabilities |
| 0x0C | `STATUS` | RO | Busy, ready, isolated, error |
| 0x10 | `CONTROL` | WO | Start, commit, abort, isolate |
| 0x14 | `ERROR` | RO | Sticky failure reason |
| 0x18 | `CFG_LENGTH` | RW | Bounded staged byte count |
| 0x1C | `CFG_DATA` | WO | Staging FIFO or window |
| 0x20 | `IRQ_STATUS` | W1C | Pending interrupt causes |
| 0x24 | `IRQ_MASK` | RW | Enabled causes |
| 0x28, 0x2C | `FABRIC_ID_LO`, `FABRIC_ID_HI` | RO | Identity words or discovery handle |

Source: [`specs/registers/README.md`](../../specs/registers/README.md), which leaves bit encodings, reset values and the error enumeration to implementation review. EC04's minimum semantics also ask for side effects, privilege, IRQ and DMA, timing, units and errata; the draft covers part of this.

## Flow diagram

```mermaid
flowchart LR
  CAT["configs/catalog.json"] --> V["efpga.py validate"]
  PRO["configs/*/gen*.yaml"] --> V
  V --> OUT1["stdout: Validated 12 proposed profiles"]
  LUT["--lut integer, 0 to 0xFFFF"] --> P["efpga.py pack"]
  P --> PKT["12-byte EFPD v1 file (build/ or chosen path)"]
  PKT --> I["efpga.py inspect"]
  I --> OUT2["stdout: decoded JSON"]
  ROAD["releases/compatibility/epu-targets.json"] --> T["tests/test_starter.py"]
  CAT --> T
  TBV["testbench stimulus"] --> TILE["efpga_demo_tile: cfg_* signals"]
  TILE --> Y["y output; PASS line or fatal stop"]
  PKT -.-|"not connected: RTL does not parse packets"| TILE
  EPU["epu repository"] -.->|"copied by hand today; pinned reference is the target (EI21)"| ROAD
```

## Flow-matrix participation

The repository runs entirely in zone Z5 today. The rows below are the baseline [flow matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) rows in which eFPGA artifacts take part. The target rows depend on how a configured fabric is placed at run time, which the design does not yet state (see gaps). Forbidden flows F28 to F34 are listed as required controls in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-to-deny).

| Flow | Source to destination | Role of eFPGA | Required authority or constraint | Negative acceptance | State |
| --- | --- | --- | --- | --- | --- |
| flow F24 | Z5 CI to Z5 independent signer | Produces the candidate and evidence | Source digest, tests, role separation | Unapproved candidate rejected; no key export | Not implemented: no release lane, CI keeps no artifact ([`.github/workflows/validate.yml`](../../.github/workflows/validate.yml)) |
| flow F25 | Z5 independent signer to Z6 artifact service | Subject of the release (artifact bytes) | Signed manifest and actual artifact digest | Consumer verification failure | Not implemented: no tag, `source_commit: null` ([`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json)) |
| flow F31 | Z5 coding agent or CI identity to Z5 production signing key | Must deny | DENY | Self-sign or self-approve attempt rejected | Required control; the repository holds no signing step or key |
| flow F19 | Z6 artifact service to Z4 updated | Target: carries a fabric configuration artifact | Verified metadata and digest, size, trust epoch | Wrong signer, corrupt or expired package | Not implemented; no production configuration format exists |
| flow F20 | Z4 updated to Z0 boot/update path | Target: configuration install into the fabric | Independent verification, compatible safe maintenance state | Interruption, denied mode, wrong board | Not implemented; draft lifecycle in [`specs/configuration/README.md`](../../specs/configuration/README.md) |
| flow F21 | Z0 boot/update path to Z4 updated | Target: report actual configuration state | Actual slot, version, health trial result | Restart or failure, reconcile then recover | Not implemented; draft `STATUS` and `ERROR` registers |
| flow F02 | Z0 control to Z0 output driver | Target: fabric endpoints that drive outputs stay under one output owner | Single output owner; limits and protection | Deny other bus masters; watchdog and fault test | Not implemented; [master-design.md](master-design.md) §4 keeps system access policy with the SoC |

## Persistence

- Source data (catalog, profiles, schema, roadmap table, release manifest, templates, requirements) is committed to Git.
- Generated outputs go under `build/`, which [`.gitignore`](../../.gitignore) excludes together with `output/`, `*.demo`, `*.bit`, `*.gds`, `*.vcd`, `*.fst` and `*.log`. [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) writes `build/parity.demo`; `make rtl-test` writes `build/tb` ([`Makefile`](../../Makefile)).
- No database, cache or evidence store exists. CI keeps no artifact: [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) has no upload step.
- [`SHA256SUMS`](../../SHA256SUMS) records checksums of the original package; it is stale (eFPGA#4).

## Provenance and evidence records produced (ADR-205, ADR-208)

| Record | What it shows | Kind |
| --- | --- | --- |
| [`verification/validation-report.md`](../../verification/validation-report.md) | A hand-recorded run of the validator, 13 tests and the demo script; records that RTL simulation was not run | Manual record, not a typed receipt |
| [`verification/requirements.csv`](../../verification/requirements.csv) | Requirement ID, evidence path and status (`python-test`, `not-executed-here`, `planned`) | Trace table |
| [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | Validated scope ("Python starter tests", "profile catalog") and unvalidated scope (RTL simulation, fabric synthesis, vendor ports, host integration, ASIC signoff, silicon) | Draft manifest; `source_commit` and `graph_sha256` are null |
| [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv) | Columns for measured or estimated values with source commit, graph digest and tool version | Template; no rows |
| CI run logs of [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | Python validator and test pass or fail | GitHub Actions log only |

ADR-208 decision 1 requires evidence per dimension (cataloged, implementation or build, host test, simulation, hardware test, integrated qualification, supported). At 6bcd116 the repository has host-test evidence in CI logs and no simulation evidence. No record produced here is a signed artifact; ADR-205 decision 8 keeps signing out of pull-request CI.

## Current state

Data moves only between files in this repository and the Python tool. The demo packet and the RTL are two separate demonstrations with no data path between them ([`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md): "The RTL ... does not parse the packet"). The epu table enters the repository as a copied file and is checked by a test with hard-coded values. The schema and the validator describe the profile format twice and differ on `lut_inputs` and empty `research_targets` strings.

## Target state (v10.2.1)

- The epu generation data is read from a pinned epu commit (EI21; ADR-206 decision 2).
- The RTL simulation job produces a typed result with tool version, inputs, completeness and pass, fail or not-run status (ADR-208 decision 2; EI28). EC06 is the organisation test-receipt contract (producers: EoSim and domain owners).
- An EC04 register description, when a host-visible block exists, is the single source for generated headers and simulation register tests (architecture.md §4.3 "HSI"; EI13).
- A release record binds source commit, architecture and interface revisions, profile ID and resource-graph digest, as [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md) proposes and EFPGA-007 asks consumers to pin; it is published as an EC07 component manifest through `release.yml` (EI27).
- A production configuration bitstream carries the fields listed in [`specs/bitstream/README.md`](../../specs/bitstream/README.md) and is installed only through the maintenance flows F18 to F21 (register entry L07: "Qualify signed bitstream and hardware interface in a defined experiment").

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No typed evidence record (ADR-208) for any dimension; simulation evidence absent | Requirement R-01 `not-executed-here` in [`verification/requirements.csv`](../../verification/requirements.csv); no upload step in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI28) |
| epu data copied, not pinned | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) | EI21 |
| No EC04 artifact; the register map is prose without reset values or error enumeration | [`specs/registers/README.md`](../../specs/registers/README.md) | EI13 |
| Release identity not recorded, so consumers cannot pin eFPGA as [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) expects | `source_commit: null`, `graph_sha256: null` in [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json); no git tag | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI27) |
| The contract index has no row for the fabric configuration bitstream and its release identity (fabric ID, graph digest, bit mapping), which the eos FPGA adapter (L07), eBoot and epu would consume | [`specs/bitstream/README.md`](../../specs/bitstream/README.md), [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md); contract index rows EC04, EC09 and EC16 do not name it | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| The design does not say which runtime flows carry a fabric configuration, so the target rows flow F19 to flow F21 and flow F02 above are this document's reading | Flow matrix; ADR-207; EI30 does not list eFPGA | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| Schema and validator disagree on two profile rules | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json), `validate_profile` | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
