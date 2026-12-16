# eFPGA: Error handling

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

### Python tool

[`tools/cli/efpga.py`](../../tools/cli/efpga.py) has one error type. Every rule goes through `require(ok, msg)`, which raises `ValueError(msg)`; the helpers `keys`, `integer` and `unique_strings` build their messages from a field name. `main` catches `ValueError`, `OSError` and `TypeError`, prints `error: <message>` to stderr and returns 1. `argparse` usage errors exit 2. Success exits 0.

| Origin | Message (exact text) | Trigger |
| --- | --- | --- |
| `keys` | `profile: invalid or missing fields`, `fabric: ...`, `routing: ...`, `resources: ...`, `catalog: ...`, `catalog entry: invalid or missing fields` | Object is not a dict or its key set differs from the expected set |
| `integer` | `generation: expected integer >= 1`, `<fabric field>: expected integer >= 1`, `tracks: expected integer >= 1`, `segment length: expected integer >= 1`, `<resource field>: expected integer >= 0`, `LUT: expected integer >= 0` | Value is not exactly `int` (booleans are rejected) or below the minimum |
| `unique_strings` | `research targets: expected list of strings`, `host interfaces: expected list of strings`, `<name>: duplicate entry` | Not a list of non-empty strings, or duplicates |
| `validate_profile` | `schema/status mismatch`, `invalid generation/family`, `product ID mismatch`, `only LUT4 reference architecture defined`, `LUT count mismatch`, `unsupported routing topology`, `missing segments`, `unknown host interface`, `missing note` | Rule-specific checks |
| `validate_catalog` | `invalid catalog`, `unknown or duplicate ID`, `catalog path/status mismatch`, `profile/catalog ID mismatch`, `catalog does not contain all 12 profiles` | Catalog rules |
| `json.loads` | Python `JSONDecodeError` text (a `ValueError` subclass) | Malformed catalog or profile |
| `pack_demo` | `LUT: expected integer >= 0`, `LUT must fit 16 bits`, `registered flag must be boolean` | Out-of-range or wrongly typed input |
| `unpack_demo` | `expected exactly 12 bytes`, `invalid demo magic/version`, `unknown flags`, `CRC mismatch` | Malformed packet |
| File access | Python `OSError` text | Missing or unwritable file |
| `argparse` | Usage message | Unknown sub-command, missing `--lut` or `--output`, or a `--lut` value that `int(v, 0)` cannot parse |

Validation stops at the first failed rule; there is no list of all errors. The tests assert on the exception type, not on message text ([`tests/test_starter.py`](../../tests/test_starter.py)).

### RTL testbench

[`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv) stops with `$fatal(1, ...)` on the first mismatch. Messages: `reset failed`, `parity failed at %0d`, `config must clear q`, `registered capture failed`, `registered hold failed`, `registered second capture failed`, `second reset failed`. Success prints `PASS: LUT4 demo tile` and calls `$finish`. A compile error in `iverilog` stops `make rtl-test` before `vvp` runs ([`Makefile`](../../Makefile)).

### RTL design

[`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv) has no error output. Reset has priority over configuration, and a configuration load clears the registered output `q`. Illegal states are excluded by construction: the truth table is 16 bits wide and indexed by a 4-bit input.

### Draft host interface

[`specs/registers/README.md`](../../specs/registers/README.md) reserves `STATUS` (busy, ready, isolated, error) and a sticky `ERROR` register, and leaves "error enumeration" to implementation review. [`specs/interfaces/README.md`](../../specs/interfaces/README.md) asks adapters to preserve bus error semantics and to handle IOMMU and access failures. None of this is implemented.

```mermaid
flowchart TD
  IN["CLI input or file"] --> PARSE{"argparse ok?"}
  PARSE -->|"no"| E2["usage message, exit 2"]
  PARSE -->|"yes"| RULES["require() checks in validate_* / pack_demo / unpack_demo"]
  RULES -->|"ValueError"| E1["stderr 'error: msg', exit 1"]
  RULES -->|"OSError or TypeError"| E1
  RULES -->|"all pass"| OK["stdout result, exit 0"]
```

## Timeouts and retries

No timeouts or retries exist anywhere: the Python tool makes local file reads and writes only, the testbench has no watchdog, and [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) sets no `timeout-minutes`, so the GitHub default applies. The draft configuration specification asks for a defined timeout in the future controller ([`specs/configuration/README.md`](../../specs/configuration/README.md): "Define reset priority, busy semantics, timeout, transaction drain and recovery"), and [`software/firmware/README.md`](../../software/firmware/README.md) plans interrupt and timeout handling.

