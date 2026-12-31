# eFPGA: Component design

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The intended layer decomposition (specification, fabric architecture, generator, user compilation, configuration, host interface, physical realization, validation) is in [master-design.md](master-design.md) §2. This file maps that decomposition onto the directories that exist at 6bcd116 and gives every top-level subsystem its own subsection (template rule 9). At 6bcd116 the repository tracks 236 files (`git ls-tree -r 6bcd116`; 243 with the seven files this set adds); 173 of them are `README.md` scope notes. The executable parts are one Python tool, one Python test module, two SystemVerilog design files, one testbench, one shell script and one Makefile. Everything else is data, templates or scope notes, and this file says which is which.

## Component table

No repository file names owners: there is no CODEOWNERS file, and the organisation has not yet named owners (OD-7). "eFPGA maintainers" means the role, not named people.

| Subsystem | Path | Responsibility | State at 6bcd116 | Owner |
| --- | --- | --- | --- | --- |
| Profile catalog and profiles | `configs/` | Twelve proposed fabric profiles, their catalog and JSON Schema | Data, checked by the validator | eFPGA maintainers |
| Host tool (CLI) | `tools/cli/` | Validate the catalog; pack and inspect EFPD v1 demo packets | Implemented | eFPGA maintainers |
| Planned fabric and user toolchain | `tools/` (10 other folders) | Generator, synthesis, mapping, packing, placement, routing, timing, bitstream, resource analysis | Scope notes only | eFPGA maintainers |
| Fabric RTL | `rtl/` (19 folders) | Portable SystemVerilog fabric | `efpga_lut4` and `efpga_demo_tile` implemented; the other folders are scope notes | eFPGA maintainers |
| Python tests | `tests/` | 13 unit tests over the CLI functions | Implemented; run in CI | eFPGA maintainers |
| Verification | `verification/` | RTL testbench, requirements trace, validation record, planned formal, CDC, coverage, integration, regression and security verification | Testbench and trace present; testbench not run in CI | eFPGA maintainers |
| Simulation plan | `sim/` | Staged simulation from unit to system | Scope notes only | eFPGA maintainers |
| Specifications | `specs/` | Draft contracts for fabric, routing, configuration, interfaces, registers, bitstream, security, IP packaging | Drafts; only the demo packet format is implemented | eFPGA maintainers |
| Host software | `software/` | Portable HAL, drivers, firmware, runtime, scheduler, SDK, bindings | Scope notes only | eFPGA maintainers |
| Host integrations | `integrations/` | Adapter notes for 11 hosts, one pinned-dependency example | Notes and one example; none executed | eFPGA maintainers |
| Platforms | `platforms/` | Vendor FPGA ports, ASIC process notes, generic and virtual targets | Five unvalidated port templates; notes | eFPGA maintainers |
| Physical design | `physical-design/` | ASIC flow stages from constraints to tapeout | Scope notes only | eFPGA maintainers |
| User IP library | `ip/` | Reference user designs mapped onto the fabric | Scope notes only | eFPGA maintainers |
| Examples | `examples/` | Standalone demo script; planned application examples | One script; notes | eFPGA maintainers |
| Benchmarks | `benchmarks/` | Measurement rules and a results template | Header-only CSV; notes | eFPGA maintainers |
| Releases | `releases/` | Draft manifest, epu generation table, release notes | Draft data with null identity fields | eFPGA maintainers |
| Delivery | `delivery/` | Rules for source, soft-IP, hard-IP, integrated, standalone and third-party deliverables | Scope notes only | eFPGA maintainers |
| Research | `research/` | Research programme notes | Scope notes only | eFPGA maintainers |
| Documentation | `docs/` | Architecture, fabric families, configuration, integration, vendor support, licensing, roadmap, developer guide | Prose and DOT/SVG diagrams | eFPGA maintainers |
| Third-party policy | `third-party/` | Dependency policy and candidate tool list | Policy; nothing vendored | eFPGA maintainers |
| Build and CI | `Makefile`, `.github/` | Make targets, one GitHub Actions workflow, one issue template | Implemented | eFPGA maintainers |
| Root metadata | `README.md`, `ROADMAP.md`, `CHANGELOG.md`, `LICENSE*`, `SECURITY.md`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `FILE_INDEX.md`, `SHA256SUMS` | Project description, milestones, licences, policies, package inventory | Present | eFPGA maintainers |

## Component diagram

Solid edges exist in files at 6bcd116; dashed edges are planned in scope notes.

```mermaid
flowchart TB
  subgraph EXEC["Executable today"]
    CLI["tools/cli/efpga.py"]
    TST["tests/test_starter.py"]
    LUT["rtl/primitives/lut/efpga_lut4.sv"]
    TILE["rtl/tiles/efpga_demo_tile.sv"]
    TB["verification/unit/tb_demo_tile.sv"]
    MK["Makefile"]
    CI[".github/workflows/validate.yml"]
    DEMO["examples/standalone/run_demo.sh"]
  end
  subgraph DATA["Data and templates"]
    CFG["configs/ catalog, 12 profiles, schema"]
    REL["releases/ manifest, epu table"]
    REQ["verification/requirements.csv"]
    PORT["platforms/*/port.template.json"]
    BEN["benchmarks/results.template.csv"]
    DEP["integrations/epu/dependency.example.yaml"]
  end
  subgraph PLAN["Planned (scope notes)"]
    GEN["tools/ generator and user compiler"]
    FAB["rtl/ routing, switch matrix, configuration, top"]
    SW["software/ HAL, runtime, SDK"]
    PD["physical-design/ and platforms/asic/"]
    SIM["sim/ staged simulation"]
  end
  CFG --> CLI
  TST --> CLI
  TST --> REL
  CI --> CLI
  CI --> TST
  MK --> CLI
  MK --> TST
  MK -.->|"rtl-test, needs Icarus Verilog"| TB
  DEMO --> CLI
  TB --> TILE
  TILE --> LUT
  REQ -.->|"evidence paths"| TST
  REQ -.->|"evidence path"| TB
  CFG -.-> GEN
  GEN -.-> FAB
  FAB -.-> PD
  SW -.-> FAB
  SIM -.-> FAB
  PORT -.-> FAB
  BEN -.-> GEN
  DEP -.-> REL
```

