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
| Resource graph, bit mapping and fabric identity | None exist; specified in [`specs/routing/README.md`](../../specs/routing/README.md), [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md) | A configuration is only valid for the exact fabric it was compiled for (EFPGA-005) |
| Future user configuration bitstreams | None exist; the production format is a draft ([`specs/bitstream/README.md`](../../specs/bitstream/README.md)) | They control fabric behaviour inside a host SoC |
| Future signing keys and trust roots | None in the repository | Authority over which configurations a device accepts |
| Host memory and buses reachable by the fabric | Not applicable today (no host adapter) | Named as an asset in [`specs/security/README.md`](../../specs/security/README.md) |

## Trust boundaries and zones (ADR-207)

ADR-207 defines seven trust zones: Z0 device controller and protection, Z1 trust and audit, Z2 restricted local services, Z3 inference, agents and third-party code, Z4 maintenance, factory and repair, Z5 engineering and CI, Z6 site, fleet and cloud administration.

| Part | Zone today | Zone in the target design | Basis |
| --- | --- | --- | --- |
| Repository, CI job `python`, `efpga.py`, local RTL simulation | Z5 | Z5 | architecture.md §5.3 "Z5 Engineering, editor, CI and lab"; §4.3 "EDA tools never run on deployed device controllers" |
| Release signing of an eFPGA artifact | None (no release) | Z5 independent signer, outside CI identity | ADR-205 decisions 1 and 8; flow F24 |
| Configured fabric inside a device | None | Not placed by the design. This document's reading: fabric endpoints that drive outputs fall under the Z0 single output owner (flow F02) | ADR-207 decision 2; gap below |
| Loading a fabric configuration | None | Not placed by the design. This document's reading: a maintenance operation in Z4 through flows F18 to F21 | ADR-205 decision 1 ("Field installation and update ... Device-side eBoot and eFirmware (Z4)"); architecture.md §4.3 "FPGA configuration ... need part-specific authorization and tests"; gap below |

Diagram: the Z5 subgraph is current state; the other subgraphs are target state and use this document's reading where the design is silent.

```mermaid
flowchart LR
  subgraph Z5["Z5 engineering and CI (current)"]
    REPO["eFPGA repository and validate.yml"]
    TOOL["efpga.py and local RTL simulation"]
    SIGNER["Independent release signer (target)"]
  end
  subgraph Z6["Z6 artifact service (target)"]
    ART["Signed eFPGA release and configuration"]
  end
  subgraph Z4["Z4 maintenance updater (target)"]
    UPD["Configuration install: stage, verify, apply"]
  end
  subgraph Z0["Z0 device controller and protection (target)"]
    FAB["eFPGA fabric endpoints"]
    CTRL["Output owner and protection"]
  end
  EXT["External bitstream or packet"] -->|"untrusted input"| TOOL
  REPO -.->|"flow F24: candidate and evidence"| SIGNER
  SIGNER -.->|"flow F25"| ART
  ART -.->|"flow F19"| UPD
  UPD -.->|"flow F20: authorized, verified configuration"| FAB
  FAB -.->|"flow F21: actual state"| UPD
  CTRL -.->|"flow F02: single output owner"| FAB
```

Relation to the organisation zone diagrams:

- [`diagrams/04-hardware-authorization.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/04-hardware-authorization.mmd): the V0 to V4 gate applies to boards, not to the fabric. Its final node "Signed release manifest; separate factory or flash approval" is the pattern a fabric configuration follows; the `PREVIEW` node ("not a hardware authorization") matches the status of the EFPD demo packet.
- [`diagrams/06-runtime.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/diagrams/06-runtime.mmd): no node represents a fabric. The nearest nodes are `C` "Deterministic controller Z0" and `UPD` "eos-updated: maintenance Z4" with the edge "authorized update".
- Every external bitstream is untrusted ([`SECURITY.md`](../../SECURITY.md), [`README.md`](../../README.md) section "Security"). The design places configuration authority on the host side: "SoC owns system address decoding, IOMMU and access policy; eFPGA owns its local bounds and fabric isolation contract" ([master-design.md](master-design.md) §4). eBoot "owns early hardware initialization and platform trust policy" ([`integrations/eBoot/README.md`](../../integrations/eBoot/README.md)).

