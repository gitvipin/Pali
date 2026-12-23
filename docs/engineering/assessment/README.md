# Pali — Independent Current State Assessment

> **2026-12-22 — Historical baseline.** This assessment records the earlier
> checkout and observations. Subsequent release-infrastructure work changed
> packaging, test discovery, and CI; see the [installation guide](../../getting-started/installation.md)
> and [contributing guide](../../getting-started/contributing.md) for the
> current release workflow. The original findings are preserved below.
> See [Pali 2.0 migration](../../MIGRATION_2.0.md#assessment-disposition)
> and [Known Issues](../../KNOWN_ISSUES.md) for current disposition.


**Draft — Awaiting Human Review**

This is the as-is engineering baseline for Pali, a Python application foundation library. It covers logging, configuration, service-related lifecycle code, experimentation, relevant reusable components, and test evidence. It describes actual behavior and uncertainty, not desired features.

| Baseline item | Value |
| --- | --- |
| Repository | Pali (`gitvipin/Pali`) |
| Exact source revision assessed | `14a73b7fbc2c47a9fe32318bc0b013e22ac78e2d` |
| Assessment branch | `docs/current-state-assessment` |
| Branch and commit used to create it | `docs/common-infrastructure-requirements` at `14a73b7fbc2c47a9fe32318bc0b013e22ac78e2d` |
| Package version | 1.1.0 (`pali/__init__.py:4`, setuptools metadata, local wheel build) |
| Release comparison | Tag `v1.1.0` at `6946295a696a7e5ecb4809259d9a916d0a73fd27`; no tracked differences outside the excluded requirements directory at baseline |

## Method and evidence conventions

Repository identity and worktrees were checked first. No tracked local modifications were present; pre-existing build/cache outputs were excluded from the evidence and left untouched. Assessed tracked package modules, public interfaces and call paths, documentation, examples, release notes and existing tests. Cross-checked documentation against source, ran all three unittest groups in isolated processes, built an isolated wheel from tracked source for import checks, and used focused probes against synthetic data. Did not read or use the requirements specification's contents.

Repository-relative source paths and line spans refer to the exact revision above unless otherwise noted; test evidence names files/symbols, and guide links identify relevant sections. Evidence types: implementation (source), documentary claims (docs/docstrings/metadata), existing tests (test code and run results), controlled observations (probe), and interpretation (inference or unknown). A passing test establishes its assertions in the observed run, not all behavior of the surrounding interface.

| Verification status | Meaning |
| --- | --- |
| Runtime verified | Directly observed through controlled execution |
| Test verified | Exercised and asserted by an existing test executed successfully |
| Source confirmed | Established by inspection; the specific behavior was not executed |
| Documented only | Claimed in documentation without implementation or execution evidence |
| Inferred | Evidence suggests the behavior but does not establish it conclusively |
| Unverified | Evidence insufficient to determine behavior |
| Contradicted | Evidence conflicts with a documented or expected existing behavior |

Multiple labels can apply to different paths in one capability; the inventory gives one headline label for counting. Capability identifiers use sequential three-digit suffixes within AS-LOG, AS-CFG, AS-SVC, AS-EXP, AS-COM and AS-OTH. FND identifiers number observations independently, not by severity or implementation priority. Keep issued IDs stable. Finding confidence describes evidence strength.

| Severity | Meaning |
| --- | --- |
| Critical | Evidence of serious data loss, security compromise, unsafe process control or comparable consequences |
| High | Material correctness, reliability or operational concern under credible conditions |
| Medium | Meaningful limitation affecting particular uses or maintainability |
| Low | Minor, limited practical impact |
| Informational | Context, observation or positive characteristic |

## Document index

- [Current architecture](CURRENT_ARCHITECTURE.md) — modules, public facade, dependency and state model, packaging.
- [Capability inventory](CAPABILITY_INVENTORY.md) — all 21 capability records and headline verification statuses.
- [Logging](LOGGING.md), [configuration](CONFIGURATION.md), [service lifecycle](SERVICE_LIFECYCLE.md), [experimentation](EXPERIMENTATION.md) — behavior, sources, test evidence and boundaries.
- [Cross-cutting](CROSS_CUTTING.md) — shared concerns, task/pipeline/buffer and executor infrastructure.
- [Test coverage](TEST_COVERAGE.md) — commands, evidence limits and controlled observations.
- [Findings](FINDINGS.md) — 18 traceable findings, including strengths and suspected risks.

## Summary and limitations

Pali provides a standard-logging facade, typed INI access and parameter registry, thread/work queue orchestration, synchronous task hooks, serial pipeline stages and concurrent assemblies, a bounded producer/consumer utility, and per-parameter variant cycling. It does not appear to supervise detached services or manage end-to-end experiments. The intended subprocess wrapper is impaired before launch. Major findings include non-joining worker shutdown, silent Task failure, false completion counts, configuration section and fallback surprises, and alias collisions. Strengths include small stdlib-backed abstractions, familiar data formats, and executable examples for useful normal paths.

Verification is limited to CPython 3.10.12/Linux with synthetic workloads. No real external integrations, signals or process kills, cross-process coordination, prolonged load, credentials, platform matrix, or quantitative coverage/benchmark claims. Runtime observations do not establish guarantees about other workloads or consumers. No release, deployment, source fixes or tests were changed.

**Separation of artifacts:** requirements independently state desired application capabilities; this assessment records existing Pali behavior; a later, separate gap analysis may compare approved requirements and reviewed assessment; technical design is a different artifact that would decide how to change the system. No requirements mapping, gap analysis, implementation plan or redesign is included here.
