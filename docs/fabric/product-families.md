# Product families and independent generations

| Family | Primary application | Illustrative G1 grid | Illustrative LUT4 count |
|---|---|---:|---:|
| eFPGA-S | Sensors, MCUs, IoT, peripherals | 8 x 8 | 256 |
| eFPGA-M | Edge, robotics, EPU, DSP | 32 x 32 | 4,096 |
| eFPGA-L | Infrastructure and advanced SoCs | 128 x 128 | 65,536 |

These are conceptual homogeneous-grid reference points, not delivered capacities or promised area/performance. Hard tiles and IO may change the actual physical resource count. M/L are not recommended initial synthesis targets. Previously discussed broader exploration ranges (S 256–4,096; M 4K–64K; L 64K–512K+) are not validated product specifications. Start with the tiny demo and a small mesh.

| Generation | Research theme |
|---|---|
| G1 | Static configurable logic, initial tool flow |
| G2 | Routing, embedded memory, DSP |
| G3 | Partitioned/partial reconfiguration and AI operators |
| G4 | Multi-fabric orchestration and chiplet research |

Each generation has S/M/L profiles. Features listed in the configuration files are research targets only; do not enable an unimplemented feature in a production image. All profiles share the same architecture contracts.