## Identities, keys and signing (ADR-205)

- The repository holds no keys, certificates or signing identities. [`CONTRIBUTING.md`](../../CONTRIBUTING.md) and the root [`README.md`](../../README.md) forbid committing private keys; [`rtl/security/README.md`](../../rtl/security/README.md) says production private keys never go into RTL or test vectors.
- ADR-205 decision 1 separates authorities: release signing belongs to the release signer under the release policy (owner open as OD-11); field installation needs an authenticated manifest, compatibility and a rollback floor. Decision 8 keeps signing identities out of pull-request CI. Decision 9 forbids autonomous agents from invoking programming, fuse, erase or signing operations.
- The draft register map notes that "a short discovery ID is not a cryptographic proof" and that a full identity digest belongs in a signed manifest ([`specs/registers/README.md`](../../specs/registers/README.md)).
- Register entry L07 asks for a "signed bitstream" qualified in a defined experiment; [`specs/bitstream/README.md`](../../specs/bitstream/README.md) lists the fields a production format must carry (signed metadata, algorithm and key identifiers, anti-rollback policy).

## Supply-chain controls

- No third-party source is vendored; candidates must be pinned with versions, hashes, licence and provenance before adoption ([`third-party/README.md`](../../third-party/README.md), [`third-party/candidates.md`](../../third-party/candidates.md)).
- Restricted PDK files, vendor tools and proprietary IP are excluded from the repository and public releases ([`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`docs/licensing/README.md`](../../docs/licensing/README.md)).
- Generated binaries (`*.bit`, `*.gds`, `*.demo`, `build/`) are excluded from Git ([`.gitignore`](../../.gitignore)).
- Placeholder release manifests keep identity fields null instead of invented hashes ([`releases/manifests/README.md`](../../releases/manifests/README.md), [`delivery/manifests/README.md`](../../delivery/manifests/README.md)).
- Weights, firmware and bitstreams are kept as separate artifact types ([`docs/configuration/README.md`](../../docs/configuration/README.md), [`integrations/eAI/README.md`](../../integrations/eAI/README.md)).

## Controls present today

| Control | Path |
| --- | --- |
| Strict profile validation: exact field sets, integer type checks that exclude booleans, LUT count consistency, allow-listed host interface names, catalog ID and path agreement | `validate_profile`, `validate_catalog` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) |
| Demo packet decoding checks length, magic, version, flags and CRC32 and reports `authenticity: "not authenticated"`; the format is limited to educational use | `unpack_demo` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py); [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) |
| Negative tests for corrupted, truncated, bad-flag and out-of-range packets and for unknown fields, wrong IDs and boolean integers | [`tests/test_starter.py`](../../tests/test_starter.py) |
| `` `default_nettype none `` in all SystemVerilog files (no implicit nets) | [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv), [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv), [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) |
| The demo tile is labelled as not a configuration controller | Comment in [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) |
| No signing step or key material in CI | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| Private vulnerability reporting policy | [`SECURITY.md`](../../SECURITY.md) |
| Design proposals must state security impact | [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) section "Compatibility and security impact" |
| Validated versus unvalidated scope recorded per release | [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) |

## Controls the design requires

These are design requirements, phrased generically; none is claimed as implemented.

1. Configuration data is verified (integrity, signature, fabric and graph identity, revision, policy) and authorised before it is applied; the fabric stays isolated while loading and fails closed ([`specs/configuration/README.md`](../../specs/configuration/README.md), [`specs/bitstream/README.md`](../../specs/bitstream/README.md); EFPGA-004, EFPGA-008; ADR-205 decision 1; register entry L07).
2. Production configuration uses a format distinct from the demo format, with signed metadata and anti-rollback policy (EFPGA-008; [`specs/bitstream/README.md`](../../specs/bitstream/README.md)).
3. Isolation claims for the fabric and any DMA path need enforcement (MPU, MMU, IOMMU, ACL or equivalent) plus tests; names and boundaries alone are not evidence (ADR-207 decision 10).
4. Signing identities stay out of pull-request CI, and signing and evidence lanes run only in allowlisted workflow files (ADR-205 decision 8).
5. No autonomous agent triggers device configuration or programming (ADR-205 decision 9).
6. Dependencies and toolchains used for evidence are pinned and recorded (ADR-208 decision 2; EB:B17).
7. The component enters a profile only under the admission rule for open private findings (EI15; ADR-207 decision 9).
8. Security verification is planned as listed in [`verification/security/README.md`](../../verification/security/README.md) before any security claim is made; requirement C-01 in [`verification/requirements.csv`](../../verification/requirements.csv) is `planned`.
9. The forbidden flows below are denied by design and each has a negative test once a runtime component exists.

### Forbidden flows to deny

The baseline flow matrix marks flows F28 to F34 as forbidden. For eFPGA they apply as follows; each is a required control, not an implemented one.

| Flow | Forbidden path | Required control for eFPGA | Negative acceptance (flow matrix) |
| --- | --- | --- | --- |
| flow F28 | Z3 any to Z0 output or driver | No inference worker, agent or third-party code loads a fabric configuration or drives fabric endpoints directly | Direct access negative test |
| flow F29 | Z3 any to Z1 key export or audit delete | Fabric RTL and test vectors hold no production keys; no fabric path reads key material ([`rtl/security/README.md`](../../rtl/security/README.md)) | No raw keys or audit deletion |
| flow F30 | Z2 ordinary or Z3 any to Z4 activation or slot write | Activating a fabric configuration is a maintenance operation reachable only through a separate maintenance role | No maintenance access without separate role |
| flow F31 | Z5 coding agent or CI identity to Z5 production signing key | eFPGA CI and agents never hold or use a production signing key; releases are signed by the independent signer (ADR-205 decisions 8 and 9) | Self-sign or self-approve attempt rejected |
| flow F32 | Z6 cloud or fleet to Z0 actuator | No remote path configures the fabric or drives its outputs without the Z4 maintenance path | Remote command bypass fails |
| flow F33 | Z3 model worker to arbitrary network or device node | A model worker uses a fabric accelerator only under an explicit, separate accelerator contract; none exists (see gaps) | Sandbox negative test |
| flow F34 | MQTT any topic to Z0 raw actuation | No MQTT message configures the fabric or drives its outputs without authenticated ingress checks | Broker ACK or retained command is not permission |

## Current state

The repository is a Z5 research artifact: design sources, a host-side validation tool and demo RTL. It contains no configuration loader, no host adapter and no key material. The controls present are input validation in the tool, negative tests, RTL coding discipline, the absence of signing in CI, a private reporting policy and supply-chain hygiene rules. No security validation, certification or production security is claimed ([`specs/security/README.md`](../../specs/security/README.md): "No certified or production-secure implementation is included").

## Target state (v10.2.1)

- Configuration authority sits with the host platform and the Z4 maintenance role; the fabric enforces its local bounds and isolation contract (ADR-205 decision 1; ADR-207; [master-design.md](master-design.md) §4 and §5), once the design places the fabric in a zone.
- Release integrity follows ADR-205: signed releases by the independent release signer, consumers pin exact artifacts (EFPGA-007; EI27).
- Security evidence is typed per dimension and never borrowed from functional tests (ADR-208 decision 1).
- Forbidden flows F28 to F34 have negative tests in the owning repositories once a runtime fabric component exists.

## Gaps (not security findings)

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| CI is not yet in an allowlisted workflow file with the organisation guard and approval gate | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | [eFPGA#1](https://github.com/embeddedos-org/eFPGA/issues/1) |
| Named owners not recorded; no CODEOWNERS | No CODEOWNERS file in the repository | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI33; OD-7) |
| ADR-206 ratification record absent | No `decisions/` directory | [eFPGA#3](https://github.com/embeddedos-org/eFPGA/issues/3) |
| ADR-207 and EI30 assign no zone to a configured fabric or to the fabric configuration path; the zone rows above are this document's reading | ADR-207 decision 1; architecture.md §5.3; EI30 owner list does not include eFPGA | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
| Flow F33 names an "explicit separate provider/accelerator contract" that does not exist for fabric accelerators | Flow matrix row F33; contract index; [`ip/accelerators/README.md`](../../ip/accelerators/README.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (design package) |
