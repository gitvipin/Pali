# Configuration Manager

Manage configuration owned by the consuming application, from lightweight CLI preferences to long-running service settings. Examples include logging, workers, providers, data sources, policies, directories, schedules and environment-specific settings. The manager shall not manage arbitrary third-party files or claim to be a full secret-management system. Secret handling is distinct from ordinary preferences. [Common requirements](COMMON_REQUIREMENTS.md) apply.

## Requirements

### SR-CFG-001 — Application defaults

- **Priority:** Essential
- **Requirement:** The manager shall accept application-defined default values.
- **Rationale:** Applications need usable baseline settings.
- **Acceptance:** With no higher-priority values, retrieve the supplied defaults.
- **Source:** C01

### SR-CFG-002 — File loading

- **Priority:** Essential
- **Requirement:** The manager shall load configuration from files and document initialization when a file is absent.
- **Rationale:** Settings must be reusable across launches.
- **Acceptance:** Load a valid file; verify missing, malformed and inaccessible files follow distinct documented behavior.
- **Source:** C02
- **Depends on:** SR-CFG-011.

### SR-CFG-003 — JSON files

- **Priority:** Essential
- **Requirement:** The manager shall support JSON configuration files.
- **Rationale:** JSON provides a portable dependency-free baseline.
- **Acceptance:** Load valid JSON containing nested and typed values; verify malformed JSON is reported.
- **Source:** C03
- **Depends on:** SR-CFG-002.

### SR-CFG-004 — Environment overrides

- **Priority:** Essential
- **Requirement:** The manager shall accept configuration from environment variables without automatically persisting those values.
- **Rationale:** Deployment settings may be ephemeral or sensitive.
- **Acceptance:** Set an environment value, verify it appears in effective configuration, and verify a persistent update does not copy it to the file without explicit intent.
- **Source:** C04
- **Depends on:** SR-CFG-012.

### SR-CFG-005 — Programmatic overrides

- **Priority:** Essential
- **Requirement:** The manager shall accept explicit application overrides, including values supplied by a CLI, without automatically persisting them.
- **Rationale:** Applications need invocation-specific settings.
- **Acceptance:** Apply an override that conflicts with another source and verify it wins per precedence; persist an unrelated change and verify the override was not copied.
- **Source:** C05
- **Depends on:** SR-CFG-012.

### SR-CFG-006 — Configurable file locations

- **Priority:** Essential
- **Requirement:** The manager shall accept application-selected configuration file locations.
- **Rationale:** Applications and instances may use separate files.
- **Acceptance:** Load and save through two instances directed to different temporary files; verify no unrelated files are modified.
- **Source:** C06
- **Depends on:** SR-CFG-002; SR-CFG-014 for saving.

### SR-CFG-007 — Nested configuration

- **Priority:** Essential
- **Requirement:** The manager shall support nested settings and document behavior for overlapping values across sources.
- **Rationale:** Related settings need structure without ambiguous resolution.
- **Acceptance:** Load and retrieve values at different nesting levels; verify collision cases follow the approved nested-value semantics.
- **Source:** C07
- **Depends on:** SR-CFG-012.

### SR-CFG-008 — Typed values

- **Priority:** Essential
- **Requirement:** The manager shall support typed values and document applicable conversion rules.
- **Rationale:** An application should not have to reinterpret every value.
- **Acceptance:** Verify supported native types are preserved and equivalent values from text sources are converted or rejected according to the documented rules.
- **Source:** C08
- **Depends on:** Interacts with SR-CFG-010.

### SR-CFG-009 — Required and optional parameters

- **Priority:** Essential
- **Requirement:** The manager shall distinguish application-declared required and optional settings.
- **Rationale:** Absence is an error only where the application requires a value.
- **Acceptance:** Omit an optional value and verify acceptance; omit a required value after precedence resolution and verify a clear error.
- **Source:** C09
- **Depends on:** SR-CFG-010, SR-CFG-011.

### SR-CFG-010 — Application-defined schema validation

- **Priority:** Essential
- **Requirement:** The manager shall validate configuration against an application-owned schema.
- **Rationale:** Application-specific constraints must be enforceable before use.
- **Acceptance:** Supply a schema and compare a conforming configuration with configurations containing missing required fields and invalid types or values.
- **Source:** C10
- **Depends on:** SR-CFG-008, SR-CFG-011.

