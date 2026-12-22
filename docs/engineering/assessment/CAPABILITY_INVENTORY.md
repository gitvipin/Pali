# Capability inventory

[Assessment index and revision](README.md). The status column gives one headline status per capability for counting; capability records distinguish separately verified and unverified paths. “Public (module)” means accessible through the owning module, not necessarily through the root facade.

| ID | Existing capability | Owner / visibility | Headline status | Record | Findings |
| --- | --- | --- | --- | --- | --- |
| AS-LOG-001 | Named loggers and library diagnostics | utils.logger / public | Source confirmed | [Logging](LOGGING.md#as-log-001--standard-logger-access-and-library-diagnostics) | FND-008, FND-015 |
| AS-LOG-002 | Root file logging setup | utils.logger / public | Runtime verified | [Logging](LOGGING.md#as-log-002--root-file-logging-and-one-time-setup) | FND-011, FND-012 |
| AS-LOG-003 | Per-logger threshold | utils.logger / public | Test verified | [Logging](LOGGING.md#as-log-003--named-logger-level-adjustment) | — |
| AS-CFG-001 | INI input and layered reads | config.config / public | Runtime verified | [Configuration](CONFIGURATION.md#as-cfg-001--case-sensitive-ini-loading-and-layered-reads) | FND-006, FND-015 |
| AS-CFG-002 | Active-section and typed lookup | config.config / public | Runtime verified | [Configuration](CONFIGURATION.md#as-cfg-002--active-section-and-typed-lookup) | FND-005, FND-006 |
| AS-CFG-003 | Mutation and caller-owned serialization | config.config / public | Test verified | [Configuration](CONFIGURATION.md#as-cfg-003--in-memory-mutation-and-inherited-serialization) | — |
| AS-CFG-004 | Lazy singleton and independent parsers | config.config / public | Test verified | [Configuration](CONFIGURATION.md#as-cfg-004--lazy-process-local-manager-and-separate-parsers) | FND-013, FND-014 |
| AS-CFG-005 | Parameter default registry | config.params / public (module) | Test verified | [Configuration](CONFIGURATION.md#as-cfg-005--typed-parameter-defaults-and-registration) | FND-013 |
| AS-SVC-001 | Daemon-by-default thread wrapper | threading.thread / public | Source confirmed | [Lifecycle](SERVICE_LIFECYCLE.md#as-svc-001--python-thread-wrapper) | FND-010 |
| AS-SVC-002 | Cooperative loop lifecycle | threading.thread / public | Runtime verified | [Lifecycle](SERVICE_LIFECYCLE.md#as-svc-002--event-controlled-thread-loop) | FND-003 |
| AS-SVC-003 | Queue worker and stop signal | threading.worker / public | Runtime verified | [Lifecycle](SERVICE_LIFECYCLE.md#as-svc-003--worker-execution-and-cooperative-stop) | FND-002 |
| AS-SVC-004 | Pool and context manager | threading.worker / public | Runtime verified | [Lifecycle](SERVICE_LIFECYCLE.md#as-svc-004--queue-backed-pool-and-context-management) | FND-002, FND-004, FND-018 |
| AS-SVC-005 | Child-command/handle wrapper (impaired) | utils.console / public | Contradicted | [Lifecycle](SERVICE_LIFECYCLE.md#as-svc-005--child-command-and-process-handle-wrapper) | FND-001, FND-010, FND-018 |
| AS-EXP-001 | A/B parameter cycling | config.params / public | Test verified | [Experimentation](EXPERIMENTATION.md#as-exp-001--ordered-variant-cycling) | FND-005, FND-016 |
| AS-EXP-002 | Variant fallback through INI lookup | config.config / public | Runtime verified | [Experimentation](EXPERIMENTATION.md#as-exp-002--config-mediated-variant-fallback) | FND-005 |
| AS-COM-001 | Re-exports and aliasing | pali facade / public | Runtime verified | [Cross-cutting](CROSS_CUTTING.md#as-com-001--public-facade-and-flat-path-compatibility) | FND-009, FND-015, FND-018 |
| AS-COM-002 | Platform and default helpers | common/constants / primarily internal | Source confirmed | [Cross-cutting](CROSS_CUTTING.md#as-com-002--platform-and-default-value-helpers) | FND-001, FND-010 |
| AS-OTH-001 | Task hook and metadata | task.task / public | Runtime verified | [Cross-cutting](CROSS_CUTTING.md#as-oth-001--task-extension-and-ordering-metadata) | FND-008 |
| AS-OTH-002 | Pipeline and assembly | task.pipeline / public | Test verified | [Cross-cutting](CROSS_CUTTING.md#as-oth-002--serial-stages-and-concurrent-assembly) | FND-002, FND-008, FND-017 |
| AS-OTH-003 | Producer/consumer FIFO | utils.bbuffer / public | Runtime verified | [Cross-cutting](CROSS_CUTTING.md#as-oth-003--bounded-producerconsumer-fifo) | FND-003, FND-007 |
| AS-OTH-004 | Futures batch executor | threading.parallel / public (module) | Contradicted | [Cross-cutting](CROSS_CUTTING.md#as-oth-004--separate-futures-based-batch-execution) | FND-014 |

**Totals (21):** Logging 3; configuration 5; lifecycle 5; experimentation 2; shared 2; other 4. By headline status: runtime verified 10; test verified 6; source confirmed 3; contradicted 2; documented only, inferred and unverified 0 (individual claims may have those classifications).
