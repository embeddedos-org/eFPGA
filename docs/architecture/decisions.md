# Proposed architecture decision record

| ADR | Decision | Alternatives / rationale | Status |
| --- | --- | --- | --- |
| 001 | Separate eFPGA from EPU | Avoid RTL duplication, enable third-party SoC use | Proposed from conversation |
| 002 | S/M/L profiles, four generations | One generator rather than 12 RTL forks | Proposed |
| 003 | LUT4 baseline | Simpler truth table and reference tool flow; evaluate LUT6 later | Draft |
| 004 | Static configuration first | Partial reconfiguration introduces isolation and atomicity complexity | Draft |
| 005 | Stable graph and bit mapping | Compiler and hardware require identical resource identity | Draft |
| 006 | JSON-compatible YAML profiles | Standard-library validation; later adopt full schema tooling | Draft |
| 007 | Pin exact integration releases | Minimum version alone is not reproducible | Draft |
| 008 | Separate demo and production packet formats | CRC demo is not an authenticated loader | Draft |
| 009 | License approval before public distribution | Avoid unapproved IP grants or dependency violations | Pending owner review |
