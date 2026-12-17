# Master architecture — eFPGA v0.1 design proposal

## 1. Scope and non-goals

Deliver reusable programmable logic IP, not an EPU processor or a replacement for vendor FPGA tools. Support standalone research, embedded SoC integration, FPGA-on-FPGA emulation, virtual platforms, and eventually chiplets. The initial target is a small synchronous static fabric; partial reconfiguration, cache-coherent DMA and hardened security are separate future research gates.

## 2. Layer decomposition

| Layer | Owner | Key deliverable |
| --- | --- | --- |
| Specification | specs/ | versioned contracts, stable resource IDs |
| Fabric architecture | configs/, rtl/ | parameterized logic tiles, switch/connection boxes, hard blocks |
| Architecture generator | tools/fabric-generator/ | deterministic RTL and machine-readable resource graph |
| User compilation | tools/ | mapped netlist, packed/placed/routed design, bitstream |
| Configuration | rtl/configuration/, software/ | controller, isolation, status, policy |
| Host interface | rtl/interconnect/, integrations/ | register, stream, interrupt and optional DMA adapters |
| Physical realization | platforms/, physical-design/ | PDK-specific wrappers, timing and signoff views |
| Validation | sim/, verification/, benchmarks/ | evidence and regression results |

## 3. Logical fabric

Use a 2D array of tiles. A baseline tile contains four LUT4 cells with optional registered outputs, local selection muxes and configurable input/output connectivity. A LUT is a 16-bit truth table indexed by a four-bit input. A flip-flop supplies state. Switch boxes select routing tracks; connection boxes join tracks to tile pins. Use directional, statically selected routes; prohibit unintended multiple drivers and combinational cycles. Define track count and segment lengths in profile metadata. Hard memory and DSP tiles may replace logic sites or sit on dedicated edges; the exact floorplan requires a generator decision and measured routing results.

Generate a stable resource graph and assign configuration bit locations deterministically. Treat the graph, bit mapping, fabric identity and architecture schema version as one release contract. Do not assume user bitstreams are interchangeable across fabric size, architecture revision, physical process or vendor.

## 4. Control and data plane

A small host-side control bridge owns capability discovery, staging, commit/abort and status. Data plane connects fabric endpoints to GPIO, streaming or a bus adapter. Use explicit clock/reset domains and CDC bridges. Host adapters may use AXI4-Lite, APB or Wishbone; high-bandwidth streaming and DMA are optional, not necessary for the first slice. SoC owns system address decoding, IOMMU and access policy; eFPGA owns its local bounds and fabric isolation contract.

## 5. Reconfiguration lifecycle

RESET -> ISOLATED -> STAGED -> VERIFIED -> APPLYING -> READY; a failure returns to ISOLATED or a recoverable known-good configuration. In v0.1 only a local demo truth table can be loaded; all authentication and isolation features are proposed. Production requires secure boot trust roots, signed manifests, compatible fabric IDs, version/revocation policies, quiescing transactions, atomic or fail-closed application, timeouts and recovery. Runtime partial reconfiguration is deferred until partition interfaces and verification are defined.

## 6. Two toolchains

Manufacturing: profile -> architecture graph + RTL -> synthesis -> floorplan/placement/CTS/routing -> signoff -> physical delivery. User programming: HDL -> synthesis -> mapping -> pack -> place -> route -> timing -> bitstream -> verify/load. The toolchains share architecture identity but produce distinct artifacts. Physical GDS is not a user bitstream. The user compiler must enforce routing and configuration legality, not merely emit bytes.

## 7. Integration and independence

EPU consumes an exact released IP package plus interface version, profile ID and hash. EoS uses host driver interfaces and exposes discovery and lifecycle services; eBoot selects authorized boot configuration; eAI consumes accelerator capabilities rather than owning the fabric. EoSim consumes behavioral models. EoStudio consumes tool APIs. The ePhysicalAI-PCB-Hardware-Designs project owns board designs. Third-party hosts need only the same published contracts, not EPU or EoS.

## 8. Physical and verification boundaries

FPGA emulation checks functional behavior but cannot establish ASIC area, frequency or power. ASIC tapeout requires authorized PDK, macros, constraints, STA, DRC/LVS, power/IR/EM, DFT, package and post-silicon plans. Report PPA only with design version, process, voltage/temperature corners, constraints, tool versions, and measured vs estimated labels. No claims of safety certification or radiation tolerance.

## 9. First deliverable

The included reference demo implements one LUT4 with an optional registered output and config load, plus a separate host packet format. It has no programmable inter-tile routing, DMA, host bus, security controller or production bitstream loader. Build the verified minimal mesh only after the LUT demo and specification review. Large profiles remain exploration targets until routability and physical viability are established.
