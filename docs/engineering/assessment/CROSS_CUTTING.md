# Cross-cutting behavior and reusable infrastructure

[Assessment index and revision](README.md).

## Shared capabilities

### AS-COM-001 — Public facade and flat-path compatibility

**Runtime verified (collision); test verified (supported paths sampled).** Top-level exports and legacy module aliasing share class objects rather than adapter copies. `pali.config` and `pali.task` entries in `sys.modules` shadow real subpackages for some import forms; package attributes can still point to the original objects. Source: `pali/__init__.py:6–62`. Docs: [release notes, Notes for upgraders](../../../release_notes.txt). Tests: `tests/misc/test_imports.py::test_backward_compatibility_threadpool`, `test_submodule_access`, `test_all_export_list`. See [FND-009](FINDINGS.md#fnd-009), [FND-015](FINDINGS.md#fnd-015).

### AS-COM-002 — Platform and default-value helpers

**Source confirmed.** `pali.common` supplies version flags, OS booleans and stdlib Queue/queue alias to threads and buffers. `pali.constants` holds static INI and log defaults; no central bootstrap object wires config into logging automatically. Source: `pali/common.py:6–24`, `pali/constants.py:7–19`; default use in `pali/utils/logger.py:54–56`, `pali/config/config.py:28–35`. No dedicated helper tests. See [FND-001](FINDINGS.md#fnd-001), [FND-010](FINDINGS.md#fnd-010).

## Other capabilities

### AS-OTH-001 — Task extension and ordering metadata

**Runtime verified (base can be instantiated); test verified for ordinary subclasses.** Synchronous `Task.run()` calls `_run()`, discards its result and silently suppresses ordinary exceptions. Caller stores outputs/state on objects; exported state constants NEW/READY/RUNNING/WAITING/FINISHED are not automatically transitioned, and the setter takes arbitrary values. Default priority 1 (falsey input defaults); `__lt__` compares priority but the pool uses FIFO. Legacy abstract class declaration is ineffective on Python 3. Source: `pali/task/task.py:18–69`. Docs: [Tasks Guide](../../guide/tasks.md). Tests: `tests/core/test_task.py::test_first`, `tests/docs_examples/test_tasks_examples.py::test_task_priority_comparison`. See [FND-008](FINDINGS.md#fnd-008).

### AS-OTH-002 — Serial stages and concurrent assembly

**Test verified.** `Stage(name).run(data=None)` is the override hook. `Pipeline(name,stages,data)` iterates a list in order (not a linked list despite module description), sharing one data object and ignoring stage return values. Nonempty inputs are retained by reference; empty values use fresh containers. Stage state constants and `_next` are initialized but not orchestrated. A stage exception logs and stops later stages without an outward error result. `Assembly(name,pipelines,max_concurrent_pipelines)` creates a fresh pool on run (default five; pool falsey rules still apply), queues pipelines and closes it; not an OS lifecycle layer. Callers must isolate shared mutable inputs if pipelines run together. Source: `pali/task/pipeline.py:9–16,39–112`. Docs: [Architecture Guide, Pipeline and Assembly Model](../../guide/architecture.md). Tests: `tests/docs_examples/test_pipeline_examples.py::test_pipeline_runs_stages_and_shares_data`, `test_pipeline_error_handling_stops_on_failure`, `test_assembly_runs_multiple_pipelines`. See [FND-002](FINDINGS.md#fnd-002), [FND-008](FINDINGS.md#fnd-008), [FND-017](FINDINGS.md#fnd-017).

### AS-OTH-003 — Bounded producer/consumer FIFO

**Runtime verified (empty buffer exception path); test verified for named use.** `ProducerConsumer(buffer_size=None)` creates queue and two loop objects, injecting `produce`/`consume` callbacks. Default capacity 1000; independently start/stop each loop via flags. `add_to_buffer` / `pop_from_buffer` are nonblocking regardless of timeout constants; size is approximate, there is no drain protocol. With a name override, full drops the record and logs an error, empty returns None (debug text misleadingly says full); default `cname` typo instead raises during those paths. Reuses loop caveats; unpaced callbacks can spin. Source: `pali/utils/bbuffer.py:10–134`. Usage: `examples/bbuffer.py`. Test: `tests/core/test_bbuffer.py::test_bounded_buffer`. See [FND-003](FINDINGS.md#fnd-003), [FND-007](FINDINGS.md#fnd-007).

### AS-OTH-004 — Separate futures-based batch execution

**Contradicted (nonblocking claim runtime checked); source confirmed for result collection.** `pali.threading.parallel.ThreadPool(params,blocking=True,thread_count=None)` accepts (callable, identifier, positional args, keyword args) tuples. Uses `ThreadPoolExecutor` and gathers successful results by identifier in completion order (duplicates overwrite); exceptions log and are omitted. Falsey thread_count uses import-time `THREAD_POOL_CONCURRENCY` with fallback 32. Missing singleton config can fail import; an unregistered file setting supplies a string, not an executor-compatible integer. Even `blocking=False` waits on executor context exit before returning None; no future handles returned. Source and usage contract: `pali/threading/parallel.py:5–57`. No existing behavioral test located. See [FND-014](FINDINGS.md#fnd-014).

## Reliability, isolation and operational characteristics

- **Dependencies:** no production third-party import or framework integration found. Legacy examples may assume an external CLI, network or requests; several import obsolete `src` paths. The test HTTP integration is synthetic. See [architecture](CURRENT_ARCHITECTURE.md).
- **Shared state:** independent parser data, queues and task objects coexist with process-global root logging, singleton configuration, registry and alias table. Explicit input dicts/lists are sometimes retained, not copied. A lock protects singleton construction, Events signal loops/workers, and stdlib queues protect individual operations; none serializes compound transitions or guarantees coordinated shutdown. No interprocess state coordination was found.
- **Failure handling:** worker body logs exceptions, Task suppresses them silently and Pipeline stops at the failing stage. No shared failure result, transaction or recovery mechanism. File writes consist of logging and inherited parser serialization; Pali does not supply durable task/experiment storage. No atomic multi-operation guarantee; file opening can leave partial logging setup.
- **Privacy/process:** records and exception messages are not redacted and may contain app input. Paths are caller-controlled and file modes inherit OS/umask; no Pali permission override or encryption. INI is ordinary plaintext and arbitrary option names are exposed through parser APIs. No automatic data transmission by production code found; caller commands and task callbacks are outside that boundary. Console has no process-tree supervision; unverified platform-specific concerns are explicitly source-only.
- **Resources:** fixed pool workers, bounded pending and unused finished queues, loop plus queue for buffers, a handler held by root logging, in-memory command output (intended) and a cursor/list per variant object. Pool submission can block producers; loops need application pacing. There were no performance benchmarks or cross-platform resource measurements.
- **Maintainability:** two different ThreadPool interfaces exist. Subclass hooks, context manager and stdlib interop are simple to reuse; stale docstrings, version claims, aliases, deprecated `params.get_param`, `Event.isSet` and `Logger.warn` complicate contract discovery. See [findings](FINDINGS.md).
