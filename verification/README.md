# Verification master plan

Track requirements with IDs and link tests/results. Current executable evidence covers Python profile validation, the demo packet format, and the LUT4 demo tile testbench, which the `rtl` job in `.github/workflows/ci.yml` runs under Icarus Verilog (`make rtl-test` locally). Before a release, run lint, elaboration, simulation, formal properties, coverage review and host/physical gates applicable to scope. No full-fabric verification claim.
