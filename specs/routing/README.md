# Routing contract draft

Use directed resource graph nodes for pins, tracks and switch/connection muxes; edges are legal selectable paths. Each physical mux has one configuration owner; the compiler must prevent multiple competing drivers, illegal switch selections and unintended cycles. Start with nearest-neighbor length-1 segments, evaluate longer segments and channel widths using benchmark suites. Export deterministic node/edge IDs and configuration locations with a graph digest. Verify every emitted edge is present in the RTL connectivity model. Timing annotations are target-dependent.
