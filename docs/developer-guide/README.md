# Developer guide

Run `make test` or use the README Python commands. Edit a profile only with corresponding schema and validation changes; add RTL under the appropriate subsystem rather than a product-specific fork. Review `specs/` before implementing. Generated output belongs under ignored `build/`; use reproducible manifests for release candidates. For a new platform, document device, toolchain, constraints, clock/reset and test status. For diagrams, edit DOT source and regenerate with Graphviz. Do not mark research targets supported until acceptance evidence exists.

## Local checks

Requirements: Python 3.9+ (standard library only). For the RTL check, Icarus Verilog with `-g2012` support. Run from the repository root.

| Command | What it runs | Expected result |
| --- | --- | --- |
| `make validate` | `tools/cli/efpga.py validate` | `Validated 12 proposed profiles` |
| `make test` | `make validate`, then the Python unit tests in `tests/` | `OK` |
| `make rtl-test` | Builds `verification/unit/tb_demo_tile.sv` with the LUT4 primitive and demo tile into `build/tb` and runs it | `PASS: LUT4 demo tile` |
| `sh examples/standalone/run_demo.sh` | Packs and inspects the parity packet in `build/parity.demo` | JSON with `"lut": "0x6996"` |

`build/` is ignored by git. CLI options and exit codes: [tools/cli/README.md](../../tools/cli/README.md).

## Changing a profile

1. Edit `configs/<small|medium|large>/gen<N>.yaml`. The file must stay plain JSON.
2. If you add, remove or rename a field, or change a limit, update all three together: `configs/schema/profile.schema.json`, `validate_profile` in `tools/cli/efpga.py`, and [configs/schema/README.md](../../configs/schema/README.md). The validator does not read the schema file, so they drift apart unless you change both.
3. Add a test in `tests/test_starter.py` that shows the new rule rejecting a bad profile.
4. If a contract changes, record an ADR in [docs/architecture/decisions.md](../architecture/decisions.md).
5. Run `make test`.

Adding a family or generation also means changing `efpga.py` (`FOLDERS`, the family and `generation <= 4` checks in `validate_profile`, and the `range(1,5)` in `validate_catalog`), the `family` enum and `product_id` pattern in the schema, `configs/catalog.json`, and the profile count asserted in `test_all_profiles`.

## Continuous integration

`.github/workflows/ci.yml` has four jobs:

- `workflow-guard` runs on every push and pull request.
- `python` runs `efpga.py validate` and the unit tests.
- `rtl` installs Icarus Verilog and runs the testbench. It fails unless the output contains `PASS: LUT4 demo tile`.
- `approval` gates `python` and `rtl` on pull requests.

On pushes to `master` and on tags, `python` and `rtl` run straight away. On a pull request they wait for an approving review. Until then, only `workflow-guard` runs. Run the local checks above before asking for review. Do not add workflow files: see [CONTRIBUTING.md](../../CONTRIBUTING.md).
