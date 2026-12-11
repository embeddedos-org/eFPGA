# Fabric contract draft

Each LUT4 accepts `a[3:0]`; output `truth_table[a]`. Input `a=0` selects bit 0. A tile contains four baseline logic cells (planned), optional local routing and output FFs. A stable resource ID has tile coordinate, resource kind and index. Generator must emit a unique ID and bit owner for every configurable element. User output must not be considered valid until host configuration is accepted. The demo tile has one LUT4 and no inter-tile connections. Memory and DSP resources require independent latency, arithmetic-width and initialization contracts before integration.
