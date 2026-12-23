# Pali common application infrastructure requirements

**Status: Draft for human review.** No requirement, scope decision or implementation is approved by this specification. Only requirements documentation is part of this phase.

## Purpose and scope

Define reusable, application-independent infrastructure for Python CLI utilities, desktop and local web applications, backend and customer-facing services, workers, scheduled jobs, automation, data processing, reusable libraries and agentic AI applications. Consumers need not use all four components.

The specification is independent of Pali's current classes, public signatures, module structure, architecture and historical decisions, and of any one consumer's architecture. A requirement does not establish that Pali should implement it.

## Engineering principles

- Pali owns reusable application infrastructure; applications own their domain logic, policies, and workflows.
- Prefer the Python standard library over custom implementations. Avoid speculative abstractions and unnecessary infrastructure.
- Evolve shared capabilities based on real application requirements without unnecessarily delaying application releases.

## Document index and inventory

| Document | Source inventory | Essential | Useful | Later | Total |
| --- | --- | ---: | ---: | ---: | ---: |
| [Logging](LOGGING.md) | L01–L22 | 18 | 4 | 0 | 22 |
| [Configuration](CONFIGURATION.md) | C01–C27 | 19 | 8 | 0 | 27 |
| [Service lifecycle](SERVICE_LIFECYCLE.md) | S01–S25 | 20 | 3 | 2 | 25 |
| [Experimentation](EXPERIMENTATION.md) | A01–A26 | 18 | 7 | 1 | 26 |
| **Module subtotal** | | **75** | **22** | **3** | **100** |
| [Common requirements](COMMON_REQUIREMENTS.md#requirements) | §6.1–§6.9 | 9 | 0 | 0 | 9 |
| [Cross-module integration](COMMON_REQUIREMENTS.md#sr-com-010--configuration-to-logging) | §11.1–§11.6 | 2 | 4 | 0 | 6 |
| [Quality and traceability](COMMON_REQUIREMENTS.md#sr-com-016--acceptance-and-quality-coverage) | §12–§12.2 | 3 | 0 | 0 | 3 |
| **Additional subtotal** | | **14** | **4** | **0** | **18** |
| **Total** | | **89** | **26** | **3** | **118** |

[Open questions and proposed additions](OPEN_QUESTIONS.md) are separate from the inventory. Component documents also retain the supplied design boundaries and minimum acceptance coverage.

## Identifiers and priorities

- `SR-COM`: common, cross-module integration and quality requirements (001–009, 010–015 and 016–018 respectively).
- `SR-LOG`, `SR-CFG`, `SR-SVC`, `SR-EXP`: logging, configuration, service lifecycle and experimentation. The three-digit suffix preserves the source number (for example, L05 maps to SR-LOG-005).
- Do not reuse or renumber an assigned ID. The **Source** field traces each requirement to the brief; section references identify unnumbered common, integration and quality statements. Dependencies are noted when relevant and do not imply implementation coupling.

- **Essential:** Fundamental capability expected from the module, subject to human approval of final scope.
- **Useful:** Desirable capability whose implementation priority is determined through gap analysis and practical application needs.
- **Later:** Explicitly deferred from initial implementation scope.

Module priorities are preserved from the supplied brief. Additional priorities are proposed because the brief did not assign them. Priorities do not authorize implementation.

## Requirements lifecycle and phase boundaries

1. **Specify:** Record the required behavior, rationale, applicable constraints, dependencies and verifiable acceptance criteria. This is the only current phase.
2. **Review and approve:** Humans resolve approval-blocking questions, confirm scope and priorities, and approve a baseline. Changes to it should retain their rationale and traceability.
3. **Assess and analyze gaps:** Separately compare the existing implementation with approved requirements. Possible classifications include fully supported, partially supported, missing, supported but requiring redesign, or not appropriate for Pali.
4. **Decide scope and priority:** Decide what to reuse, enhance, redesign, leave to consumers, defer or reject as unnecessary abstraction. Existing components may also be deprecated or retired after review.
5. **Design and implement:** Decide how the approved behavior will be achieved, then separately authorize changes. This specification selects no architecture or API.
6. **Validate and release:** Link approved IDs to design, implementation, automated or manual acceptance tests, results and release acceptance status. Distinguish unit, integration and acceptance evidence; release and adoption follow acceptance.

Stop after specification and wait for human review. No gap analysis, technical design, implementation or tests are included.
