# Local packaging validation

Python CLI and test suite executed successfully in the packaging environment. The standalone demo generated and decoded a packet. No Icarus Verilog or Verilator was installed, so RTL simulation was not run. No synthesis, hardware, integration, security or physical signoff tests were performed.

```text
$ /opt/pyvenv/bin/python3 tools/cli/efpga.py validate
Validated 12 proposed profiles
Exit: 0

$ /opt/pyvenv/bin/python3 -m unittest discover -s tests -v
test_bad_flags (test_starter.PacketTests.test_bad_flags) ... ok
test_bad_range (test_starter.PacketTests.test_bad_range) ... ok
test_corruption (test_starter.PacketTests.test_corruption) ... ok
test_parity (test_starter.PacketTests.test_parity) ... ok
test_roundtrip (test_starter.PacketTests.test_roundtrip) ... ok
test_truncated (test_starter.PacketTests.test_truncated) ... ok
test_all_profiles (test_starter.ProfileTests.test_all_profiles) ... ok
test_boolean_not_integer (test_starter.ProfileTests.test_boolean_not_integer) ... ok
test_epu_roadmap (test_starter.ProfileTests.test_epu_roadmap) ... ok
test_lut_count (test_starter.ProfileTests.test_lut_count) ... ok
test_target_list (test_starter.ProfileTests.test_target_list) ... ok
test_unknown_field (test_starter.ProfileTests.test_unknown_field) ... ok
test_wrong_id (test_starter.ProfileTests.test_wrong_id) ... ok

----------------------------------------------------------------------
Ran 13 tests in 0.002s

OK
Exit: 0

$ sh examples/standalone/run_demo.sh
Wrote demo packet: build/parity.demo
{
  "format": "EFPD-demo-v1",
  "lut": "0x6996",
  "registered": false,
  "crc32": "29b036d8",
  "authenticity": "not authenticated"
}
Exit: 0
```
