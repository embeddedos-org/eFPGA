# eFPGA: Component design

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

The intended layer decomposition (specification, fabric architecture, generator, user compilation, configuration, host interface, physical realization, validation) is in [master-design.md](master-design.md) §2 and is not repeated here. This file describes the parts that exist and marks planned parts as planned.

## Component table

No repository file names owners: there is no CODEOWNERS file, and the organisation has not yet named owners (OD-7). "eFPGA maintainers" below means the role, not named people.

| Component | Path | Responsibility | State | Owner |
| --- | --- | --- | --- | --- |
| Profile catalog | [`configs/catalog.json`](../../configs/catalog.json) | Lists the 12 profile IDs, paths and status | Implemented (data) | eFPGA maintainers |
| Profiles | `configs/small/gen1.yaml` to `configs/large/gen4.yaml` (12 files) | Proposed fabric targets: grid, LUTs per tile, routing targets, BRAM and DSP targets, host interface targets | Implemented (data; "illustrative unvalidated target") | eFPGA maintainers |
| Profile JSON Schema | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json) | Draft 2020-12 schema of a profile | Present; not read by the validator | eFPGA maintainers |
| Validator and packet tool | [`tools/cli/efpga.py`](../../tools/cli/efpga.py) | `validate` the catalog; `pack` and `inspect` EFPD v1 demo packets | Implemented | eFPGA maintainers |
| LUT4 primitive | [`rtl/primitives/lut/efpga_lut4.sv`](../../rtl/primitives/lut/efpga_lut4.sv) | `y = truth_table[a]` for a 4-bit input and 16-bit truth table | Implemented (demo) | eFPGA maintainers |
| Demo tile | [`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) | One LUT4, synchronous active-low reset, local config load, optional registered output | Implemented (demo) | eFPGA maintainers |
| RTL testbench | [`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) | Reset, 16-input parity, registered capture and hold | Present; not run in CI | eFPGA maintainers |
| Python tests | [`tests/test_starter.py`](../../tests/test_starter.py) | 13 tests over the validator, packet round trip and the epu roadmap table | Implemented; run in CI | eFPGA maintainers |
| Requirements trace | [`verification/requirements.csv`](../../verification/requirements.csv) | Ten requirement rows with evidence path and status | Present | eFPGA maintainers |
| Release metadata | [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json), [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) | Draft release scope; copied epu generation table | Present (draft, null identity fields) | eFPGA maintainers |
| EPU dependency example | [`integrations/epu/dependency.example.yaml`](../../integrations/epu/dependency.example.yaml) | Shape of a pinned eFPGA dependency for a host | Example; status `example-not-buildable` | eFPGA maintainers |
| Platform port templates | `platforms/{amd,intel,lattice,microchip,gowin}/port.template.json` | Fields a vendor port must fill | Templates; status `unvalidated` | eFPGA maintainers |
| Benchmark record template | [`benchmarks/results.template.csv`](../../benchmarks/results.template.csv) | Column set for measured or estimated results | Header only | eFPGA maintainers |
| Demo script | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) | Packs and inspects the parity packet into `build/` | Implemented | eFPGA maintainers |
| Conceptual diagrams | [`diagrams/README.md`](diagrams/README.md) | DOT sources and SVGs for ecosystem, fabric, pipelines, profiles, configuration | Present | eFPGA maintainers |
| Planned blocks | `rtl/{routing,switch-matrix,configuration,interconnect,security,...}`, `tools/{fabric-generator,synthesis,placement,routing,bitstream,...}`, `software/*`, `physical-design/*` | Fabric, generator, compiler, controller, host adapters, physical flow | Scope README only (for example [`rtl/configuration/README.md`](../../rtl/configuration/README.md), [`tools/fabric-generator/README.md`](../../tools/fabric-generator/README.md)) | eFPGA maintainers |

## Public interfaces

| Interface | Definition | Consumers today |
| --- | --- | --- |
| CLI `efpga.py validate` | No arguments; prints "Validated N proposed profiles"; exit 0 or 1 | [`Makefile`](../../Makefile), [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) |
| CLI `efpga.py pack --lut <int> [--registered] --output <path>` | Writes a 12-byte EFPD v1 packet | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) |
| CLI `efpga.py inspect <path>` | Prints the decoded packet as JSON | [`examples/standalone/run_demo.sh`](../../examples/standalone/run_demo.sh) |
| Python functions `validate_profile`, `validate_catalog`, `pack_demo`, `unpack_demo` | Module-level functions in [`tools/cli/efpga.py`](../../tools/cli/efpga.py); not a packaged library | [`tests/test_starter.py`](../../tests/test_starter.py) loads the file with `importlib` |
| Profile format `schema_version: "0.1"` | JSON-compatible YAML (EFPGA-006); fields fixed by `validate_profile` and described by [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json) | Validator |
| EFPD v1 demo packet | [`specs/bitstream/demo-format.md`](../../specs/bitstream/demo-format.md) | Validator tool only; the RTL does not parse it |
| RTL module `efpga_lut4` | Ports `a[3:0]`, `truth_table[15:0]`, `y` | `efpga_demo_tile` |
| RTL module `efpga_demo_tile` | Ports `clk`, `rst_n`, `cfg_load`, `cfg_truth_table[15:0]`, `cfg_registered`, `a[3:0]`, `y` | Testbench only |