## Subsystems

### Profile catalog and profiles (`configs/`)

- **Path.** [`configs/catalog.json`](../../configs/catalog.json); `configs/small/gen1.yaml` to `gen4.yaml`, `configs/medium/gen1.yaml` to `gen4.yaml`, `configs/large/gen1.yaml` to `gen4.yaml`; [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json); [`configs/custom/README.md`](../../configs/custom/README.md).
- **Responsibility.** Record the twelve proposed research profiles `eFPGA-G1-S` to `eFPGA-G4-L` (three families times four generations, EFPGA-002) as data, not as RTL forks ([`configs/README.md`](../../configs/README.md)).
- **Public interface.** The catalog (`schema_version`, `profiles[]` of `{id, path, status}`) and the profile format `schema_version: "0.1"` with the eleven top-level fields `schema_version`, `product_id`, `generation`, `family`, `status`, `fabric`, `routing`, `resources`, `research_targets`, `host_interfaces_target`, `note`. The files are JSON-compatible YAML so the standard library can parse them (EFPGA-006). Field-level detail is in [DATA-FLOW.md](DATA-FLOW.md#profile-fields-and-the-rules-that-check-them).
- **Internal structure.** One folder per family. Each family shares one grid (S 8 x 8, M 32 x 32, L 128 x 128) and four LUT4s per tile, giving 256, 4,096 and 65,536 reference LUTs ([`configs/small/README.md`](../../configs/small/README.md), [`configs/medium/README.md`](../../configs/medium/README.md), [`configs/large/README.md`](../../configs/large/README.md)). Later generations add segment lengths, BRAM and DSP targets and research targets; for example [`configs/large/gen4.yaml`](../../configs/large/gen4.yaml) lists 48 tracks per channel, segment lengths 1, 2 and 4, 128 BRAM and 128 DSP targets and ten research targets. Every profile carries the note "Illustrative unvalidated target".
- **Dependencies.** None at run time. Read by `validate_catalog` and `validate_profile` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py). The JSON Schema is documentation; the validator does not load it.
- **Tests.** `test_all_profiles`, `test_lut_count`, `test_wrong_id`, `test_unknown_field`, `test_boolean_not_integer`, `test_target_list` in [`tests/test_starter.py`](../../tests/test_starter.py); requirement rows P-01 to P-03 in [`verification/requirements.csv`](../../verification/requirements.csv).
- **Note.** The schema and the validator encode the field rules twice and differ in two places: the schema allows any `lut_inputs` integer from 1 while the validator requires exactly 4, and the schema allows empty strings in `research_targets` while the validator rejects them. `configs/custom/` is reserved; the validator rejects any ID outside the twelve.

### Host tool (`tools/cli/`)

