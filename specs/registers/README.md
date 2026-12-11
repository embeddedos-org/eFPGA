# Proposed 32-bit host register map (not implemented)

Offsets are relative to a host-assigned base. Little-endian; aligned words; reserved bits read zero. Enforce access policy at the adapter. No fixed global system address.

| Offset | Register | Access | Intended meaning |
|---|---|---|---|
| 0x00 | ID | RO | Project-defined IP identity |
| 0x04 | ABI_REV | RO | Interface revision |
| 0x08 | CAPS | RO | Implemented capabilities, not target flags |
| 0x0C | STATUS | RO | Busy, ready, isolated, error |
| 0x10 | CONTROL | WO | Start, commit, abort, isolate commands |
| 0x14 | ERROR | RO | Sticky failure reason |
| 0x18 | CFG_LENGTH | RW | Bounded staged byte count |
| 0x1C | CFG_DATA | WO | Staging FIFO/window |
| 0x20 | IRQ_STATUS | W1C | Pending interrupt causes |
| 0x24 | IRQ_MASK | RW | Enabled causes |
| 0x28 | FABRIC_ID_LO | RO | Identity low word or discovery handle |
| 0x2C | FABRIC_ID_HI | RO | Identity high word or discovery handle |

Exact bit encodings, reset values, reserved accesses, error enumeration and identity extension are implementation-review tasks. A full production identity digest belongs in the signed manifest; a short discovery ID is not a cryptographic proof.