The host register map in [`specs/registers/README.md`](../../specs/registers/README.md) and the host interface contract in [`specs/interfaces/README.md`](../../specs/interfaces/README.md) are drafts; no RTL implements them.

## Component diagram

```mermaid
flowchart TB
  subgraph Data["configs/"]
    CAT["catalog.json"]
    PROF["12 profile files"]
    SCH["schema/profile.schema.json"]
  end
  subgraph Tool["tools/cli/efpga.py"]
    VAL["validate_catalog / validate_profile"]
    PACK["pack_demo"]
    UNP["unpack_demo"]
  end
  subgraph HW["rtl/"]
    LUT["efpga_lut4"]
    TILE["efpga_demo_tile"]
  end
  TB["verification/unit/tb_demo_tile.sv"]
  TST["tests/test_starter.py"]
  ROAD["releases/compatibility/epu-targets.json"]
  CAT --> VAL
  PROF --> VAL
  SCH -.->|"not read"| VAL
  TST --> VAL
  TST --> PACK
  TST --> UNP
  TST --> ROAD
  TILE --> LUT
  TB --> TILE
  PACK -.-|"no link: RTL does not parse packets"| TILE
```

## Extension points

- **New profile.** Add a file under `configs/<family>/` and a catalog entry. The validator only accepts the twelve IDs `eFPGA-G1-S` to `eFPGA-G4-L` and the paths it derives ([`tools/cli/efpga.py`](../../tools/cli/efpga.py) `validate_catalog`), so a new family or generation is a code change plus a schema change ([`docs/developer-guide/README.md`](../../docs/developer-guide/README.md): "Edit a profile only with corresponding schema and validation changes").
- **New host interface name.** The allowed set is fixed in `validate_profile` (`local`, `AXI4-Lite`, `APB`, `Wishbone`, `stream`, `DMA`).
- **New RTL block.** Add under the matching `rtl/` subsystem rather than a product-specific fork ([`docs/developer-guide/README.md`](../../docs/developer-guide/README.md)).
- **Vendor port.** Fill a `platforms/<vendor>/port.template.json` and document device, toolchain, constraints, clock and reset, and test status ([`platforms/README.md`](../../platforms/README.md)).
- **Host adapter.** Proposed adapters live under `integrations/<host>/`; partner-specific code stays outside portable fabric RTL ([`integrations/README.md`](../../integrations/README.md)).

## Current state

The only executable components are the Python tool and the two RTL modules with their testbench. Everything else is data, templates or scope notes. The profile schema file and the validator encode the same field set twice; the validator does not load the schema ([`tools/cli/efpga.py`](../../tools/cli/efpga.py) imports only `argparse`, `json`, `struct`, `sys`, `zlib` and `pathlib`). The test `test_epu_roadmap` in [`tests/test_starter.py`](../../tests/test_starter.py) hard-codes the epu core counts that [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json) copies.

## Target state (v10.2.1)

- Component ownership follows ADR-206: the fabric, its generator, configuration controller and fabric bitstream contracts stay here; processor cores stay in epu; board facts stay in ePhysicalAI-PCB-Hardware-Designs; drivers extend `eos/drivers`.
- The epu generation table is replaced by a pinned reference to an epu commit (EI21; ADR-206 verification "eFPGA roadmap reference resolves to a pinned epu commit").
- A register block, when implemented, has one authoritative machine-readable register description from which headers and simulation register tests are generated (architecture.md §4.3 "HSI"; EC04; EI13).
- One RTL component is offered as a pinned simulation or synthesis fixture for the ebuild silicon adapter (EB:B17).
- Domain-owned schemas are the validation source of truth (ADR-203; EFPGA-006 "later adopt full schema tooling").

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| epu generation counts copied into data and tests instead of a pinned reference | [`releases/compatibility/epu-targets.json`](../../releases/compatibility/epu-targets.json), [`tests/test_starter.py`](../../tests/test_starter.py) `test_epu_roadmap`, `integrations/epu/gen1/README.md` to `gen4/README.md` | EI21 |
| Profile JSON Schema is not the validation source; field rules exist twice | [`configs/schema/profile.schema.json`](../../configs/schema/profile.schema.json), [`tools/cli/efpga.py`](../../tools/cli/efpga.py) `validate_profile` | Local decision EFPGA-006 ("later adopt full schema tooling"); repository-internal format, no EC contract |
| No machine-readable register description or generated bindings (EC04 producer share) | [`specs/registers/README.md`](../../specs/registers/README.md) "not implemented" | EI13 |
| No owners named for any component | No CODEOWNERS file in the repository | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (OD-7) |
