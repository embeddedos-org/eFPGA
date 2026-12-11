# EPU generation compatibility — proposed

| EPU generation | Core | Pro | Max | Recommended eFPGA choices |
|---|---:|---:|---:|---|
| Gen 1 | 32 | 128 | 256 | S / M |
| Gen 2 | 64 | 256 | 384 | S / M / L |
| Gen 3 | 128 | 512 | 768 | M / L |
| Gen 4 | 256 | 1024 | 1536 | M / L / multiple fabrics |

Counts are the user-specified proposed EPU core configurations, not measured silicon specifications. eFPGA LUTs are not processor cores and must not be added to these counts. The mapping is a priority roadmap, not an architectural prohibition. eFPGA generation numbers need not match EPU generation numbers. Exact cross-version compatibility must be recorded after interface and resource tests.

## Ownership and release contract

EPU owns its processor, SoC glue and NoC. eFPGA owns portable fabric and programming contract. Host-specific wrappers are adapters, not copied fabric RTL. Pin eFPGA release, source commit, artifact digest, fabric ID and interface revision. Verify configuration and release integrity before building; run host adapter conformance and system regression. See `integrations/epu/dependency.example.yaml`.
