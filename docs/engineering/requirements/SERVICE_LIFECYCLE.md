# Service Lifecycle Manager

Manage local long-running applications such as web servers, automation or collection jobs, notification and task workers, reminder schedulers, integrations and agentic workers. Foreground container applications shall be able to shut down gracefully without nested daemon supervision. Applications own startup, readiness, health and shutdown behavior; no particular architecture, network framework or web server is required. This component is not a replacement for systemd, Docker, Kubernetes or production supervision. Linux is a candidate initial background target, not an approved scope. See [common requirements](COMMON_REQUIREMENTS.md).

## Requirements

### SR-SVC-001 — Foreground execution

- **Priority:** Essential
- **Requirement:** The manager shall support running an application in the foreground.
- **Rationale:** Interactive and containerized applications need direct lifecycle control.
- **Acceptance:** Launch a synthetic foreground service, observe its operation, and stop it gracefully without enabling background supervision.
- **Source:** S01
- **Depends on:** SR-SVC-010.

### SR-SVC-002 — Detached background execution

- **Priority:** Essential
- **Requirement:** The manager shall support running an application as a detached background process on supported systems.
- **Rationale:** Local services may need to outlive their launcher.
- **Acceptance:** Start a detached synthetic service, exit the launcher and verify the service remains observable and stoppable.
- **Source:** S02
- **Depends on:** SR-SVC-003, SR-SVC-004, SR-COM-006.

### SR-SVC-003 — Service start

- **Priority:** Essential
- **Requirement:** The manager shall support starting a service and distinguish process creation from readiness.
- **Rationale:** Creating a process does not establish that startup succeeded.
- **Acceptance:** Start a service that becomes ready later and one that fails before readiness; verify both outcomes are observable and no premature readiness is reported.
- **Source:** S03
- **Depends on:** SR-SVC-006, SR-SVC-015, SR-SVC-024.

### SR-SVC-004 — Service stop

- **Priority:** Essential
- **Requirement:** The manager shall support stopping the identified service without acting on unrelated processes.
- **Rationale:** Consumers need safe shutdown control.
- **Acceptance:** Stop an active service and verify its termination and resulting status; attempt stop with stale metadata matching another process and verify it is not terminated.
- **Source:** S04
- **Depends on:** SR-SVC-008, SR-SVC-009, SR-SVC-010.

### SR-SVC-005 — Service restart

- **Priority:** Essential
- **Requirement:** The manager shall support restarting a service with observable stop and start outcomes.
- **Rationale:** Consumers need controlled reinitialization.
- **Acceptance:** Restart a running synthetic service and verify the old execution ends and a new execution starts; inject a failure and verify it is reported.
- **Source:** S05
- **Depends on:** SR-SVC-003, SR-SVC-004.

### SR-SVC-006 — Observable service conditions

- **Priority:** Essential
- **Requirement:** The manager shall report at least stopped, starting, running and ready, stopping, failed, unexpectedly terminated, stale runtime metadata, and running but not ready or unhealthy conditions.
- **Rationale:** Consumers need to distinguish normal operation, transitions and failure.
- **Acceptance:** Arrange each listed condition with synthetic services or metadata and verify it can be distinguished through documented status information.
- **Source:** S06
- **Depends on:** SR-SVC-008, SR-SVC-009, SR-SVC-015, SR-SVC-021.
- **Constraints:** State representation and transitions are design decisions.

### SR-SVC-007 — Configurable duplicate prevention

- **Priority:** Essential
- **Requirement:** The manager shall prevent duplicate instances when configured to do so, including under concurrent start requests.
- **Rationale:** Duplicate executions can conflict or repeat work.
- **Acceptance:** Submit sequential and simultaneous starts for the same protected instance and verify at most one execution and meaningful outcomes for other requests.
- **Source:** S07
- **Depends on:** SR-SVC-003, SR-SVC-008.

### SR-SVC-008 — Process identity and metadata

