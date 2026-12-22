# Logging Manager

Provide consistent application diagnostics using Python’s standard logging ecosystem. Representative uses include startup and shutdown, configuration changes, requests, background jobs, data pipelines, provider and database operations, exception analysis, performance investigation and event correlation.

Applications retain control over what is logged; a reusable library shall not need to take ownership of root logging. External logging services are optional. Operational logging is not a complete audit system. [Common requirements](COMMON_REQUIREMENTS.md) apply.

## Requirements

### SR-LOG-001 — Standard severity levels

- **Priority:** Essential
- **Requirement:** The manager shall support DEBUG, INFO, WARNING, ERROR and CRITICAL.
- **Rationale:** Applications need a shared vocabulary for event severity.
- **Acceptance:** Emit an event at each level and verify its severity at an accepting destination.
- **Source:** L01

### SR-LOG-002 — Configurable and runtime thresholds

- **Priority:** Essential
- **Requirement:** The manager shall support setting and changing log levels at runtime.
- **Rationale:** Operators need to adjust verbosity without restarting.
- **Acceptance:** Set INFO, verify DEBUG is excluded, then change to DEBUG and verify subsequent DEBUG events are included.
- **Source:** L02
- **Depends on:** SR-LOG-001.

### SR-LOG-003 — Console output

- **Priority:** Essential
- **Requirement:** The manager shall support logging to the console.
- **Rationale:** Interactive and supervised applications need observable diagnostics without files.
- **Acceptance:** Capture console output and verify an accepted message appears without configuring a file destination.
- **Source:** L03

### SR-LOG-004 — File output

- **Priority:** Essential
- **Requirement:** The manager shall support writing log records to a file.
- **Rationale:** Local applications may need diagnostics after execution ends.
- **Acceptance:** Select a writable destination and verify accepted records are present after flushing; verify inaccessible destinations follow SR-LOG-020.
- **Source:** L04
- **Depends on:** SR-LOG-020.

### SR-LOG-005 — Log rotation

- **Priority:** Essential
- **Requirement:** The manager shall support configurable size-based and time-based file rotation.
- **Rationale:** Long-running applications must control log growth.
- **Acceptance:** Cross a configured size threshold and a configured time boundary in separate cases; verify rotation according to the documented trigger, subsequent output and configured retention.
- **Source:** L05
- **Depends on:** SR-LOG-004; interacts with SR-LOG-006.

### SR-LOG-006 — Rotated file retention

- **Priority:** Essential
- **Requirement:** The manager shall support configurable retention of rotated log files.
- **Rationale:** Retention controls disk consumption and diagnostic history.
- **Acceptance:** Produce more rotated files than allowed by a configured policy; verify eligible files are removed, retained files remain and active output continues.
- **Source:** L06
- **Depends on:** SR-LOG-005.

### SR-LOG-007 — Custom message formats

- **Priority:** Essential
- **Requirement:** The manager shall support application-selected log message formats.
- **Rationale:** Consumers need output suitable for humans and downstream tools.
- **Acceptance:** Apply two formats and verify the same record is rendered with the requested fields and layout.
- **Source:** L07

### SR-LOG-008 — Structured JSON output

- **Priority:** Essential
- **Requirement:** The manager shall support structured JSON log records.
- **Rationale:** Machine consumers need parseable records.
- **Acceptance:** Parse emitted JSON for messages with quotes, newlines and Unicode; verify the documented fields and original message values.
- **Source:** L08

### SR-LOG-009 — Named component loggers

- **Priority:** Essential
- **Requirement:** The manager shall support named loggers for application components.
- **Rationale:** Operators need to distinguish event producers.
- **Acceptance:** Emit from two named components and verify their identities remain distinguishable and configuring one does not unexpectedly reconfigure the other.
- **Source:** L09

### SR-LOG-010 — Exceptions and stack traces

- **Priority:** Essential
- **Requirement:** The manager shall support logging exception information and stack traces.
- **Rationale:** Failure analysis needs execution context.
- **Acceptance:** Record a caught exception and request a stack trace; verify the corresponding exception details and stack frames appear without altering application exception handling.
- **Source:** L10

### SR-LOG-011 — Timestamp formatting and timezones

- **Priority:** Essential
- **Requirement:** The manager shall support configurable timestamp formats and timezones.
- **Rationale:** Operators need consistent time references across deployments.
- **Acceptance:** Render a known instant in two supported timezones and formats; verify the resulting local time or offset and formatting.
- **Source:** L11

### SR-LOG-012 — Standard logging integration

- **Priority:** Essential
- **Requirement:** The manager shall interoperate with Python’s standard logging module.
- **Rationale:** Applications and libraries should share an ecosystem.
- **Acceptance:** Route a standard-library log record into configured output; verify library usage does not require taking ownership of root configuration.
- **Source:** L12