### SR-CFG-011 — Invalid or missing configuration errors

- **Priority:** Essential
- **Requirement:** The manager shall clearly report invalid or missing required configuration and shall not silently replace invalid values with defaults.
- **Rationale:** Silent fallback hides misconfiguration.
- **Acceptance:** Exercise missing required values, invalid values and malformed files; verify actionable diagnostics without exposing sensitive values.
- **Source:** C11
- **Depends on:** SR-COM-008.

### SR-CFG-012 — Deterministic precedence

- **Priority:** Essential
- **Requirement:** The manager shall apply and document a deterministic precedence policy across sources.
- **Rationale:** Consumers need reproducible effective settings.
- **Acceptance:** Provide conflicting values from every supported source and verify the documented winner consistently; separately exercise nested overlaps, absence and explicit null once their semantics are approved.
- **Source:** C12
- **Depends on:** SR-CFG-001, SR-CFG-002, SR-CFG-004, SR-CFG-005.
- **Constraints:** Proposed default, highest first: explicit runtime overrides (CLI or programmatic), environment, configuration files, application defaults. See OQ-003.

### SR-CFG-013 — Read and change configuration values

- **Priority:** Essential
- **Requirement:** The manager shall support retrieving, setting and removing configuration values.
- **Rationale:** Applications need controlled changes to preferences.
- **Acceptance:** Retrieve an existing value, set a replacement and remove the value; verify each effective result follows the documented precedence and validation rules.
- **Source:** C13
- **Depends on:** SR-CFG-010, SR-CFG-012.

### SR-CFG-014 — Persistent updates

- **Priority:** Essential
- **Requirement:** The manager shall persist application-directed configuration updates without unexpectedly overwriting unknown or unrelated data.
- **Rationale:** Users expect intentional changes to survive without losing other settings.
- **Acceptance:** Set and remove persisted values, reopen the file, and verify the intended changes and unrelated data; verify CLI and environment overrides are not copied implicitly.
- **Source:** C14
- **Depends on:** SR-CFG-006, SR-CFG-013, SR-CFG-015.

### SR-CFG-015 — Atomic file writes

- **Priority:** Essential
- **Requirement:** The manager shall write configuration atomically within documented filesystem guarantees.
- **Rationale:** Failed or interrupted work must not leave a partial configuration.
- **Acceptance:** Observe a successful update and inject interruptions or permission failures at write boundaries; verify the file contains a complete old or new configuration and failures are reported.
- **Source:** C15
- **Depends on:** SR-COM-004.

### SR-CFG-016 — Backup and recovery

- **Priority:** Useful
- **Requirement:** The manager shall support backup and recovery of configuration.
- **Rationale:** Atomicity does not restore previously lost or damaged data.
- **Acceptance:** Back up a valid configuration, corrupt the active file and recover the expected values using the documented procedure.
- **Source:** C16
- **Depends on:** SR-CFG-014, SR-CFG-015.

### SR-CFG-017 — Explicit reload

- **Priority:** Essential
- **Requirement:** The manager shall support explicit configuration reload.
- **Rationale:** Applications need control over when changes take effect.
- **Acceptance:** Change a valid source, request reload and verify updated effective settings; try invalid input and verify the documented failure and state behavior.
- **Source:** C17
- **Depends on:** SR-CFG-010, SR-CFG-012.

### SR-CFG-018 — Thread-safe access and updates

- **Priority:** Essential
- **Requirement:** The manager shall support thread-safe access and handle concurrent updates predictably.
- **Rationale:** Concurrent callers should not corrupt data or encounter undisclosed conflicts.
- **Acceptance:** Interleave readers and conflicting writers in the supported scope; verify consistent observations and documented conflict outcomes.
- **Source:** C18
- **Depends on:** SR-COM-005; SR-CFG-015 for file writes.

### SR-CFG-019 — Schema versioning

