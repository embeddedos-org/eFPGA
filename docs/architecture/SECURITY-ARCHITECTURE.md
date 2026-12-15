# eFPGA: Security architecture

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

The repository's own draft threat model is [`specs/security/README.md`](../../specs/security/README.md), and its reporting policy is [`SECURITY.md`](../../SECURITY.md). This file places them in the organisation design; it does not repeat them.

## Assets

| Asset | Where it lives today | Why it matters |
| --- | --- | --- |
| Fabric design sources (RTL, specifications, profiles) | `rtl/`, `specs/`, `configs/` | Integrity of the design that future hosts will embed |
| Tool source and tests | [`tools/cli/efpga.py`](../../tools/cli/efpga.py), [`tests/test_starter.py`](../../tests/test_starter.py) | Integrity of the checks that gate profile and packet data |
| Release metadata | `releases/` | What a consumer pins (EFPGA-007) |
| Future user configuration bitstreams | None exist; production format is a draft ([`specs/bitstream/README.md`](../../specs/bitstream/README.md)) | They control fabric behaviour inside a host SoC |
| Future signing keys and trust roots | None in the repository | Authority over which configurations a device accepts |
| Host memory and buses reachable by the fabric | Not applicable today (no host adapter) | Named as an asset in [`specs/security/README.md`](../../specs/security/README.md) |

## Trust boundaries and zones (ADR-207)

Diagram: the Z5 subgraph is current state; the Z4 and device subgraphs are target state (none of them exists in this repository).

```mermaid
flowchart LR
  subgraph Z5["Z5 engineering, CI, simulation and offline signing"]
    REPO["eFPGA repository and CI (validate.yml)"]
    TOOL["efpga.py and RTL simulation"]
  end
  subgraph Z4["Z4 maintenance updater and factory provisioning (target)"]
    CFGAUTH["Configuration authority (host side)"]
  end
  subgraph DEV["Device (target)"]
    Z0["Z0 device controller and protection"]
    FAB["eFPGA fabric (hardware block)"]
  end
  EXT["External bitstream or packet"] -->|"untrusted input"| TOOL
  REPO -->|"released source and metadata only"| CFGAUTH
  CFGAUTH -->|"authorised, verified configuration (target)"| FAB
  Z0 -->|"target: Z0 keeps authority over outputs"| FAB
```

- Today everything in this repository sits in Z5: source, CI and the host-side tool. No device-side component exists.
- The design places configuration authority on the host side, not in the fabric: "SoC owns system address decoding, IOMMU and access policy; eFPGA owns its local bounds and fabric isolation contract" ([master-design.md](master-design.md) §4). eBoot "owns early hardware initialization and platform trust policy" ([`integrations/eBoot/README.md`](../../integrations/eBoot/README.md)).
- Every external bitstream is untrusted ([`SECURITY.md`](../../SECURITY.md), [`README.md`](../../README.md) section "Security").
- ADR-207 decision 2: no direct route from an LLM, tool, workflow, model update, cloud service or engineering debugger to a HAL or actuator. A fabric that drives outputs falls under the same rule.

## Identities, keys and signing (ADR-205)

- The repository holds no keys, certificates or signing identities. [`CONTRIBUTING.md`](../../CONTRIBUTING.md) and the root [`README.md`](../../README.md) forbid committing private keys; [`rtl/security/README.md`](../../rtl/security/README.md) says production private keys never go into RTL or test vectors.
- ADR-205 decision 1 separates authorities: release signing belongs to the release signer under `.github` release rules; field installation needs an authenticated manifest, compatibility and a rollback floor. Decision 8 keeps signing identities out of pull-request CI. Decision 9 forbids autonomous agents from invoking programming, fuse, erase or signing operations; architecture.md §4.3 lists FPGA configuration among the paths that need part-specific authorization and tests.
- The draft register map notes that "a short discovery ID is not a cryptographic proof" and that a full identity digest belongs in a signed manifest ([`specs/registers/README.md`](../../specs/registers/README.md)).

## Supply-chain controls

