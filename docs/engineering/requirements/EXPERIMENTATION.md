# A/B Testing and Experimentation Manager

Support controlled experiments for interfaces, onboarding, messages, search or recommendations, task strategies, agent prompts and workflows, feature rollouts and data presentation. This is not a software testing framework.

| Capability | Responsibility |
| --- | --- |
| Feature flags | Determine whether functionality is enabled. |
| Assignment | Determine the variant a subject receives. |
| Exposure | Record an actual encounter with a variant, not just assignment. |
| Outcomes | Record application-defined results associated with exposures, separately from assignments and exposures. |
| Analytics | Aggregate and interpret outcomes; comprehensive analytics and statistical significance are deferred. |

Initial focus is configuration, assignment, eligibility, allocation, lifecycle, exposure and outcome hooks, and diagnostics. No mandatory database or analytics service. Experiments shall not bypass authentication, authorization, transaction integrity or other essential application invariants; verify variant selection and test overrides do not confer privileges or change transaction safeguards in a synthetic consuming application. Applications own experiment suitability, data collection, retention and interpretation. The module shall not claim statistical validity without appropriate analysis. [Common requirements](COMMON_REQUIREMENTS.md) apply.

## Requirements

### SR-EXP-001 — Unique experiment identity

- **Priority:** Essential
- **Requirement:** The manager shall support uniquely identified experiments.
- **Rationale:** Assignments and records must refer to the correct experiment.
- **Acceptance:** Create experiments with distinct IDs; verify unambiguous retrieval and a documented rejection of duplicate creation in the same identity scope.
- **Source:** A01

### SR-EXP-002 — Control and treatment

- **Priority:** Essential
- **Requirement:** The manager shall support assigning subjects to control and treatment variants.
- **Rationale:** Experiments need a baseline and an alternative.
- **Acceptance:** Configure both roles and verify assignments can identify both variants under their configured allocations.
- **Source:** A02
- **Depends on:** SR-EXP-004, SR-EXP-005.

### SR-EXP-003 — Multiple variants

- **Priority:** Essential
- **Requirement:** The manager shall support experiments with more than two variants.
- **Rationale:** Applications may compare several alternatives at once.
- **Acceptance:** Configure a control and at least two treatments and verify each eligible variant is selectable at its configured allocation.
- **Source:** A03
- **Depends on:** SR-EXP-002, SR-EXP-004.

### SR-EXP-004 — Traffic allocation

- **Priority:** Essential
- **Requirement:** The manager shall accept configurable traffic allocation percentages and detect invalid allocations.
- **Rationale:** Consumers need controlled distribution without silent misallocation.
- **Acceptance:** Exercise supported valid splits, zero and full allocations, out-of-range percentages and invalid totals; verify endpoint behavior and check a representative deterministic distribution against approved validation criteria.
- **Source:** A04
- **Depends on:** See OQ-008 for allocation semantics.
- **Constraints:** Do not invent distribution tolerances.

### SR-EXP-005 — Deterministic assignment

- **Priority:** Essential
- **Requirement:** The manager shall assign variants deterministically using a stable subject identifier and applicable experiment configuration.
- **Rationale:** Repeated evaluations should be reproducible.
- **Acceptance:** Evaluate the same identifiers repeatedly under unchanged applicable configuration and verify identical assignments.
- **Source:** A05
- **Depends on:** SR-EXP-001, SR-EXP-004.

### SR-EXP-006 — Assignment stability across runs

- **Priority:** Essential
- **Requirement:** The manager shall preserve assignment consistency across sessions, application restarts and independent processes under the same applicable configuration.
- **Rationale:** Subjects must receive a consistent experience across executions.
- **Acceptance:** Evaluate the same identifiers in separate sessions and processes, including after restart; verify agreement under identical configuration.
- **Source:** A06
- **Depends on:** SR-EXP-005.

### SR-EXP-007 — Experiment lifecycle controls

- **Priority:** Essential
- **Requirement:** The manager shall support enabling, disabling and pausing experiments.
- **Rationale:** Operators need to control participation without deleting definitions.
- **Acceptance:** Set each lifecycle mode and verify the documented behavior for new and previously assigned subjects, including fallback where applicable.
- **Source:** A07
- **Depends on:** SR-EXP-009.
- **Constraints:** Pause semantics remain open (OQ-009).

### SR-EXP-008 — Per-experiment configuration

- **Priority:** Essential
- **Requirement:** The manager shall support independent configuration for each experiment.
- **Rationale:** Changing one experiment must not implicitly change another.
- **Acceptance:** Update one experiment’s configuration and verify another retains its settings.
- **Source:** A08
- **Depends on:** SR-EXP-001.

