# eFPGA: Error handling

- Status: Proposed
- Last verified against: master at 6bcd116
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Error model and codes

Python tool ([`tools/cli/efpga.py`](../../tools/cli/efpga.py)):

| Condition | Mechanism | Result |
| --- | --- | --- |
| Any failed rule in profile or catalog validation (wrong field set, wrong type, LUT count mismatch, unknown or duplicate ID, path or status mismatch, unknown host interface, missing profile) | `require()` raises `ValueError` with a message naming the rule | `main` prints `error: <message>` to stderr and returns 1 |
| Malformed JSON in a catalog or profile file | `json.loads` raises `JSONDecodeError`, a `ValueError` subclass | Same: stderr message, exit 1 |
| Demo packet: wrong length, magic or version, unknown flags, CRC mismatch | `unpack_demo` raises `ValueError` | Same: stderr message, exit 1 |
| `pack` with an integer outside 0 to 0xFFFF | `pack_demo` raises `ValueError` | Same: stderr message, exit 1 |
| `pack` with a `--lut` value that is not an integer literal | `argparse` type conversion | Usage message, exit 2 (observed locally at 6bcd116) |
| File not found or not writable | `OSError` | Same: stderr message, exit 1 |
| Bad command-line usage | `argparse` | Usage message, exit 2 |
| Success | | Exit 0 |

The first failed rule stops validation; there is no list of all errors. Error messages are short strings (for example `LUT count mismatch`, `CRC mismatch`).

RTL testbench ([`verification/unit/tb_demo_tile.sv`](../../verification/unit/tb_demo_tile.sv)): each check calls `$fatal(1, "<reason>")` on mismatch (reset, parity at index, config clears q, registered capture, hold, second capture, second reset). Success prints `PASS: LUT4 demo tile` and calls `$finish`.

RTL design ([`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv)): there is no error output. Reset has priority over configuration, and configuration clears the registered output.

## Timeouts and retries

No timeouts or retries exist anywhere: the Python tool makes local file reads and writes only, the testbench has no watchdog, and [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) sets no `timeout-minutes` and so uses the GitHub default. The draft configuration specification asks for a defined timeout behaviour in the future controller ([`specs/configuration/README.md`](../../specs/configuration/README.md): "Define reset priority, busy semantics, timeout, transaction drain and recovery").

## Pass, fail and not run (ADR-208)

| Check | Pass | Fail | Not run |
| --- | --- | --- | --- |
| `efpga.py validate` | Exit 0 and "Validated 12 proposed profiles" | Exit 1 | Step not executed |
| Python tests | `unittest` reports OK for 13 tests | Any failure or error | Step not executed |
| RTL testbench | `PASS: LUT4 demo tile` printed and simulation finishes | `$fatal` or compile error | Simulator missing, or step not in the run. This is the current CI state, and ADR-208 decision 3 says it is never a pass |
| Planned checks in [`verification/requirements.csv`](../../verification/requirements.csv) (F-01, C-01, I-01, D-01) | None defined | None defined | Status `planned` |

ADR-208: an unexpected timeout, missing tool, skip, stub or incomplete run is never a pass. The repository already follows this in its records: [`verification/requirements.csv`](../../verification/requirements.csv) marks R-01 `not-executed-here` rather than passed, and [`releases/manifests/v0.1.0-draft.json`](../../releases/manifests/v0.1.0-draft.json) lists RTL simulation under `unvalidated_scope`.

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
- RTL demo: reset (`rst_n` low) returns the tile to an all-zero truth table and combinational mode ([`rtl/tiles/efpga_demo_tile.sv`](../../rtl/tiles/efpga_demo_tile.sv)).
- Target controller: errors return to an isolated state and report a reason; recovery to a known-good configuration ([`specs/configuration/README.md`](../../specs/configuration/README.md), [master-design.md](master-design.md) §5, `configuration` diagram in [diagrams/README.md](diagrams/README.md)). Not implemented ([`rtl/configuration/README.md`](../../rtl/configuration/README.md): "planned").

## Logging

The tool writes results to stdout and errors to stderr; there is no log file or log level. The testbench prints only on failure (`$fatal` message) or success. CI keeps the GitHub Actions log. [`sim/README.md`](../../sim/README.md) asks future simulations to record seed, inputs, tool version and waveforms on failure.

## Current state

Errors are simple and fail fast: one exception type, exit code 1, one message. The RTL check is a self-checking testbench that is not run in CI, so its result is "not run" in every CI run today.

## Target state (v10.2.1)

- RTL simulation in CI reports pass, fail or not run explicitly, with tool version and completeness (ADR-208 decisions 2 and 3; EI13).
- The future configuration controller defines error codes (the draft register map reserves `STATUS` and a sticky `ERROR` register in [`specs/registers/README.md`](../../specs/registers/README.md)), timeouts and fail-closed recovery before any host integration (EFPGA-004; [`specs/configuration/README.md`](../../specs/configuration/README.md)).
- Error semantics of host adapters preserve bus error responses ([`specs/interfaces/README.md`](../../specs/interfaces/README.md)) and become part of the EC04 interface ("errata" and "errors" are in the EC04 minimum semantics).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| RTL testbench result is "not run" in every CI run | [`.github/workflows/validate.yml`](../../.github/workflows/validate.yml) | EI13 |
| No typed result record (status, completeness, tool version) for any check | CI log only; [`verification/validation-report.md`](../../verification/validation-report.md) is a manual record | [eFPGA#4](https://github.com/embeddedos-org/eFPGA/issues/4) |
| Error and status semantics of the host interface exist only as a draft prose table | [`specs/registers/README.md`](../../specs/registers/README.md) | EI13 |
