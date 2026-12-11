# Configuration design notes

A fabric profile describes static resource and routing choices. A user bitstream chooses functions and routes for that exact fabric. Firmware is executable software, not fabric configuration. AI weights are numeric model data, not routing configuration. Keep separate artifact types and release identities. The demo packet described in `specs/bitstream/demo-format.md` is only a LUT truth-table record. Production update protocol remains unimplemented.