### SR-EXP-009 — Fallback behavior

- **Priority:** Essential
- **Requirement:** The manager shall provide defined default behavior for disabled or unavailable experiments.
- **Rationale:** Application behavior must be predictable when an experiment cannot run.
- **Acceptance:** Evaluate a disabled and an unavailable experiment and verify the documented fallback without an unintended treatment assignment.
- **Source:** A09

### SR-EXP-010 — Eligibility

- **Priority:** Essential
- **Requirement:** The manager shall restrict participation according to application-defined eligibility for users or workloads.
- **Rationale:** Applications must control who can enter an experiment.
- **Acceptance:** Evaluate eligible and ineligible subjects under the same active experiment and verify only eligible subjects enter normal assignment.
- **Source:** A10

### SR-EXP-011 — Simultaneous independent experiments

- **Priority:** Essential
- **Requirement:** The manager shall support running multiple independent experiments simultaneously without unintended interference.
- **Rationale:** Teams may run unrelated experiments concurrently.
- **Acceptance:** Evaluate the same subjects in multiple experiments, then change or disable one and verify unrelated assignments and lifecycle behavior remain unaffected.
- **Source:** A11
- **Depends on:** SR-EXP-008, SR-EXP-005.

### SR-EXP-012 — Explicit test overrides

- **Priority:** Essential
- **Requirement:** The manager shall support explicitly selecting a variant for controlled testing.
- **Rationale:** Applications need to exercise variants deterministically.
- **Acceptance:** Set an explicit test override, verify the requested variant for its intended scope, and verify ordinary assignment elsewhere; verify security and integrity invariants remain intact.
- **Source:** A12
- **Depends on:** Interacts with SR-EXP-010 and SR-EXP-019.
- **Constraints:** Override precedence remains open (OQ-009).

### SR-EXP-013 — Exposure tracking

- **Priority:** Essential
- **Requirement:** The manager shall support recording actual experiment exposures separately from assignment.
- **Rationale:** Assignment is not evidence of an encounter.
- **Acceptance:** Assign a subject without an exposure and verify no exposure is inferred; explicitly record an encounter and verify it is distinguishable and attributable under the documented event contract.
- **Source:** A13
- **Depends on:** SR-EXP-001, SR-EXP-024.

### SR-EXP-014 — Outcome events and metrics

- **Priority:** Essential
- **Requirement:** The manager shall support application-defined outcome events and metrics associated with experimental exposures.
- **Rationale:** Applications define which results are meaningful.
- **Acceptance:** Record synthetic outcomes using application-defined event and metric data; verify association is possible and outcomes are distinguishable from exposure and assignment.
- **Source:** A14
- **Depends on:** SR-EXP-013, SR-EXP-024.

### SR-EXP-015 — Configuration versioning and reassignment

- **Priority:** Essential
- **Requirement:** The manager shall support experiment configuration versions and document assignment behavior and any reassignment across versions; allocation changes shall not unexpectedly move existing subjects.
- **Rationale:** Unexpected movement undermines continuity and experiment interpretation.
- **Acceptance:** Compare assignments before and after version and allocation changes; verify assignments remain stable or change only according to an explicit documented policy.
- **Source:** A15
- **Depends on:** SR-EXP-005, SR-EXP-006.
- **Constraints:** Reassignment policy remains open (OQ-008).

### SR-EXP-016 — Pluggable persistence

- **Priority:** Useful
- **Requirement:** The manager shall support persistence via application-selectable storage adapters.
- **Rationale:** Applications have different storage needs.
- **Acceptance:** Use two compatible synthetic adapters and verify documented persisted data can be retrieved across manager instances, without requiring external storage for basic use.
- **Source:** A16
- **Depends on:** SR-COM-001.

### SR-EXP-017 — Gradual rollout

- **Priority:** Useful
- **Requirement:** The manager shall support gradually changing traffic allocation.
- **Rationale:** Operators need staged exposure to changes.
- **Acceptance:** Apply incremental allocation changes and verify participation follows each stage and existing assignments follow the documented version policy.
- **Source:** A17
- **Depends on:** SR-EXP-004, SR-EXP-015.

### SR-EXP-018 — Scheduled activation and expiration

- **Priority:** Useful
- **Requirement:** The manager shall support experiment start and end dates.
- **Rationale:** Experiments may be limited to a planned window.
- **Acceptance:** Evaluate before, at and after both boundaries under the documented time rules and verify lifecycle and fallback behavior.
- **Source:** A18
- **Depends on:** SR-EXP-007, SR-EXP-009.