## Pass, fail and not run (ADR-208)

| Check | Pass | Fail | Not run |
| --- | --- | --- | --- |
| `efpga.py validate` | Exit 0 and "Validated 12 proposed profiles" | Exit 1 | Step not executed |
| Python tests | `unittest` reports OK for 13 tests | Any failure or error | Step not executed |
| Demo script | Both commands exit 0 (`set -eu`) | Non-zero exit | Not in CI: not run in every CI run |
| RTL testbench | `PASS: LUT4 demo tile` printed and simulation finishes | `$fatal` or compile error | Simulator missing, or step not in the run. This is the current CI state, and ADR-208 decision 3 says it is never a pass |
| Planned checks F-01, C-01, I-01, D-01 in [`verification/requirements.csv`](../../verification/requirements.csv) | None defined | None defined | Status `planned` |

The repository already follows ADR-208 decision 3 in its records: [`verification/requirements.csv`](../../verification/requirements.csv) marks R-01 `not-executed-here` rather than passed, [`verification/validation-report.md`](../../verification/validation-report.md) states "RTL simulation was not run", and [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) lists RTL simulation under `unvalidated_scope`.

```mermaid
flowchart TD
  START["Check requested"] --> TOOL{"Tool present?"}
  TOOL -->|"no"| NR["NOT RUN (never pass, ADR-208)"]
  TOOL -->|"yes"| RUN["Execute"]
  RUN --> DONE{"Completed?"}
  DONE -->|"no: timeout or crash"| NR2["FAIL or NOT RUN, never pass"]
  DONE -->|"yes"| RES{"Exit 0 and expected output?"}
  RES -->|"yes"| PASS["PASS"]
  RES -->|"no"| FAIL["FAIL: stderr message, exit 1, or fatal stop"]
```

## Recovery and rollback

- Tool: `validate` and `inspect` only read files; `pack` builds the packet in memory and writes the output file only after all checks pass. There is nothing to roll back.
- RTL demo: reset (`rst_n` low on a clock edge) returns the tile to an all-zero truth table and combinational mode ([`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv)).
- Target controller: errors return to an isolated state and report a reason, with recovery to a known-good configuration ([`specs/configuration/README.md`](../../specs/configuration/README.md), [master-design.md](master-design.md) §5, `configuration` diagram in [diagrams/README.md](diagrams/README.md)). Not implemented ([`rtl/configuration/README.md`](../../rtl/configuration/README.md)). The lifecycle matches the baseline update state machine ([`baseline/diagrams/05-update.mmd`](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/diagrams/05-update.mmd): `Trial` to `Recovery` to `AuthorizedPrevious`). Register entry L07 adds "preserve conventional fallback".

## Logging

The tool writes results to stdout and errors to stderr; there is no log file or log level. The testbench prints only on failure (`$fatal` message) or success. CI keeps the GitHub Actions log. [`sim/README.md`](../../sim/README.md) asks future simulations to record seed, inputs, tool version and waveforms on failure, and [`verification/regression/README.md`](../../verification/regression/README.md) asks to archive failure artifacts.

## Current state

Errors are simple and fail fast: one exception type raised through `require`, three exception classes caught in `main`, exit code 1, one message. The RTL check is a self-checking testbench that is not run in CI, so its result is "not run" in every CI run today.

## Target state (v10.2.1)

- RTL simulation in CI reports pass, fail or not run explicitly, with tool version and completeness (ADR-208 decisions 2 and 3; EI13; EI28).
- The future configuration controller defines error codes for the sticky `ERROR` register, timeouts and fail-closed recovery before any host integration (EFPGA-004; [`specs/configuration/README.md`](../../specs/configuration/README.md)). Host-visible codes use the namespaced status and error contract EC17 ("Stable namespaced codes, unknown-code handling, retryability, side effects").
- Error semantics of host adapters preserve bus error responses ([`specs/interfaces/README.md`](../../specs/interfaces/README.md)) and become part of the EC04 interface, whose minimum semantics include errata.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL testbench result is "not run" in every CI run | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | EI13 |
| No typed result record (status, completeness, tool version) for any check | CI log only; [`verification/validation-report.md`](../../verification/validation-report.md) is a manual record | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) (EI28) |
| Error and status semantics of the host interface exist only as a draft prose table without an error enumeration | [`specs/registers/README.md`](../../specs/registers/README.md) | EI13 |