- **Priority:** Essential
- **Requirement:** The manager shall maintain service identity and runtime metadata sufficient to avoid mistaking PID reuse for a live managed instance.
- **Rationale:** Stored PIDs alone cannot safely identify processes.
- **Acceptance:** Inspect metadata across a service lifecycle and simulate a reused PID; verify an unrelated process is not recognized as the service.
- **Source:** S08
- **Depends on:** SR-SVC-016, SR-COM-008.
- **Constraints:** Never terminate a process solely on a stored PID match.

### SR-SVC-009 — Stale metadata

- **Priority:** Essential
- **Requirement:** The manager shall detect stale runtime metadata and support predictable recovery.
- **Rationale:** Prior crashes or PID reuse must not leave service control unusable.
- **Acceptance:** Supply metadata for an absent process and for a mismatched live process; verify stale status and documented recovery without disturbing unrelated processes.
- **Source:** S09
- **Depends on:** SR-SVC-008.

### SR-SVC-010 — Graceful shutdown

- **Priority:** Essential
- **Requirement:** The manager shall support graceful shutdown so the application can complete its shutdown work.
- **Rationale:** A service may need to release resources or finish accepted work.
- **Acceptance:** Request graceful stop for a cooperative service and verify its shutdown work completes before it exits.
- **Source:** S10
- **Depends on:** SR-SVC-013.

### SR-SVC-011 — Shutdown timeout

- **Priority:** Essential
- **Requirement:** The manager shall support configurable graceful shutdown timeouts.
- **Rationale:** An unresponsive service must not leave callers waiting indefinitely.
- **Acceptance:** Use two configured limits and an unresponsive test service; observe the documented timeout outcome without implying consent to force termination.
- **Source:** S11
- **Depends on:** SR-SVC-010.

### SR-SVC-012 — Explicit forced shutdown

- **Priority:** Essential
- **Requirement:** The manager shall support explicit, controlled forced shutdown after graceful shutdown fails.
- **Rationale:** Operators need recovery from an unresponsive service without implicit escalation.
- **Acceptance:** After a graceful timeout, verify the service is not forced down without an explicit action; request forced shutdown and verify only the verified service is terminated.
- **Source:** S12
- **Depends on:** SR-SVC-008, SR-SVC-011.

### SR-SVC-013 — Lifecycle callbacks

- **Priority:** Essential
- **Requirement:** The manager shall support application-defined startup and shutdown callbacks.
- **Rationale:** Application-specific lifecycle work belongs to the consumer.
- **Acceptance:** Register observable callbacks and verify invocation at documented lifecycle points and reporting of callback failures.
- **Source:** S13

### SR-SVC-014 — Native signals

- **Priority:** Essential
- **Requirement:** The manager shall support native OS signal handling where supported.
- **Rationale:** Supervisors and operators need platform-native lifecycle control.
- **Acceptance:** Deliver a documented supported signal and verify the expected lifecycle behavior; verify documented behavior on unsupported platforms.
- **Source:** S14
- **Depends on:** SR-SVC-010, SR-COM-006.

### SR-SVC-015 — Application readiness and health

- **Priority:** Essential
- **Requirement:** The manager shall accept application-defined readiness and health checks and expose their outcomes.
- **Rationale:** A running process can be unready or unhealthy.
- **Acceptance:** Use checks that change outcomes while the process is live; verify reported readiness and health follow the documented behavior.
- **Source:** S15

### SR-SVC-016 — Configurable metadata directories

- **Priority:** Essential
- **Requirement:** The manager shall allow the application to select runtime metadata directories and protect metadata with appropriate access controls.
- **Rationale:** Applications need isolation and control of service state.
- **Acceptance:** Use an isolated directory and verify metadata stays within it with documented controls; use an inaccessible directory and verify a clear failure.
- **Source:** S16
- **Depends on:** SR-COM-008.

### SR-SVC-017 — Named instances

- **Priority:** Useful
- **Requirement:** The manager shall support identifying service instances by application-selected names.
- **Rationale:** A consumer may need to address distinct instances.
- **Acceptance:** Create two named instances and verify status and stop operations address only the selected instance.
- **Source:** S17
- **Depends on:** SR-SVC-008.

### SR-SVC-018 — Independent services