### SR-EXP-019 — Emergency disable

- **Priority:** Essential
- **Requirement:** The manager shall support an explicit emergency experiment disable mechanism.
- **Rationale:** Operators need to withdraw a problematic experiment predictably.
- **Acceptance:** Trigger emergency disable on an active experiment and verify evaluations revert to documented safe behavior within the approved scope and propagation semantics.
- **Source:** A19
- **Depends on:** SR-EXP-007, SR-EXP-009.
- **Constraints:** Interaction with test overrides remains open (OQ-009).

### SR-EXP-020 — Experiment and outcome export

- **Priority:** Useful
- **Requirement:** The manager shall support exporting experiment and outcome data under application data controls.
- **Rationale:** Applications may analyze or archive records elsewhere.
- **Acceptance:** Export synthetic experiment and outcome records and verify correct association and enforcement of collection and retention boundaries.
- **Source:** A20
- **Depends on:** SR-EXP-014, SR-EXP-024.

### SR-EXP-021 — Assignment and exposure diagnostics

- **Priority:** Essential
- **Requirement:** The manager shall provide diagnostics for assignment and exposure.
- **Rationale:** Operators need to distinguish decisions from actual encounters.
- **Acceptance:** Inspect diagnostics for assigned, ineligible and fallback evaluations and for recorded exposure; verify event types are distinguishable without disclosing sensitive data by default.
- **Source:** A21
- **Depends on:** SR-EXP-009, SR-EXP-010, SR-EXP-013, SR-COM-008.

### SR-EXP-022 — Idempotent event recording

- **Priority:** Useful
- **Requirement:** The manager shall support idempotent recording where required by the documented event contract.
- **Rationale:** Retries should not inflate experimental counts.
- **Acceptance:** Replay the same qualifying exposure or outcome event and verify a single logical record; verify distinct events are not collapsed.
- **Source:** A22
- **Depends on:** SR-EXP-013, SR-EXP-014.

### SR-EXP-023 — Mutually exclusive experiments

- **Priority:** Useful
- **Requirement:** The manager shall support experiment groups that restrict simultaneous participation.
- **Rationale:** Some experiments would otherwise interfere with one another.
- **Acceptance:** Evaluate eligible subjects against two experiments in one group and an unrelated experiment; verify at most one group assignment and unaffected unrelated participation.
- **Source:** A23
- **Depends on:** SR-EXP-011.

### SR-EXP-024 — Collection and retention control

- **Priority:** Essential
- **Requirement:** The manager shall give applications control over recorded events, data collection and retention and shall not automatically collect personal information.
- **Rationale:** Applications remain responsible for data governance.
- **Acceptance:** Use synthetic identifiers and payloads; verify no automatic personal data collection, excluded events are not recorded, and retained data follows application policy within documented boundaries.
- **Source:** A24
- **Depends on:** SR-COM-008.

### SR-EXP-025 — A/A tests and distribution validation

- **Priority:** Useful
- **Requirement:** The manager shall support equivalent variants for A/A testing and validation of allocation distribution.
- **Rationale:** Consumers need to distinguish assignment faults from treatment effects.
- **Acceptance:** Run an equivalent-variant experiment across a representative subject set and validate the observed assignments against the configured split with an approved method.
- **Source:** A25
- **Depends on:** SR-EXP-002, SR-EXP-004, SR-EXP-005.

### SR-EXP-026 — Statistical analysis and reporting

- **Priority:** Later
- **Requirement:** The manager shall support statistical significance analysis and experiment reporting if this deferred capability is approved.
- **Rationale:** Applications may eventually benefit from built-in interpretation aids.
- **Acceptance:** Using an approved analysis contract and synthetic data with known reference outcomes, verify calculations, report content and documented limits; do not claim statistical validity without appropriate analysis.
- **Source:** A26
- **Depends on:** SR-EXP-013, SR-EXP-014.
- **Constraints:** Deferred from initial scope; applications own interpretation and product decisions.

## Minimum acceptance coverage

Cover experiment creation and validation, IDs, control and treatment, and multivariant assignment (001–004); deterministic assignment across sessions, restarts and processes (005–006); distributions, endpoints and invalid allocations (004); eligibility, isolation and test overrides (010–012); enabled, disabled, paused, emergency disable and fallback (007, 009, 019); version changes and assignment stability (015); exposure and outcomes (013–014); diagnostics and privacy/retention (021, 024); and deduplication, rollout, scheduling and A/A validation where supported (022, 017–018, 025).
