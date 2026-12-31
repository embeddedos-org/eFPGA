# Schema and validation

Profile schema v0.1 covers identity, geometry, routing, resource targets and research feature flags. A schema revision is independent of product generation. Derived reference LUT count must equal rows x columns x LUTs per tile; hard tile placement is not yet modeled. The starter validator performs explicit checks in Python. Reject unknown fields and invalid or duplicate IDs. A production generator must also enforce technology, topology and tool limits.

## Schema file and validator

[`profile.schema.json`](profile.schema.json) (JSON Schema 2020-12) is documentation for editors and external tools. `tools/cli/efpga.py validate` does not read it: the rules are written out in `validate_profile` and `validate_catalog`. Change both together, and update this page.

Profile files end in `.yaml` but must be plain JSON (ADR 006). They are parsed with Python's `json` module, so YAML comments or unquoted strings fail validation.

## Rules only the validator enforces

A profile can pass the JSON schema and still be rejected by `efpga.py validate`:

| Rule | Schema allows |
| --- | --- |
| `product_id` equals `eFPGA-G<generation>-<family>` | Any ID matching `^eFPGA-G[1-4]-[SML]$`, even if it disagrees with `generation` or `family` |
| `fabric.lut_inputs` is exactly 4 | Any integer of 1 or more |
| `fabric.reference_lut_count` equals `rows * columns * luts_per_tile` | Any integer of 1 or more |
| Integer fields are JSON integers; `8.0` and `true` are rejected | `8.0` (JSON Schema 2020-12 treats a zero-fraction number as an integer) |
| `research_targets` entries are non-empty strings | Empty strings |

## Catalog rules

`configs/catalog.json` has no schema file. The validator requires:

- top-level fields `schema_version` (`"0.1"`) and `profiles`, and no others;
- each entry has exactly `id`, `path` and `status`, with status `proposed`;
- exactly the 12 IDs `eFPGA-G1-S` to `eFPGA-G4-L`, each once;
- each ID at its fixed path: `S` in `configs/small/`, `M` in `configs/medium/`, `L` in `configs/large/`, file `gen<N>.yaml`;
- the `product_id` inside each file matches its catalog `id`.

Validation stops at the first error and reports it as `error: <reason>` with exit code 1.

## Not checked by either

These are accepted today. Do not rely on them being rejected:

- an empty `research_targets` or `host_interfaces_target` list;
- duplicate values in `routing.segment_lengths_target`;
- any upper bound on grid size, tracks, segment length or BRAM/DSP counts.
