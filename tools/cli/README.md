# Cli

`efpga.py` validates the 12 profile files and packs and inspects demo LUT packets. It does not synthesize, generate, route or program a fabric. It uses only the Python standard library (Python 3.9+). Run it from any directory: profile paths are resolved from the repository root, while `--output` and `inspect` paths are relative to the current directory.

```sh
python3 tools/cli/efpga.py --help
python3 tools/cli/efpga.py <command> --help
```

## Commands

### `validate`

Checks `configs/catalog.json` and every profile it lists. The rules are listed in [configs/schema/README.md](../../configs/schema/README.md). It stops at the first error.

```text
$ python3 tools/cli/efpga.py validate
Validated 12 proposed profiles
```

### `pack --lut VALUE [--registered] --output PATH`

Writes a 12-byte EFPD demo packet ([format](../../specs/bitstream/demo-format.md)).

| Option | Meaning |
| --- | --- |
| `--lut VALUE` | Required. LUT4 truth table, 0 to 0xffff. Python integer syntax is accepted: `27030`, `0x6996`, `0b0110100110010110`, `0o64626`. Bit `i` is the output for input index `i`. |
| `--registered` | Set flag bit 0: the tile output comes from the flip-flop instead of the combinational LUT. |
| `--output PATH` | Required. File to write. An existing file is overwritten without asking. The parent directory must already exist. |

```text
$ python3 tools/cli/efpga.py pack --lut 0xAAAA --registered --output build/r.demo
Wrote demo packet: build/r.demo
```

### `inspect PATH`

Decodes a demo packet and prints JSON. The packet is rejected unless it is exactly 12 bytes with magic `EFPD`, version 1, flags 0 or 1 and a matching CRC32.

```text
$ python3 tools/cli/efpga.py inspect build/r.demo
{
  "format": "EFPD-demo-v1",
  "lut": "0xaaaa",
  "registered": true,
  "crc32": "59ecb61a",
  "authenticity": "not authenticated"
}
```

`authenticity` is always `not authenticated`: the CRC detects accidental corruption only.

## Exit codes and errors

| Code | When | Output |
| --- | --- | --- |
| 0 | Success | Result on stdout |
| 1 | Invalid profile or catalog, out-of-range `--lut`, invalid packet, or a file that cannot be read or written | `error: <reason>` on stderr, for example `error: LUT must fit 16 bits` or `error: CRC mismatch` |
| 2 | Bad command line: missing command or option, or a `--lut` value that is not an integer | argparse usage message on stderr. A non-integer `--lut` is reported as `argument --lut: expected an integer such as 0x6996, got 'zz'` |

## Python use

The tests load the module by path, so no package install is needed:

```python
import importlib.util
spec = importlib.util.spec_from_file_location('efpga', 'tools/cli/efpga.py')
efpga = importlib.util.module_from_spec(spec); spec.loader.exec_module(efpga)
efpga.validate_catalog()        # sorted list of the 12 profile IDs; ValueError on failure
efpga.pack_demo(0x6996)         # 12-byte packet
efpga.unpack_demo(packet)       # dict as printed by inspect; ValueError on failure
```