- **Priority:** Useful
- **Requirement:** The manager shall support multiple independent services.
- **Rationale:** Applications may operate multiple workers or local services.
- **Acceptance:** Start two independent services and verify changing or stopping one does not unintentionally affect the other.
- **Source:** S18
- **Depends on:** SR-SVC-006, SR-SVC-008.

### SR-SVC-019 — Application logging integration

- **Priority:** Essential
- **Requirement:** The manager shall allow applications to record startup, shutdown, failures and lifecycle diagnostics through application logging.
- **Rationale:** Operators need a common diagnostic record.
- **Acceptance:** Capture lifecycle events through application logging and verify service operations also work without a particular logging configuration.
- **Source:** S19
- **Depends on:** Interacts with SR-COM-011.

### SR-SVC-020 — Startup time and uptime

- **Priority:** Useful
- **Requirement:** The manager shall record startup time and report uptime.
- **Rationale:** Operators need to tell how long a service has run.
- **Acceptance:** Observe startup time and increasing uptime for a running service; restart and verify the new execution has its own startup time and uptime.
- **Source:** S20
- **Depends on:** SR-SVC-008.

### SR-SVC-021 — Unexpected termination

- **Priority:** Essential
- **Requirement:** The manager shall detect unexpected service termination and allow predictable recovery.
- **Rationale:** Abrupt exits must not appear to be normal shutdowns or leave service control stuck.
- **Acceptance:** Terminate a synthetic service outside the normal stop path; verify unexpected termination is observable and follow the documented recovery path.
- **Source:** S21
- **Depends on:** SR-SVC-008; interacts with SR-SVC-009.

### SR-SVC-022 — Automatic restart

- **Priority:** Later
- **Requirement:** The manager shall support configurable automatic restart policies if this deferred capability is approved.
- **Rationale:** Some applications may need unattended recovery.
- **Acceptance:** With approved policy support, trigger eligible and ineligible terminations and verify restart behavior follows the configured policy.
- **Source:** S22
- **Depends on:** SR-SVC-003, SR-SVC-021.
- **Constraints:** Deferred from initial scope; not a production supervisor replacement.

### SR-SVC-023 — Startup at system boot

- **Priority:** Later
- **Requirement:** The manager shall support startup at system boot through supported OS service managers if this deferred capability is approved.
- **Rationale:** Some services must start without an interactive launcher.
- **Acceptance:** In an isolated supported environment, verify a configured synthetic service starts at boot through the OS service manager.
- **Source:** S23
- **Depends on:** SR-COM-006.
- **Constraints:** Deferred from initial scope.

### SR-SVC-024 — Startup timeout

- **Priority:** Essential
- **Requirement:** The manager shall support configurable startup timeouts.
- **Rationale:** Callers need a predictable outcome when readiness never arrives.
- **Acceptance:** Use a test service that never becomes ready and verify the documented timeout outcome at different configured limits; verify readiness before the limit is reported as success.
- **Source:** S24
- **Depends on:** SR-SVC-015.

### SR-SVC-025 — Status information and exit codes

- **Priority:** Essential
- **Requirement:** The manager shall return meaningful service status information and exit codes to consumers.
- **Rationale:** Callers need to distinguish success, failure and other outcomes.
- **Acceptance:** Exercise successful, failed, timed-out and not-running operations and verify status information and applicable exit codes follow the documented contract.
- **Source:** S25
- **Depends on:** SR-SVC-006.

## Minimum acceptance coverage

Cover foreground/detached execution and start, stop, restart and status (001–006); sequential and concurrent duplicate starts (007); identity, stale metadata recovery, PID reuse and unrelated-process protection (008–009); readiness, startup failures and timeouts (003, 015, 024); graceful shutdown, shutdown timeouts and explicit force (010–012); callbacks and signals (013–014); runtime directory permission failures (016); independent instances where supported (017–018); logging (019); unexpected termination (021); status and exit codes (025); and resource cleanup. All lifecycle integration tests shall use isolated synthetic services and temporary runtime directories and leave no orphaned test processes, including after failures.