- **Priority:** Essential
- **Requirement:** The manager shall support versioned application configuration schemas.
- **Rationale:** Applications need to distinguish configuration formats over time.
- **Acceptance:** Supply configurations with supported, missing and unsupported versions; verify each receives its documented handling.
- **Source:** C19
- **Depends on:** SR-CFG-010, SR-CFG-011.

### SR-CFG-020 — Application-defined migrations

- **Priority:** Useful
- **Requirement:** The manager shall support migrations supplied by the application and execute them under an explicit policy that preserves user data.
- **Rationale:** Schema evolution should not silently discard preferences.
- **Acceptance:** Migrate a synthetic older configuration under that policy; verify the target version and preserved user data, and exercise the documented response to a failed migration.
- **Source:** C20
- **Depends on:** SR-CFG-019; SR-CFG-015 if persisted.

### SR-CFG-021 — Read-only and mutable modes

- **Priority:** Useful
- **Requirement:** The manager shall support read-only and mutable configuration modes.
- **Rationale:** Some consumers must prevent writes while others manage settings.
- **Acceptance:** Verify reads in both modes, rejection of disallowed mutations in read-only mode and successful authorized changes in mutable mode.
- **Source:** C21
- **Depends on:** SR-CFG-013.

### SR-CFG-022 — Multiple profiles

- **Priority:** Useful
- **Requirement:** The manager shall support multiple configuration profiles.
- **Rationale:** Applications may use different settings for different environments.
- **Acceptance:** Select each of two profiles and verify it yields the documented effective values without modifying the other profile.
- **Source:** C22
- **Depends on:** SR-CFG-012.

### SR-CFG-023 — Masked effective export

- **Priority:** Useful
- **Requirement:** The manager shall support exporting effective configuration with sensitive values masked.
- **Rationale:** Operators need diagnostic visibility without exposing secrets.
- **Acceptance:** Export mixed-source settings containing synthetic secrets; verify non-sensitive effective values are present and designated sensitive values are masked.
- **Source:** C23
- **Depends on:** SR-CFG-012, SR-COM-008.

### SR-CFG-024 — Value provenance

- **Priority:** Useful
- **Requirement:** The manager shall identify the source of an effective configuration value.
- **Rationale:** Users need to explain why a setting won.
- **Acceptance:** Set a value in several sources and verify the reported source matches the winning value; exercise nested and override cases per the approved policy.
- **Source:** C24
- **Depends on:** SR-CFG-012.

### SR-CFG-025 — Environment prefixes

- **Priority:** Essential
- **Requirement:** The manager shall support configurable environment variable prefixes.
- **Rationale:** Independent applications need separate override namespaces.
- **Acceptance:** Assign distinct prefixes to two configurations and verify each reads only its applicable overrides.
- **Source:** C25
- **Depends on:** SR-CFG-004.

### SR-CFG-026 — Additional file formats

- **Priority:** Useful
- **Requirement:** The manager shall support TOML and other formats where practical without mandatory external dependencies.
- **Rationale:** Applications may prefer formats supported in their runtime environment.
- **Acceptance:** On approved supported runtimes, load representative inputs for each documented format, including TOML where applicable; verify unsupported formats or runtimes fail clearly.
- **Source:** C26
- **Depends on:** SR-CFG-002, SR-COM-001, SR-COM-006.
- **Constraints:** Format and runtime scope remains open (OQ-005).

### SR-CFG-027 — Optional change notifications

- **Priority:** Useful
- **Requirement:** The manager shall support opt-in notifications of configuration changes.
- **Rationale:** Long-running consumers may need to react to changed settings.
- **Acceptance:** Enable notifications, make a documented observable change and verify delivery; disable them and verify no notification is generated.
- **Source:** C27
- **Depends on:** Interacts with SR-CFG-013 and SR-CFG-017.

## Minimum acceptance coverage

Cover defaults, files, environment and programmatic overrides, precedence and nesting (001–007, 012); typed, required, optional, missing, invalid and malformed inputs (002–003, 008–011); persistence, interrupted or failed atomic writes and permission failures (014–015); independent instances and concurrent update conflicts (006, 018); explicit reload and version handling (017, 019); and, where supported, backup/recovery, migration with preservation, masking and value provenance (016, 020, 023–024). Exercise remaining approved capabilities against their criteria above.
