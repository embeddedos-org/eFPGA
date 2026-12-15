# Contributing (proposed process)

Discuss architecture changes in an issue; write an ADR when changing a contract or bitstream format. Submit focused pull requests with reproducible tests, updated specification and a clear maturity label. Do not commit generated large binaries, restricted PDK files, private keys or proprietary IP. Record source attribution, license and version for each dependency. Maintainers should review correctness, security, interoperability and licensing before merging. This is a proposed process; no contributor agreement is adopted by this package.

- Do not add GitHub Actions workflow files. This repository may only have the workflow files listed in governance/workflows.json in embeddedos-org/.github (ci.yml, pr-policy.yml, codeql.yml, scorecard.yml, scheduled.yml, release.yml, docs.yml). Add a job to one of those files; CI's workflow-guard job fails on any other file.