- **Path.** [`tools/cli/efpga.py`](../../tools/cli/efpga.py) (99 lines), [`tools/cli/README.md`](../../tools/cli/README.md).
- **Responsibility.** Validate the official profile catalog and write or read the 12-byte educational EFPD v1 packet. It does not synthesize, generate, route or program a fabric ([`tools/cli/README.md`](../../tools/cli/README.md)).
- **Public interface.** Three sub-commands parsed by `argparse` in `main`: `validate`; `pack --lut <int> [--registered] --output <path>` (`--lut` accepts any base prefix through `int(v, 0)`); `inspect <path>`. Module functions `validate_profile(p)`, `validate_catalog(root=ROOT)`, `pack_demo(lut, registered=False)`, `unpack_demo(data)`. Helpers `require`, `keys`, `integer`, `unique_strings`. Constants `ROOT` (two levels above the file), `FOLDERS = {'S': 'small', 'M': 'medium', 'L': 'large'}`, `MAGIC = b'EFPD'`. It is not a packaged library: the repository has no `setup.py`, `pyproject.toml` or `__init__.py`.
- **Internal structure.** `validate_catalog` derives the expected `{id: path}` map from `FOLDERS` and generations 1 to 4, checks each catalog entry, loads the profile with `json.loads`, calls `validate_profile`, and finally requires that all twelve IDs were seen. `pack_demo` uses `struct.pack('<4sBBH', MAGIC, 1, flags, lut)` and appends the `zlib.crc32` of that header. `unpack_demo` reverses this and returns a report with `authenticity: "not authenticated"`. `main` maps `ValueError`, `OSError` and `TypeError` to `error: <message>` on stderr and exit code 1.
- **Dependencies.** Python standard library only: `argparse`, `json`, `struct`, `sys`, `zlib`, `pathlib`.
- **Tests.** All 13 tests in [`tests/test_starter.py`](../../tests/test_starter.py); see [Python tests](#python-tests-tests).

```mermaid
flowchart LR
  ARGS["argparse: validate, pack, inspect"] --> MAIN["main"]
  MAIN -->|"validate"| VC["validate_catalog(ROOT)"]
  VC --> VP["validate_profile(data)"]
  VC --> FILES["configs/catalog.json and 12 profile files"]
  MAIN -->|"pack"| PD["pack_demo(lut, registered)"]
  PD --> OUT["--output path: 12 bytes"]
  MAIN -->|"inspect"| UD["unpack_demo(bytes)"]
  UD --> JSON["JSON report on stdout"]
  VP --> REQ["require / keys / integer / unique_strings"]
  PD --> REQ
  UD --> REQ
  REQ -->|"ValueError"| ERR["stderr 'error: ...', exit 1"]
```

### Planned fabric and user toolchain (`tools/`)

- **Path.** [`tools/README.md`](../../tools/README.md) and ten folders, each holding one scope note.
- **Responsibility.** Two toolchains that share one versioned resource graph: manufacturing (profile to RTL and graph) and user compilation (user HDL to fabric-specific bitstream) ([`tools/README.md`](../../tools/README.md), [master-design.md](master-design.md) §6, `pipelines` diagram in [diagrams/README.md](diagrams/README.md)).
- **Public interface.** None yet ("Only the demo CLI is implemented", [`tools/README.md`](../../tools/README.md)).
- **Internal structure (planned).**

| Folder | Planned role | Gate stated in the note |
| --- | --- | --- |
| [`tools/config-generator/`](../../tools/config-generator/README.md) | Normalize a profile, check derived counts, produce architecture identity | Generation of fabric parameters is planned |
| [`tools/fabric-generator/`](../../tools/fabric-generator/README.md) | RTL, canonical resource graph and configuration-bit ownership from one profile; candidates FABulous and OpenFPGA | Deterministic IDs; graph compared to RTL |
| [`tools/synthesis/`](../../tools/synthesis/README.md) | Separate ASIC fabric synthesis from user HDL synthesis; Yosys candidate | Reproducible mapped netlist and equivalence |
| [`tools/technology-mapping/`](../../tools/technology-mapping/README.md) | Map user logic to LUTs, FFs and hard blocks | Equivalence against the synthesized design |
| [`tools/packing/`](../../tools/packing/README.md) | Pack mapped cells into legal tiles | No illegal packing |
| [`tools/placement/`](../../tools/placement/README.md) | Assign packed blocks to resource sites | Legal, reproducible placement |
| [`tools/routing/`](../../tools/routing/README.md) | Route over the canonical graph; nextpnr, custom backend or VTR | Route legality and bit-map correspondence |
| [`tools/timing-analysis/`](../../tools/timing-analysis/README.md) | User-design delays from the architecture timing model | Calibrated model, reproducible reports |
| [`tools/bitstream/`](../../tools/bitstream/README.md) | Translate legal routes and logic configuration into graph-specific bits | Round-trip decode, identity checks, negative tests |
| [`tools/resource-analysis/`](../../tools/resource-analysis/README.md) | Utilization and channel occupancy | Counts compared to graph and tool output |

- **Dependencies (planned).** The resource graph from `tools/fabric-generator/` (EFPGA-005); candidate open tools in [`third-party/candidates.md`](../../third-party/candidates.md), none installed.
- **Tests.** None.

```mermaid
flowchart LR
  subgraph MFG["Manufacturing flow (planned)"]
    PRO["Profile (configs/)"] --> CG["config-generator"] --> FG["fabric-generator"]
    FG --> RTLG["Generated RTL"]
    FG --> GRAPH["Resource graph + bit ownership"]
  end
  subgraph USER["User compilation flow (planned)"]
    HDL["User HDL"] --> SYN["synthesis"] --> TM["technology-mapping"] --> PK["packing"] --> PL["placement"] --> RT["routing"] --> TA["timing-analysis"] --> BS["bitstream"]
  end
  GRAPH -.->|"shared identity (EFPGA-005)"| PL
  GRAPH -.-> RT
  GRAPH -.-> BS
  RT --> RA["resource-analysis"]
```

### Fabric RTL (`rtl/`)

- **Path.** Implemented: [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv) (9 lines) and [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) (31 lines). Planned: the other folders under `rtl/`, one scope note each ([`rtl/README.md`](../../rtl/README.md)).
- **Responsibility.** Portable synthesizable SystemVerilog is the intended source of fabric behaviour; technology primitives sit behind adapters ([`rtl/README.md`](../../rtl/README.md)). Licensed CERN-OHL-P-2.0 ([`LICENSE`](../../LICENSE)).
- **Public interface.**
  - `module efpga_lut4 (input logic [3:0] a, input logic [15:0] truth_table, output logic y)`; `assign y = truth_table[a]`.
  - `module efpga_demo_tile (input logic clk, rst_n, cfg_load, input logic [15:0] cfg_truth_table, input logic cfg_registered, input logic [3:0] a, output logic y)`.
- **Internal structure.** The tile instantiates `efpga_lut4 u_lut` and holds three registers in one `always_ff @(posedge clk)` block: `truth_table`, `registered_mode` and `q`. A synchronous active-low reset clears all three; otherwise `cfg_load` loads the truth table and mode and clears `q`; otherwise `q` captures the LUT output. `y` is `q` in registered mode and the combinational LUT output otherwise. Both files begin with `` `default_nettype none `` and end with `` `default_nettype wire ``. The tile carries the comment "Educational local tile; NOT an authenticated configuration controller."
- **Planned folders.** Logic and primitives: [`rtl/logic/`](../../rtl/logic/README.md) (four LUT4 cells per tile), [`rtl/primitives/`](../../rtl/primitives/README.md) with `carry-chains/`, `flip-flops/`, `multiplexers/`; [`rtl/arithmetic/`](../../rtl/arithmetic/README.md), [`rtl/dsp/`](../../rtl/dsp/README.md), [`rtl/memory/`](../../rtl/memory/README.md). Interconnect: [`rtl/routing/`](../../rtl/routing/README.md), [`rtl/switch-matrix/`](../../rtl/switch-matrix/README.md), [`rtl/interconnect/`](../../rtl/interconnect/README.md) (host adapter), [`rtl/io/`](../../rtl/io/README.md). Control: [`rtl/configuration/`](../../rtl/configuration/README.md), [`rtl/reconfiguration/`](../../rtl/reconfiguration/README.md), [`rtl/security/`](../../rtl/security/README.md), [`rtl/debug/`](../../rtl/debug/README.md). Infrastructure: [`rtl/clock/`](../../rtl/clock/README.md), [`rtl/reset/`](../../rtl/reset/README.md), [`rtl/power/`](../../rtl/power/README.md), [`rtl/common/`](../../rtl/common/README.md). Integration: [`rtl/top/`](../../rtl/top/README.md). Each note states a gate, for example "compare RTL connectivity against graph" in `rtl/routing/`.
- **Dependencies.** A SystemVerilog-2012 simulator ([`Makefile`](../../Makefile) uses `iverilog -g2012`).
- **Tests.** [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv); not run in CI; requirement R-01 is `not-executed-here`.

```mermaid
flowchart TB
  subgraph NOW["Implemented"]
    TILE["efpga_demo_tile: truth_table, registered_mode, q"] --> LUT["efpga_lut4 u_lut"]
  end
  subgraph PLANNED["Planned composition (rtl/top/README.md)"]
    TOP["rtl/top"] --> CFGC["rtl/configuration controller"]
    TOP --> MESH["Generated tile array"]
    TOP --> IF["rtl/interconnect host adapter"]
    TOP --> ISO["rtl/io endpoints + isolation"]
    MESH --> LOGIC["rtl/logic: 4 x LUT4 + FF"]
    MESH --> SWM["rtl/switch-matrix + rtl/routing"]
    MESH --> HARD["rtl/memory, rtl/dsp"]
    CFGC --> SEC["rtl/security"]
    TOP --> CRP["rtl/clock, rtl/reset, rtl/power"]
  end
  LOGIC -.->|"extends"| LUT
```

### Python tests (`tests/`)

- **Path.** [`tests/test_starter.py`](../../tests/test_starter.py) (59 lines), [`tests/README.md`](../../tests/README.md).
- **Responsibility.** Host-side unit tests of the CLI functions; they "do not simulate RTL, prove security or validate actual device resources" ([`tests/README.md`](../../tests/README.md)).
- **Public interface.** `python3 -m unittest discover -s tests -v`; two `unittest.TestCase` classes.
- **Internal structure.** The module loads `tools/cli/efpga.py` with `importlib.util.spec_from_file_location`. `ProfileTests` (7 tests): `test_all_profiles`, `test_lut_count`, `test_wrong_id`, `test_unknown_field`, `test_boolean_not_integer`, `test_target_list`, `test_epu_roadmap`. `PacketTests` (6 tests): `test_roundtrip` (four truth tables times two modes), `test_parity`, `test_corruption`, `test_truncated`, `test_bad_flags`, `test_bad_range` (inputs -1, 65536 and `True`).
- **Dependencies.** `copy`, `importlib.util`, `json`, `struct`, `unittest`, `zlib`, `pathlib`; reads `configs/` and [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json).
- **Evidence.** Re-run for this document at 6bcd116 with local Python 3.15.0: "Ran 13 tests ... OK". CI runs them with Python 3.11 ([`.github/workflows/validate.yml`](../../.github/workflows/validate.yml)). `test_epu_roadmap` hard-codes the copied epu core counts (EI21).

### Verification (`verification/`)

- **Path.** [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv), [`verification/requirements.csv`](../../verification/requirements.csv), [`verification/validation-report.md`](../../verification/validation-report.md), and scope notes in `cdc/`, `coverage/`, `formal/`, `integration/`, `regression/`, `security/`, `unit/`.
- **Responsibility.** Track requirements with IDs, link tests and results, and plan lint, elaboration, simulation, formal, coverage and host or physical gates before a release ([`verification/README.md`](../../verification/README.md)).
- **Public interface.** Testbench module `tb_demo_tile` (the top for `iverilog -s tb_demo_tile`); requirements CSV with columns `requirement_id, scope, requirement, evidence, status`.
- **Internal structure.** The testbench drives a 10 ns clock (`always #5 clk=~clk`), uses a `tick` task, connects the DUT with `.*`, and runs seven checks that each call `$fatal(1, ...)` on mismatch: reset, parity over all 16 inputs with truth table `16'h6996`, configuration clears `q`, registered capture with `16'hAAAA`, hold, second capture, second reset. Success prints `PASS: LUT4 demo tile`. The CSV has ten rows: P-01 to P-03, B-01 and B-02 (`python-test`), R-01 (`not-executed-here`), F-01, C-01, I-01 and D-01 (`planned`).
- **Planned folders.** [`verification/formal/`](../../verification/formal/README.md) (single-driver muxes, bounded FIFOs, no unauthorized commit, fail-closed isolation), [`verification/cdc/`](../../verification/cdc/README.md) (CDC and RDC report), [`verification/coverage/`](../../verification/coverage/README.md) (requirement, functional and code coverage), [`verification/integration/`](../../verification/integration/README.md), [`verification/regression/`](../../verification/regression/README.md) (pinned tools and seeds), [`verification/security/`](../../verification/security/README.md). These correspond to capability register entries HW23, HW24 and HW25 (see [README.md](README.md#design-flow-traceability)).
- **Dependencies.** Icarus Verilog or another SystemVerilog-2012 simulator; CI installs none.
- **Tests.** The testbench is itself the test; no CI job runs it (EI13).

```mermaid
flowchart LR
  REQ["requirements.csv: 10 rows"] --> P["P-01..P-03, B-01, B-02: python-test"]
  REQ --> R["R-01: not-executed-here"]
  REQ --> PL["F-01, C-01, I-01, D-01: planned"]
  P --> TST["tests/test_starter.py (CI)"]
  R --> TB["verification/unit/tb_demo_tile.sv (local only)"]
  PL --> NOTES["verification/integration, security; physical-design/signoff notes"]
  VR["validation-report.md: manual record, RTL not run"] -.-> R
```

### Simulation plan (`sim/`)

- **Path.** [`sim/README.md`](../../sim/README.md) and `behavioral/`, `fabric/`, `gate-level/`, `rtl/`, `system/`, `unit/` (one note each).
- **Responsibility.** Progress from primitives to tile, fabric, host and system; record seed, inputs, tool version and waveforms on failure; keep host Python tests separate from RTL simulation.
- **Public interface.** None. [`sim/unit/README.md`](../../sim/unit/README.md) points to `make rtl-test`.
- **Internal structure.** Planned stages: behavioural model of graph and configuration ([`sim/behavioral/README.md`](../../sim/behavioral/README.md)), tiny-mesh route programming ([`sim/fabric/README.md`](../../sim/fabric/README.md)), RTL suites with deterministic seeds ([`sim/rtl/README.md`](../../sim/rtl/README.md)), gate-level with authorized libraries ([`sim/gate-level/README.md`](../../sim/gate-level/README.md)), and system with host bus and controller ([`sim/system/README.md`](../../sim/system/README.md)).
- **Dependencies and tests.** None implemented. `sim/` and `verification/` overlap in scope; `verification/unit/` holds the only testbench.

### Specifications (`specs/`)

- **Path.** [`specs/README.md`](../../specs/README.md); `bitstream/` (with [`demo-format.md`](../../specs/bitstream/demo-format.md)), `configuration/`, `fabric/`, `interfaces/`, `ip-contracts/`, `registers/`, `routing/`, `security/`.
- **Responsibility.** Draft contracts that become normative after review: "Except for the demo format and profile validation semantics, these are draft design contracts awaiting implementation and review" ([`specs/README.md`](../../specs/README.md)).
- **Public interface (draft).**

| Spec | Content at 6bcd116 | Relation to the organisation design |
| --- | --- | --- |
| [`specs/fabric/README.md`](../../specs/fabric/README.md) | LUT4 semantics (`a=0` selects bit 0); stable resource ID = tile coordinate, kind, index | Fabric ownership (ADR-206 decision 2) |
| [`specs/routing/README.md`](../../specs/routing/README.md) | Directed resource graph; one configuration owner per mux; graph digest | Release identity (EFPGA-005) |
| [`specs/configuration/README.md`](../../specs/configuration/README.md) | RESET/ISOLATED to STAGED, VERIFIED, APPLYING, READY; errors return to isolated | Field authority (ADR-205 decision 1); register entry L07 |
| [`specs/interfaces/README.md`](../../specs/interfaces/README.md) | 32-bit little-endian register bus over AXI4-Lite, APB or Wishbone; ready/valid streams; optional host-authorized DMA | EC04 minimum semantics (bus, IRQ and DMA) |
| [`specs/registers/README.md`](../../specs/registers/README.md) | Prose register table with `ID`, `ABI_REV`, `CAPS`, `STATUS`, `CONTROL`, `ERROR`, `CFG_LENGTH`, `CFG_DATA` and further rows | EC04 producer share; not machine-readable (architecture.md §4.3 "HSI") |
| [`specs/bitstream/README.md`](../../specs/bitstream/README.md), [`demo-format.md`](../../specs/bitstream/demo-format.md) | Implemented demo format; required fields of a future production format | EFPGA-008; no organisation contract (see gaps) |
| [`specs/ip-contracts/README.md`](../../specs/ip-contracts/README.md) | Release identity fields: commit, revisions, profile ID, graph digest, toolchain locks, SHA-256 | EC07 component release |
| [`specs/security/README.md`](../../specs/security/README.md) | Draft threat model | ADR-205, ADR-207 |

- **Dependencies and tests.** The demo format is tested through `PacketTests`; no other spec has a test.

### Host software (`software/`)

- **Path.** [`software/README.md`](../../software/README.md); `bindings/` (`c/`, `cpp/`, `python/`, `rust/`), `drivers/`, `firmware/`, `hal/`, `runtime/`, `scheduler/`, `sdk/`.
- **Responsibility, as the notes state it.** "Portable HAL and runtime abstractions are owned here; EoS-specific kernel integration belongs in eos" ([`software/README.md`](../../software/README.md)).
- **Public interface (planned).** Host-independent `discover`, `configure`, `status`, `isolate` and `recover` operations ([`software/hal/README.md`](../../software/hal/README.md)); a stable C ABI with C++, Rust and Python wrappers ([`software/bindings/README.md`](../../software/bindings/README.md)); an SDK with capability discovery ([`software/sdk/README.md`](../../software/sdk/README.md)).
- **Internal structure (planned).** The runtime manages fabric identity, bitstream authorization, leases and lifecycle ([`software/runtime/README.md`](../../software/runtime/README.md)); the scheduler starts with an exclusive fabric lease ([`software/scheduler/README.md`](../../software/scheduler/README.md)); firmware stages authorized configuration and handles interrupts and timeouts ([`software/firmware/README.md`](../../software/firmware/README.md)); drivers use OS bus, IRQ and DMA APIs ([`software/drivers/README.md`](../../software/drivers/README.md)).
- **Reconciliation.** ADR-206 decision 3 says HAL and drivers extend `eos/hal` and `eos/drivers`, and register entry L07 places the FPGA adapter in eos ("eFPGA research + eos FPGA adapter"). `software/hal/` and `software/drivers/` plan a fabric HAL and platform drivers in this repository. Neither ADR-206 nor these notes say whether a portable fabric access library may live here. This set records it as a conflict and a gap.
- **Dependencies and tests.** None implemented.

```mermaid
flowchart TB
  APP["Host application"] -.-> SDK["software/sdk"]
  SDK -.-> BIND["software/bindings: C ABI, C++, Rust, Python"]
  BIND -.-> RTM["software/runtime: identity, authorization, lifecycle"]
  RTM -.-> SCH["software/scheduler: exclusive lease"]
  RTM -.-> HAL["software/hal: discover, configure, status, isolate, recover"]
  HAL -.-> DRV["software/drivers (conflicts with ADR-206 decision 3)"]
  HAL -.-> FW["software/firmware"]
  DRV -.->|"target owner"| EOSD["eos/hal and eos/drivers: eos FPGA adapter (L07)"]
```

### Host integrations (`integrations/`)

- **Path.** [`integrations/README.md`](../../integrations/README.md); one note each in `EoSim/`, `EoStudio/`, `arm/`, `eAI/`, `eBoot/`, `eIPC/`, `ebuild/`, `eos/`, `riscv/`, `third-party/`; `epu/` with [`dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) and `gen1/` to `gen4/` notes.
- **Responsibility.** "Adapters consume versioned contracts. Keep partner-specific code outside portable fabric RTL ... No host integration has been executed" ([`integrations/README.md`](../../integrations/README.md)).
- **Public interface.** The dependency example (`schema_version: "0.1"`, `status: example-not-buildable`) with `dependencies.efpga.{repository, version, commit, artifact_sha256, graph_sha256, interface_revision, fabric_profile, integration}`, `interfaces.{control, data, interrupts, dma, iommu}` and `configuration.{authenticated_bitstream, isolation, recovery}`, the last three set to `required-for-production`.
- **Internal structure.** Ownership statements per host: eos owns kernel driver, authorization and device management ([`integrations/eos/README.md`](../../integrations/eos/README.md)); eBoot owns early initialization and trust policy ([`integrations/eBoot/README.md`](../../integrations/eBoot/README.md)); eAI owns models and inference ([`integrations/eAI/README.md`](../../integrations/eAI/README.md)); epu owns NoC, processor and SoC glue ([`integrations/epu/README.md`](../../integrations/epu/README.md)); EoSim consumes a behavioural model ([`integrations/EoSim/README.md`](../../integrations/EoSim/README.md)); ebuild must not duplicate fabric generators ([`integrations/ebuild/README.md`](../../integrations/ebuild/README.md)).
- **Dependencies and tests.** None executed.

```mermaid
flowchart LR
  EF["eFPGA release (target): commit, artifact and graph digests, interface revision, profile"]
  EF -.->|"pinned IP (EFPGA-007)"| EPU["epu"]
  EF -.->|"portable contracts, SDK"| EOS["eos: driver, authorization, device management"]
  EF -.->|"reset/config contract"| EBOOT["eBoot: trust policy"]
  EF -.->|"accelerator capabilities"| EAI["eAI"]
  EF -.->|"behavioural model"| EOSIM["EoSim"]
  EF -.->|"tool schema"| STUDIO["EoStudio"]
  EF -.->|"toolchain locks"| EBUILD["ebuild"]
  EF -.->|"published ABI only"| EXT["arm, riscv, third-party SoC"]
  EIPC["eIPC"] -.-|"only where host messaging needs it"| EF
```

### Platforms (`platforms/`)

- **Path.** [`platforms/README.md`](../../platforms/README.md); `amd/`, `intel/`, `lattice/`, `microchip/`, `gowin/`, each with a note and `port.template.json`; `asic/` with `gf180mcu/`, `ihp-sg13g2/`, `sky130/`; `generic/`; `virtual/`.
- **Responsibility.** Every real port must identify board, part, tool release, clocks, resets, constraints, primitive mapping and functional tests; FPGA-on-FPGA emulation uses separate outer and inner bitstreams ([`platforms/README.md`](../../platforms/README.md)).
- **Public interface.** Port template fields `status` (`unvalidated`), `vendor`, `board`, `part`, `toolchain`, `tool_version`, `constraints`, `source_commit`, `test_report`, all `null` except `status` and `vendor` ([`platforms/amd/port.template.json`](../../platforms/amd/port.template.json)).
- **Internal structure.** Vendor notes list candidate device families (for example Spartan to Versal in [`platforms/amd/README.md`](../../platforms/amd/README.md)) and say "No board constraints or vendor bitstream are provided". ASIC notes are process exploration only, with no PDK bundled ([`platforms/asic/sky130/README.md`](../../platforms/asic/sky130/README.md)). [`platforms/generic/README.md`](../../platforms/generic/README.md) is the portable simulation target; [`platforms/virtual/README.md`](../../platforms/virtual/README.md) is the EoSim behavioural-model target.
- **Design trace.** A filled vendor port is the evidence register entry HW26 asks for ("Named board/bitstream and measured timing/workload").
- **Dependencies and tests.** None.

### Physical design (`physical-design/`)

- **Path.** [`physical-design/README.md`](../../physical-design/README.md); `constraints/`, `floorplanning/`, `placement/`, `clock-tree/`, `power-planning/`, `routing/`, `timing/`, `dft/`, `signoff/`, `tapeout/`.
- **Responsibility.** Plan the ASIC realization of the fabric; never infer ASIC frequency, power or area from FPGA emulation. Licensed CERN-OHL-P-2.0 ([`LICENSE`](../../LICENSE)).
- **Public interface.** None.
- **Internal structure.** Ten stage notes, each with a gate, for example "reviewed SDC and clock inventory" ([`physical-design/constraints/README.md`](../../physical-design/constraints/README.md)) and "Tapeout requires independent approval; this folder is planning only" ([`physical-design/tapeout/README.md`](../../physical-design/tapeout/README.md)). Requirement D-01 (process-specific signoff) is `planned`.
- **Design trace.** architecture.md §4.3 assigns physical design and signoff to "epu / eFPGA with partners" at X3; capability register entry HW28 names only "conditional epu" (see gaps).

```mermaid
flowchart LR
  CON["constraints"] --> FP["floorplanning"] --> PL["placement"] --> CTS["clock-tree"] --> RT["routing"] --> TIM["timing"] --> SO["signoff"] --> TO["tapeout (independent approval)"]
  PP["power-planning"] --> RT
  DFT["dft"] --> SO
```

### User IP library (`ip/`)

- **Path.** [`ip/README.md`](../../ip/README.md); `accelerators/`, `artificial-intelligence/`, `communication/`, `peripherals/`, `processors/`, `reference-cores/`, `signal-processing/`.
- **Responsibility.** User designs packaged separately from the base fabric, each with provenance, interface metadata, constraints, test vectors and a compatible profile; the fabric does not own epu processor RTL ([`ip/README.md`](../../ip/README.md)). Licensed CERN-OHL-P-2.0.
- **Internal structure.** Planned reference kernels: quantized dot products and inference operators, with weights kept separate from bitstreams ([`ip/artificial-intelligence/README.md`](../../ip/artificial-intelligence/README.md)); compute kernels ([`ip/accelerators/README.md`](../../ip/accelerators/README.md)); UART, SPI and I2C ([`ip/communication/README.md`](../../ip/communication/README.md)); GPIO and timers ([`ip/peripherals/README.md`](../../ip/peripherals/README.md)); third-party soft cores, without copying epu cores ([`ip/processors/README.md`](../../ip/processors/README.md)); FIR filters ([`ip/signal-processing/README.md`](../../ip/signal-processing/README.md)).
- **Design trace.** The organisation's accelerator path names "eAI delegates + epu RTL + eos driver" (hardware reference §11) and does not place fabric-hosted accelerators (see gaps).
- **Dependencies and tests.** None.

### Examples (`examples/`)

- **Path.** [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) (6 lines), [`examples/standalone/parity.md`](../../examples/standalone/parity.md); planned notes in `ai-acceleration/`, `epu-integration/`, `healthcare/`, `iot/`, `networking/`, `robotics/`, `third-party-soc/`.
- **Responsibility.** Show the first use without an epu or eos dependency ([`examples/standalone/README.md`](../../examples/standalone/README.md)).
- **Public interface.** `sh examples/standalone/run_demo.sh`: `set -eu`, change to the repository root, create `build/`, pack `0x6996` to `build/parity.demo` and inspect it.
- **Tests.** Not in CI. The run is recorded in [`verification/validation-report.md`](../../verification/validation-report.md) and was reproduced for this document at 6bcd116 (CRC `29b036d8`).

### Benchmarks (`benchmarks/`)

- **Path.** [`benchmarks/README.md`](../../benchmarks/README.md), [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv); notes in `area/`, `latency/`, `performance/`, `power/`, `reconfiguration/`, `routing/`, `throughput/`.
- **Responsibility.** Report target and measured values separately, with profile, graph ID, source and tool revisions; "No benchmark measurements are claimed".
- **Public interface.** CSV header `profile_id, source_commit, graph_sha256, workload, metric, value, unit, measured_or_estimated, tool_version, platform, conditions, notes`; no rows.
- **Design trace.** The `measured_or_estimated` column serves ADR-208 decision 6 and register entry V1026 ("actual silicon distinct from FPGA").

### Releases (`releases/`)

- **Path.** [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json), [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`releases/release-notes/v0.1.0-draft.md`](../../releases/release-notes/v0.1.0-draft.md) and READMEs.
- **Responsibility.** Draft release scope, epu compatibility data and notes; "This draft has no signed release or manufactured silicon" ([`releases/README.md`](../../releases/README.md)).
- **Public interface.** Manifest fields `release`, `status` (`local-design-scaffold-not-published`), `source_commit` (null), `architecture_revision` and `interface_revision` (`0.1-draft`), `graph_sha256` (null), `license_status`, `artifact_status`, `validated_scope`, `unvalidated_scope`. Compatibility table with `status: proposed-not-tested` and four `generations[]` rows.
- **Tests.** `test_epu_roadmap` reads the compatibility table.

### Delivery (`delivery/`)

- **Path.** [`delivery/README.md`](../../delivery/README.md); `hard-ip/`, `integrated/`, `manifests/`, `soft-ip/`, `standalone/`, `third-party/`.
- **Responsibility.** Keep source, soft-IP, hard-IP and demo artifacts separate; a manifest binds source, architecture, toolchain, hash, licence and maturity. Each deliverable kind states its gate, for example "clean build without EPU or EoS" ([`delivery/standalone/README.md`](../../delivery/standalone/README.md)) and "matching source and graph identity plus system regression" ([`delivery/integrated/README.md`](../../delivery/integrated/README.md)).
- **Design trace.** The deliverable kinds correspond to the EC07 component manifest and the release scopes of ADR-204; no deliverable exists.

### Research (`research/`)

- **Path.** [`research/README.md`](../../research/README.md); `advanced-materials/`, `architectures/`, `chiplets/`, `publications/`, `reconfigurable-ai/`.
- **Responsibility.** Reproducible experiments, negative results, small-fabric correctness before capacity escalation. Topics include LUT4 versus LUT6 and routing parameters ([`research/architectures/README.md`](../../research/architectures/README.md)), chiplet links ([`research/chiplets/README.md`](../../research/chiplets/README.md)) and reconfigurable AI comparisons ([`research/reconfigurable-ai/README.md`](../../research/reconfigurable-ai/README.md)).
- **Design trace.** Research milestones X1 to X4; no product gate depends on them (ADR-206 decision 2).

### Documentation (`docs/`)

- **Path.** `docs/architecture/` (this set, [master-design.md](master-design.md), [decisions.md](decisions.md), [diagrams/](diagrams/README.md) with five DOT and SVG pairs); [`docs/configuration/`](../../docs/configuration/README.md), [`docs/developer-guide/`](../../docs/developer-guide/README.md), [`docs/fabric/`](../../docs/fabric/README.md) with [`product-families.md`](../../docs/fabric/product-families.md), [`docs/integration/`](../../docs/integration/README.md) with [`epu-compatibility.md`](../../docs/integration/epu-compatibility.md), [`docs/licensing/`](../../docs/licensing/README.md), [`docs/roadmap/`](../../docs/roadmap/README.md), [`docs/specifications/`](../../docs/specifications/README.md), [`docs/vendor-support/`](../../docs/vendor-support/README.md); index [`docs/README.md`](../../docs/README.md).
- **Responsibility.** Explain the system; `specs/` defines the contracts ([`docs/README.md`](../../docs/README.md)). Each document is reconciled in [README.md](README.md#reconciliation-of-in-repository-design-documents).

### Third-party policy (`third-party/`)

- **Path.** [`third-party/README.md`](../../third-party/README.md), [`third-party/candidates.md`](../../third-party/candidates.md).
- **Responsibility.** No upstream source is bundled; candidates must be pinned with versions, hashes, SPDX identifier and provenance before adoption. The candidate list is in [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md).

### Build and CI (`Makefile`, `.github/`)

- **Path.** [`Makefile`](../../Makefile) (targets `validate`, `test`, `rtl-test`), [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) (workflow "Starter validation", job `python`), [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) (sections "Problem and scope", "Proposed contract and alternatives", "Compatibility and security impact", "Verification evidence and acceptance criteria", "Dependency/license impact").
- **Responsibility.** Local convenience targets and push and pull-request CI. Sequences are in [EXECUTION-FLOW.md](EXECUTION-FLOW.md).

### Root metadata

- **Path.** [`README.md`](../../README.md), [`ROADMAP.md`](../../ROADMAP.md) (milestones v0.1 to v1.0 and "Later"), [`CHANGELOG.md`](../../CHANGELOG.md) (one entry, `0.1.0-draft`), [`LICENSE`](../../LICENSE), [`LICENSE-APACHE-2.0`](../../LICENSE-APACHE-2.0), [`LICENSE-CERN-OHL-P-2.0`](../../LICENSE-CERN-OHL-P-2.0), [`SECURITY.md`](../../SECURITY.md), [`CONTRIBUTING.md`](../../CONTRIBUTING.md), [`CODE_OF_CONDUCT.md`](../../CODE_OF_CONDUCT.md), [`FILE_INDEX.md`](../../FILE_INDEX.md), [`SHA256SUMS`](../../SHA256SUMS).
- **Responsibility.** Project description, milestones, licences, contribution, conduct and security policy, and the inventory of the original package. `FILE_INDEX.md` and `SHA256SUMS` describe the original package and are stale (tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4)).

## Public interfaces

| Interface | Definition | Consumers today |
| --- | --- | --- |
| CLI `efpga.py validate` | No arguments; prints "Validated N proposed profiles"; exit 0 or 1 | [`Makefile`](../../Makefile), [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| CLI `efpga.py pack --lut <int> [--registered] --output <path>` | Writes a 12-byte EFPD v1 packet; prints `Wrote demo packet: <path>` | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) |
| CLI `efpga.py inspect <path>` | Prints the decoded packet as indented JSON | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) |
| Python functions `validate_profile`, `validate_catalog`, `pack_demo`, `unpack_demo` | Module-level functions in [`tools/cli/efpga.py`](../../tools/cli/efpga.py); not a packaged library | [`tests/test_starter.py`](../../tests/test_starter.py) via `importlib` |
| Profile format `schema_version: "0.1"` | JSON-compatible YAML (EFPGA-006); rules in `validate_profile`, description in [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json) | Validator |
| EFPD v1 demo packet | [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) | Python tool only; the RTL does not parse it |
| RTL module `efpga_lut4` | Ports `a[3:0]`, `truth_table[15:0]`, `y` | `efpga_demo_tile` |
| RTL module `efpga_demo_tile` | Ports `clk`, `rst_n`, `cfg_load`, `cfg_truth_table[15:0]`, `cfg_registered`, `a[3:0]`, `y` | `tb_demo_tile` only |
| Make targets `validate`, `test`, `rtl-test` | [`Makefile`](../../Makefile) | Developers |

The host register map in [`specs/registers/README.md`](../../specs/registers/README.md) and the host interface contract in [`specs/interfaces/README.md`](../../specs/interfaces/README.md) are drafts; no RTL implements them.

## Extension points

- **New profile.** Add a file under `configs/<family>/` and a catalog entry. `validate_catalog` accepts only the twelve IDs `eFPGA-G1-S` to `eFPGA-G4-L` and the paths it derives from `FOLDERS`, so a new family or generation is a code change plus a schema change ([`docs/developer-guide/README.md`](../../docs/developer-guide/README.md): "Edit a profile only with corresponding schema and validation changes"). Custom profiles need their own ID scheme first ([`configs/custom/README.md`](../../configs/custom/README.md)).
- **New host interface name.** The allowed set is fixed in `validate_profile` (`local`, `AXI4-Lite`, `APB`, `Wishbone`, `stream`, `DMA`) and repeated in the schema enum.
- **New RTL block.** Add it under the matching `rtl/` subsystem rather than a product-specific fork ([`docs/developer-guide/README.md`](../../docs/developer-guide/README.md)).
- **Vendor port.** Fill a `platforms/<vendor>/port.template.json` and document device, toolchain, constraints, clock and reset, and test status ([`platforms/README.md`](../../platforms/README.md)).
- **Host adapter.** Under `integrations/<host>/`; partner-specific code stays outside portable fabric RTL ([`integrations/README.md`](../../integrations/README.md)).
- **Contract or format change.** Open a design issue with [`.github/ISSUE_TEMPLATE/design.md`](../../.github/ISSUE_TEMPLATE/design.md) and write an ADR ([`CONTRIBUTING.md`](../../CONTRIBUTING.md)).

## Current state

Of the 22 subsystems in the component table, six hold executable code (`tools/cli/`, `rtl/`, `tests/`, `verification/`, `examples/`, build and CI), two hold data (`configs/`, `releases/`), eleven hold only scope notes or templates, and three are documentation. The profile schema and the validator encode the same field set twice and differ in two rules. The test `test_epu_roadmap` hard-codes the epu core counts that [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) copies.

## Target state (v10.2.1)

- Component ownership follows ADR-206: the fabric, its generator, configuration controller and fabric bitstream contracts stay here; processor cores stay in epu; board facts stay in ePhysicalAI-PCB-Hardware-Designs; HAL and drivers extend `eos/hal` and `eos/drivers` (decision 3), which constrains `software/hal/` and `software/drivers/`.
- The epu generation table is replaced by a pinned reference to an epu commit (EI21; ADR-206 verification "eFPGA roadmap reference resolves to a pinned epu commit").
- A register block, when implemented, has one authoritative machine-readable register description from which headers and simulation register tests are generated (architecture.md §4.3 "HSI"; EC04; EI13).
- One RTL component is offered as a pinned simulation or synthesis fixture for the ebuild silicon adapter (EB:B17).
- RTL under `rtl/` is simulated with iverilog and linted with verilator in `ci.yml` (ADR-206 verification table; EI13). Register entries HW23 to HW26 describe the verification depth expected at X2.
- Domain-owned schemas are the validation source of truth (ADR-203; EFPGA-006 "later adopt full schema tooling").

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| epu generation counts copied into data and tests instead of a pinned reference | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), `test_epu_roadmap` in [`tests/test_starter.py`](../../tests/test_starter.py), `integrations/epu/gen1/README.md` to `gen4/README.md` | EI21 |
| Profile JSON Schema is not the validation source and disagrees with the validator on `lut_inputs` and on empty `research_targets` entries | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json); `validate_profile` in [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (ADR-203; EFPGA-006) |
| `software/hal/` and `software/drivers/` plan a fabric HAL and drivers here; ADR-206 decision 3 and register entry L07 put HAL, drivers and the FPGA adapter in eos | [`software/README.md`](../../software/README.md), [`software/hal/README.md`](../../software/hal/README.md), [`software/drivers/README.md`](../../software/drivers/README.md) | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| Fabric-hosted accelerator IP has no place in the organisation's accelerator path | [`ip/accelerators/README.md`](../../ip/accelerators/README.md), [`ip/artificial-intelligence/README.md`](../../ip/artificial-intelligence/README.md), [`integrations/eAI/README.md`](../../integrations/eAI/README.md); hardware reference §11 row "AI accelerator" | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| Verification scope notes (formal, CDC, coverage) have no owning repository in the register: HW23 names "hardware research", HW24 and HW25 "hardware verification" | `verification/formal/`, `verification/cdc/`, `verification/coverage/` READMEs; capability register HW23 to HW25 | tracked in [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| No machine-readable register description or generated bindings (EC04 producer share) | [`specs/registers/README.md`](../../specs/registers/README.md) | EI13 |
| RTL not simulated or linted in CI | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | EI13 |
| No owners named for any component | No CODEOWNERS file in the repository | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI33; OD-7) |
