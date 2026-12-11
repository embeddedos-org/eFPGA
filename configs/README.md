# Configuration catalog

The 12 proposed profiles are listed in `catalog.json`; files are JSON-compatible YAML so the standard-library starter validator can parse them. `schema/profile.schema.json` documents the contract. The CLI checks the schema subset, identity, catalog coverage and arithmetic; it is not a general JSON Schema validator. Profiles specify targets, not fabricated devices or supported capability flags. `custom/` is reserved for reviewed user profiles and generator experimentation.