### SR-LOG-013 — Independent component thresholds

- **Priority:** Useful
- **Requirement:** The manager shall support independent log levels for application components.
- **Rationale:** Targeted verbosity reduces unrelated output.
- **Acceptance:** Configure two named loggers at different levels; verify the same severity is emitted by one and excluded by the other.
- **Source:** L13
- **Depends on:** SR-LOG-002, SR-LOG-009.

### SR-LOG-014 — Independently filtered destinations

- **Priority:** Useful
- **Requirement:** The manager shall support multiple simultaneous destinations with independent filtering.
- **Rationale:** Different consumers need different event subsets.
- **Acceptance:** Configure two destinations with different filters and verify each receives exactly the expected records.
- **Source:** L14

### SR-LOG-015 — Execution context

- **Priority:** Essential
- **Requirement:** The manager shall support associating request, task and correlation identifiers with records.
- **Rationale:** Related activity must be traceable without mixing independent execution contexts.
- **Acceptance:** Log across related component operations, then interleave two contexts; verify identifiers propagate within each documented boundary and do not leak between contexts.
- **Source:** L15

### SR-LOG-016 — Thread-safe logging

- **Priority:** Essential
- **Requirement:** The manager shall support logging concurrently from threads within its documented guarantees.
- **Rationale:** Concurrent applications need reliable output.
- **Acceptance:** Log uniquely marked messages from multiple threads to an accepting destination; verify complete records without corruption or unintended duplication.
- **Source:** L16

### SR-LOG-017 — Safe multiprocess logging

- **Priority:** Useful
- **Requirement:** The manager shall document and support a safe strategy for multiprocess applications.
- **Rationale:** Thread safety alone does not protect cross-process output.
- **Acceptance:** Run independent processes using the documented strategy; verify intact records and any supported rotation behavior. Document unsupported sharing arrangements.
- **Source:** L17
- **Depends on:** SR-LOG-004 when writing to files.
- **Constraints:** Ordinary rotating file handlers shall not be presumed safe for concurrent rotation by independent processes.

### SR-LOG-018 — Optional asynchronous logging

- **Priority:** Useful
- **Requirement:** The manager shall support opt-in asynchronous logging.
- **Rationale:** Applications may need to separate emission from destination work.
- **Acceptance:** With asynchronous mode selected, verify destination work can complete independently of the caller and that accepted records follow the documented flush and shutdown guarantees.
- **Source:** L18
- **Depends on:** SR-LOG-020, SR-LOG-021.

### SR-LOG-019 — Sensitive-data masking and filtering

- **Priority:** Essential
- **Requirement:** The manager shall support configurable masking and filtering, and shall not expose passwords, access tokens, credentials or sensitive application payloads by default.
- **Rationale:** Operational visibility must not disclose sensitive data.
- **Acceptance:** Use synthetic secrets to verify default handling and configured masking or exclusion in supported output paths; verify coverage and limitations are documented.
- **Source:** L19
- **Depends on:** SR-COM-008.
- **Constraints:** Applications control what they log; see OQ-002 on the recognition boundary.

### SR-LOG-020 — Logging failures

- **Priority:** Essential
- **Requirement:** The manager shall handle logging failures predictably without silently suppressing application exceptions.
- **Rationale:** A diagnostic failure must not hide the original failure.
- **Acceptance:** Try an invalid or inaccessible destination and inject a write failure during exception handling; verify the documented failure signal and preservation of the application exception.
- **Source:** L20

### SR-LOG-021 — Flush and close

- **Priority:** Essential
- **Requirement:** The manager shall support flushing and closing logging resources at shutdown.
- **Rationale:** Applications need to preserve accepted output and release resources.
- **Acceptance:** Flush pending records and verify delivery as documented; close logging resources and verify owned files and applicable workers are released.
- **Source:** L21
- **Depends on:** Interacts with SR-LOG-018 if supported.

### SR-LOG-022 — Repeat initialization without duplication

- **Priority:** Essential
- **Requirement:** The manager shall support repeated initialization without introducing duplicate log handlers.
- **Rationale:** Repeated setup must not multiply outputs.
- **Acceptance:** Initialize the same logging scope twice and verify a single emitted record reaches each intended destination once, with no duplicate handlers introduced.
- **Source:** L22
- **Depends on:** SR-COM-003.

## Minimum acceptance coverage

Cover levels and runtime changes (001–002); console and file output (003–004); both rotation modes and retention cleanup (005–006); custom formats, valid JSON, exceptions and traces (007–010); named logger and execution-context isolation (009, 015); concurrent threads and, where supported, processes (016–017); sensitive filtering (019); invalid or inaccessible destinations and destination failures (004, 020); flush, shutdown and cleanup (021); and duplicate-free repeated initialization (022). Exercise timestamps, standard logging integration and approved optional capabilities as specified above.
