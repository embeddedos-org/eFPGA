# Research and release roadmap (proposed)

| Milestone | Deliverable | Exit evidence |
|---|---|---|
| v0.1 | Architecture, profile schema, LUT demo | Profile tests; reviewed ADRs; license decision |
| v0.2 | Logic tile and routing primitives | RTL simulation and mux/routing tests |
| v0.3 | Fabric generator and small mesh | Deterministic build; connection graph and fabric regression |
| v0.4 | User-design compiler and bitstream | Round-trip compile/program/compare; invalid input handling |
| v0.5 | Commercial FPGA emulation | Named board, constraints, measured timing and lab results |
| v0.6 | Memory and DSP tiles | Golden models and boundary tests |
| v0.7 | Secure configuration and runtime | Threat model, authenticated update and recovery tests |
| v0.8 | EPU/EoS/EoSim integration | Pinned dependency, interface conformance and system tests |
| v0.9 | ASIC implementation research | PDK authorization, timing/area/power estimates, DFT plan |
| v1.0 | First reviewed IP release | Published scope, reproducibility and evidence; no implied silicon |
| Later | Partial reconfiguration, multi-fabric, chiplets | Independent security, performance, packaging and signoff gates |

Research generations are distinct from source release versions and physical silicon revisions. Start with a minimal static fabric; validate measured performance before expanding. Do not promise all 12 profiles at the first release.
