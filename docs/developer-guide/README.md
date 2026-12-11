# Developer guide

Run `make test` or use the README Python commands. Edit a profile only with corresponding schema and validation changes; add RTL under the appropriate subsystem rather than a product-specific fork. Review `specs/` before implementing. Generated output belongs under ignored `build/`; use reproducible manifests for release candidates. For a new platform, document device, toolchain, constraints, clock/reset and test status. For diagrams, edit DOT source and regenerate with Graphviz. Do not mark research targets supported until acceptance evidence exists.