- No third-party source is vendored; candidates must be pinned with versions, hashes, licence and provenance before adoption ([`third-party/README.md`](../../third-party/README.md), [`third-party/candidates.md`](../../third-party/candidates.md)).
- Restricted PDK files, vendor tools and proprietary IP are excluded from the repository and public releases ([`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`docs/licensing/README.md`](../../docs/licensing/README.md)).
- Generated binaries (`*.bit`, `*.gds`, `*.demo`, `build/`) are excluded from Git ([`.gitignore`](../../.gitignore)).
- Placeholder release manifests keep identity fields null instead of invented hashes ([`releases/manifests/README.md`](../../releases/manifests/README.md), [`delivery/manifests/README.md`](../../delivery/manifests/README.md)).

## Controls present today

| Control | Path |
| --- | --- |
| Strict profile validation: exact field sets, integer type checks that exclude booleans, LUT count consistency, allow-listed host interface names, catalog ID and path agreement | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) `validate_profile`, `validate_catalog` |
| Demo packet decoding checks length, magic, version, flags and CRC32; the format specification limits the packet to educational use | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) `unpack_demo`; [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) |
| Negative tests for corrupted, truncated, bad-flag and out-of-range packets and for unknown fields | [`tests/test_starter.py`](../../tests/test_starter.py) |
| `default_nettype none` in all SystemVerilog files (no implicit nets) | [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv), [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv), [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) |
| Private vulnerability reporting policy | [`SECURITY.md`](../../SECURITY.md) |
| Design proposals must state security impact | [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) section "Compatibility and security impact" |
| Validated versus unvalidated scope recorded per release | [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) |

## Controls the design requires

These are design requirements, phrased generically; none is claimed as implemented.

1. Configuration data is verified (integrity, signature, fabric and graph identity, revision, policy) and authorised before it is applied; the fabric stays isolated while loading and fails closed ([`specs/configuration/README.md`](../../specs/configuration/README.md), [`specs/bitstream/README.md`](../../specs/bitstream/README.md); EFPGA-004, EFPGA-008; ADR-205 decision 1).
2. Production configuration uses a format distinct from the demo format, with signed metadata and anti-rollback policy (EFPGA-008; [`specs/bitstream/README.md`](../../specs/bitstream/README.md)).
3. Isolation claims for the fabric and any DMA path need enforcement (MPU, MMU, IOMMU, ACL or equivalent) plus tests; names and boundaries alone are not evidence (ADR-207 decision 10).
4. Signing identities stay out of pull-request CI, and signing and evidence lanes run only in allowlisted workflow files (ADR-205 decision 8).
5. No autonomous agent triggers device configuration or programming (ADR-205 decision 9).
6. Dependencies and toolchains used for evidence are pinned and recorded (ADR-208 decision 2; EB:B17).
7. The component enters a profile only under the admission rule for open private findings (EI15; ADR-207 decision 9).
8. Security verification is planned as listed in [`verification/security/README.md`](../../verification/security/README.md) before any security claim is made; requirement C-01 in [`verification/requirements.csv`](../../verification/requirements.csv) is `planned`.

## Current state

The repository is a Z5 research artifact: design sources, a host-side validation tool and demo RTL. It contains no configuration loader, no host adapter and no key material. The controls present are input validation in the tool, negative tests, RTL coding discipline, a private reporting policy and supply-chain hygiene rules. No security validation, certification or production security is claimed ([`specs/security/README.md`](../../specs/security/README.md): "No certified or production-secure implementation is included").

## Target state (v10.2.1)

- Configuration authority sits with the host platform and the Z4 maintenance and provisioning roles; the fabric enforces its local bounds and isolation contract (ADR-207; [master-design.md](master-design.md) §4 and §5).
- Release integrity follows ADR-205: signed releases by the independent release signer, consumers pin exact artifacts (EFPGA-007).
- Security evidence is typed per dimension and never borrowed from functional tests (ADR-208).

## Gaps (not security findings)

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| CI is not yet in an allowlisted workflow file with the organisation guard and approval gate | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1) |
| Named owners not recorded; no CODEOWNERS | No CODEOWNERS file in the repository | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (OD-7) |
| ADR-206 ratification record absent | No `decisions/` directory | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) |
