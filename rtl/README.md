# RTL organization

Portable synthesizable SystemVerilog is the intended source of fabric behavior. Keep technology primitives behind adapters. The only implemented reference design is one LUT4 and optional registered output in `primitives/lut/` and `tiles/`. All other blocks below are planned. Review reset semantics, width bounds and clock-domain crossings before composing a fabric.
