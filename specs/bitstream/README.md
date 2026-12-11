# Bitstream formats

The [demo format](demo-format.md) is a 12-byte educational LUT packet supported by the Python tool, not a silicon bitstream. A separate production format must carry magic, format revision, fabric/graph identity, region ID if applicable, length, payload digest, signed metadata, algorithm/key identifiers and anti-rollback policy. Define canonical encoding and parser limits before implementation. Verification and authorization must precede configuration. Do not reuse the demo magic for production images.
