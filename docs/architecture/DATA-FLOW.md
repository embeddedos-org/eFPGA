# eFPGA: Data flow

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Data objects and formats

| Object | Format | Defined in | Cross-repository contract |
| --- | --- | --- | --- |
| Profile catalog | JSON, `schema_version: "0.1"`, list of `{id, path, status}` | [`configs/catalog.json`](../../configs/catalog.json); rules in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) `validate_catalog` | None |
| Profile | JSON-compatible YAML (EFPGA-006): `product_id`, `generation`, `family`, `fabric`, `routing`, `resources`, `research_targets`, `host_interfaces_target`, `note` | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json); rules in `validate_profile` | None |
| EFPD v1 demo packet | 12 bytes, little-endian: magic `EFPD`, version 1, flags (bit 0 registered), 16-bit truth table, CRC32 of bytes 0 to 7 | [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) | None; educational format only |
| Decoded packet report | JSON object with `format`, `lut`, `registered`, `crc32`, `authenticity` | `unpack_demo` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | None |
| RTL configuration | Parallel signals `cfg_load`, `cfg_truth_table[15:0]`, `cfg_registered` | [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) | None |
| epu generation table | JSON: per generation `core`, `pro`, `max`, `priority_families`, `multi_fabric_target` | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) (status `proposed-not-tested`) | Target: pinned epu reference (EI21), not a copy |
| Release manifest | JSON: release, status, `source_commit`, revisions, `graph_sha256`, licence status, validated and unvalidated scope | [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | None today |
| Host dependency pin (example) | YAML: repository, version, commit, artifact and graph digests, interface revision, profile | [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) | Proposed shape for consumers; not an EC contract |
| Hardware/software interface | Not present | Draft prose register table in [`specs/registers/README.md`](../../specs/registers/README.md) | EC04 (eFPGA is a producer) |

## Flow diagram

```mermaid
flowchart LR
  CAT["configs/catalog.json"] --> V["efpga.py validate"]
  PRO["configs/*/gen*.yaml"] --> V
  V --> OUT1["stdout: Validated 12 proposed profiles"]
  LUT["--lut integer (0 to 0xFFFF)"] --> P["efpga.py pack"]
  P --> PKT["12-byte EFPD v1 file (build/ or chosen path)"]
  PKT --> I["efpga.py inspect"]
  I --> OUT2["stdout: decoded JSON"]
  ROAD["releases/compatibility/epu-targets.json"] --> T["tests/test_starter.py"]
  TBV["testbench stimulus"] --> TILE["efpga_demo_tile (cfg_* signals)"]
  TILE --> Y["y output, PASS line or fatal stop"]
  PKT -.-|"not connected: RTL does not parse packets"| TILE
```

## Persistence

- Source data (catalog, profiles, schema, roadmap table, release manifest) is committed to Git.
- Generated outputs go under `build/`, which [`.gitignore`](../../.gitignore) excludes together with `*.demo`, `*.bit`, `*.gds`, `*.vcd`, `*.fst` and `*.log`. [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) writes `build/parity.demo`; `make rtl-test` writes `build/tb` ([`Makefile`](../../Makefile)).
- No database, cache or evidence store exists. CI keeps no artifact: [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) has no upload step.

## Provenance and evidence records produced (ADR-205, ADR-208)

Current records:

| Record | What it shows | Kind |
| --- | --- | --- |
| [`verification/validation-report.md`](../../verification/validation-report.md) | A hand-recorded run of the validator, 13 tests and the demo script; records that RTL simulation was not run | Manual record, not a typed receipt |
| [`verification/requirements.csv`](../../verification/requirements.csv) | Requirement ID, evidence path and status (`python-test`, `not-executed-here`, `planned`) | Trace table |
| [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) | Validated scope ("Python starter tests", "profile catalog") and unvalidated scope (RTL simulation, synthesis, vendor ports, host integration, ASIC signoff, silicon) | Draft manifest; `source_commit` and `graph_sha256` are null |
| [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv) | Columns for measured or estimated values with source commit, graph digest and tool version | Template; no rows |
| CI run logs of [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | Python validator and test pass or fail | GitHub Actions log only |

ADR-208 requires evidence per dimension (cataloged, implementation or build, host test, simulation, hardware test, integrated qualification, supported). At 6bcd116 the repository has host-test evidence in CI logs and no simulation evidence. No record produced here is a signed artifact; ADR-205 places release signing under the `.github` release rules, never in a component's pull-request CI.

## Current state

Data moves only between files in this repository and the Python tool. The demo packet and the RTL are two separate demonstrations with no data path between them ([`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md): "The RTL ... does not parse the packet"). The epu table enters the repository as a copied file and is checked by a test with hard-coded values.

## Target state (v10.2.1)

- The epu generation data is read from a pinned epu commit (EI21; ADR-206).
- The RTL simulation job produces a typed result with tool version, inputs, completeness and pass, fail or not-run status (ADR-208 decision 2). EC06 is the organisation test-receipt contract (producer: EoSim and domain owners).
- An EC04 register description, when a host-visible block exists, is the single source for generated headers and simulation register tests (architecture.md §4.3 "HSI"; EI13).
- A release record binds source commit, architecture and interface revisions, profile ID and resource-graph digest, as [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md) already proposes, and EFPGA-007 asks consumers to pin it.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No typed evidence record (ADR-208) for any dimension; simulation evidence absent | [`verification/requirements.csv`](../../verification/requirements.csv) row R-01 `not-executed-here`; no upload step in [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| epu data copied, not pinned | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) | EI21 |
| No EC04 artifact | [`specs/registers/README.md`](../../specs/registers/README.md) | EI13 |
| Release identity not recorded, so consumers cannot pin eFPGA as [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) expects | `source_commit: null` and `graph_sha256: null` in [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json); `git tag` is empty | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
