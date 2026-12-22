# Findings

[Assessment index, evidence and severity definitions](README.md). Counts use one category and severity per record. High confidence refers to the stated evidence, not a claim about incident frequency. Runtime probes are summarized in [Test Coverage](TEST_COVERAGE.md); none use real configs, credentials or process targets.

## FND-001

**Console cannot launch commands.** Confirmed defect · **High** · high confidence · AS-SVC-005, AS-COM-002. `Console().run_command('synthetic')` raises AttributeError on the nonexistent `common.is_windows` before reaching Popen (`pali/utils/console.py:50,66–83`; `pali/common.py:13–24`). Current entry point is unusable even for a valid local command. Additional timeout-signature and direct-child cleanup concerns are source confirmed only (lines 53–64, 85–108); no spawned command or signal tested. **Runtime verified** for primary defect.

## FND-002

**Pool drain does not guarantee that workers exit.** Concurrency risk · **High** · high confidence for observed idle behavior, moderate for broader hang scenarios · AS-SVC-003/004, AS-OTH-002. `WorkerThread.stop` cannot interrupt blocking get; `WorkerPool.close` waits for queue accounting then sets flags, not joining workers (`pali/threading/worker.py:31–82,102–111`). A queue instrumented to signal entry to get showed its idle worker alive after stop and a bounded join; delivering a benign task let it exit. Potential unbounded close if queued work cannot drain (e.g., close before starting); no intentionally hanging run. Concurrent admission/close and exception paths outside normal accounting were not stress-tested. **Runtime verified** for idle stop; **source confirmed** for close mechanism and unresolved hang scenarios.

## FND-003

**Loop stop is not a reliable liveness boundary.** Confirmed defect · **Medium** · high confidence · AS-SVC-002, AS-OTH-003. On an unstarted loop, `stop()` references nonexistent `self.__name__` (observed AttributeError). On a long-running callback it drops the thread reference after a bounded join without checking whether the worker exited; a switch-on plus new start could overlap with the old loop. `pali/threading/thread.py:83–112`. **Runtime verified** for unstarted stop; **source confirmed** for timed join behavior, overlap not reproduced.

## FND-004

**Completion counter does not report completed work.** Confirmed defect · **Medium** · high confidence · AS-SVC-004. The documented [finished API](../../guide/thread-pool.md#finished) reads the size of a queue never populated by ordinary workers (`pali/threading/worker.py:19–20,58–63,97–98,117–118`). A one-task context exits with `finished() == 0`; the existing test allows zero. Users cannot use it to account for completed work. **Runtime verified** for normal pool path; custom private-queue mutation not assessed.

## FND-005

**Eager A/B fallback can consume a variant or fail a valid INI lookup.** Confirmed defect · **Medium** · high confidence · AS-CFG-002, AS-EXP-001/002. `pali/config/config.py:75–83` evaluates `get_val` before invoking the parser getter. With sequence [1, 2, 3] and INI value 9, lookup returned 9 and the next direct selection returned 2. An enabled empty list raises StopIteration on direct access (`pali/config/params.py:39–56`), which by the same call order affects even overridden lookups. Impacts callers mixing variant defaults and INI. **Runtime verified** for cursor advancement and empty direct access; no concurrent assignment tested.

## FND-006

**Section and reread semantics differ from selected examples/docstrings.** Documentation discrepancy · **Medium** · high confidence · AS-CFG-001/002. `read` docstring claims copying common values, but synthetic `[COMMON]` stayed separate; `[DEFAULT]` inheritance is real. Guide's [active-section shorthand](../../guide/configuration.md#working-with-sections) does not match inherited `get(section, option)` (TypeError observed). Switching from a named section back to DEFAULT raises AssertionError, and reread preserved a removed option and returned None. `pali/config/config.py:39–83`. Consequence: state can be stale, and alternate read APIs are not interchangeable. **Runtime verified** for synthetic file and section cases; not a malformed-input survey.

## FND-007

**Unnamed producer/consumer error paths raise unexpectedly.** Confirmed defect · **Medium** · high confidence · AS-OTH-003. `ProducerConsumer().pop_from_buffer()` on empty FIFO raises AttributeError because default `cname` resolves a misspelled attribute. Full buffer and default callbacks also reference it (`pali/utils/bbuffer.py:14,41–55,91–128`). Named subclass in core tests does not exercise this default. **Runtime verified** for empty path; full path source confirmed.

## FND-008

**Task and pipeline success cannot be inferred from return or completion.** Reliability risk · **High** · high confidence · AS-LOG-001, AS-OTH-001/002. `Task.run` suppresses ordinary callback failures without logging or changing state; a synthetic raising subclass returned None in NEW state; `Task()` also instantiates under Python 3 despite the abstractness docstring. Pipeline logs then breaks and returns through the same interface; existing `test_pipeline_error_handling_stops_on_failure` checks later stages are not run. `pali/task/task.py:6–9,18–20,32–64`, `pali/task/pipeline.py:74–85`. Caller following task completion only may miss failure. **Runtime verified** for Task, **test verified** for pipeline stop; no claim about arbitrary overrides.

## FND-009

**Legacy alias entries shadow real subpackages.** Compatibility limitation · **Medium** · high confidence · AS-COM-001. `from pali.config import Parameter` raises ImportError although `pali/config/__init__.py:5–11` exports it. `importlib.import_module('pali.config')` returns the config implementation while the root attribute has the package export; analogous shadowing in `pali.task` (`pali/__init__.py:36–44`). Other old/new imports do work and pass tests, so the discrepancy is limited to untested forms. **Runtime verified** for recorded imports on CPython 3.10.

## FND-010

**Supported runtime and OS claims exceed verified compatibility.** Compatibility limitation · **Medium** · high confidence for packaging/source facts · AS-SVC-001/005, AS-COM-002. [README Requirements](../../../README.md#requirements) and installation guide claim Python 2.7+/3.4+; setup classifies Python 2 and OS independent, but mandatory `configparser` is not in stock Python 2 under that name, no backport is declared, and generated wheel is Python 3-tagged. Several checked-in illustrative scripts still import `src` (e.g. `examples/party.py:16–19`), and Console has not passed either platform branch. Possible import/use failures depending on runtime/install form. **Source confirmed** plus **runtime verified** for Linux build/smoke only; Python 2, early Python 3 and Windows/macOS not executed.

## FND-011

**Logging setup truncates and partially mutates host state on failure.** Resource management issue · **Medium** · high confidence · AS-LOG-002. Write-mode FileHandler replaces old file contents at first setup in each process. Setting a path with a missing nested parent caused open failure after root level changed (`pali/utils/logger.py:54–68`). Existing handlers are not reconciled and no Pali teardown or retention is provided. Consequently restarts can discard records and failed setup can affect host logging. **Runtime verified** with temporary paths in a private process; real files not touched.

## FND-012

**Concurrent setup and multiprocess file behavior are not coordinated.** Concurrency risk · **Medium** · moderate confidence in manifestations · AS-LOG-002. `LOG_SETUP_DONE` check/set surrounds unsynchronized file and handler operations, and directory creation is check-then-create (`pali/utils/logger.py:17–28,50–68`). Threads could see an unset guard concurrently, or processes open/truncate the same file without coordination. No loss frequency, exploitability or cross-process guarantees established. **Source confirmed** for mechanism; duplicate handlers, directory races and lost records are **inferred**, not reproduced.

## FND-013

**Configuration instance isolation is partial.** Architectural limitation · **Medium** · high confidence · AS-CFG-004/005. Parser state is per instance, but a falsey override map aliases the registry; truthy maps are kept by reference. First successful singleton path wins and the lock does not cover subsequent mutable reads/writes (`pali/config/config.py:17–37,75–116`; `pali/config/params.py:5–7,22,59–64`). Two direct parsers with an empty map/default shared registry, but writing one parser did not modify the other's INI data. Registry changes and global active-section changes may affect other consumers. **Runtime verified** for shared defaults vs parser separation; races untested.

## FND-014

**Executor's nonblocking option still waits.** Confirmed defect · **Medium** · high confidence · AS-OTH-004, AS-CFG-004. With the singleton primed from a synthetic INI, `parallel.ThreadPool` with `blocking=False` returned None and the submitted event-setting work had finished. Returning inside executor's context waits during shutdown by stdlib contract, contrary to the function docstring (`pali/threading/parallel.py:17,20–30,39–57`). Missing singleton prerequisites or string-valued thread count can independently prevent normal use; those are source-only observations. **Runtime verified** for reported invocation; no timing benchmark.

## FND-015

**Small stdlib-based, composable toolkit with tested entry points.** Positive architectural characteristic · **Informational** · high confidence · AS-COM-001, AS-LOG-001, AS-CFG-001. Source shows thin delegation to stdlib and explicit invocation boundaries; existing source and extracted-wheel import checks pass for sampled paths. Real temporary INI, file logging, pipelines and worker workloads are exercised, without a runtime framework or service. See `pali/__init__.py:6–44`, `setup.py:12–27`, [Test Coverage](TEST_COVERAGE.md). **Test verified** for those entry points only; does not guarantee full compatibility or operational isolation.

## FND-016

**Even selection is by list position, not cohort or configurable distribution.** Observed operational limitation · **Informational** · high confidence · AS-EXP-001. `ab_distribution` is stored but not consulted; list order and serial calls drive outcomes even with an arbitrary distribution value and variants of a different type from the base (observed). Unit checks demonstrate serial cycling. `pali/config/params.py:24–64`, [Distribution Strategies](../../guide/ab-testing.md#distribution-strategies). Results cannot be interpreted as traffic allocation without knowing how calls occur. **Test and runtime verified** for serial usage; concurrent cursor behavior not asserted. This is not a finding about a missing full experiment platform.

## FND-017

**Pipeline internals do not use the documented linked list.** Documentation discrepancy · **Low** · high confidence · AS-OTH-002. Module docstring describes a linked list; `Pipeline._run` iterates the supplied stage sequence and does not update `_next` or stage state (`pali/task/pipeline.py:9–16,45–85`). Observers should not depend on those fields for progress; serial order itself is real. **Source confirmed** for structure; order **test verified**.

## FND-018

**Green suites do not establish shutdown, process execution or all imports.** Test coverage limitation · **Medium** · high confidence · AS-SVC-004/005, AS-COM-001. `tests.sh:3–7` omits misc tests and has no early failure handling; two docs shutdown scenarios are skipped, and `test_finished_method` accepts zero. Import checks do not execute Console commands or check all subpackage exports. Details and measured counts in [Test Coverage](TEST_COVERAGE.md). **Test verified** for observed pass/skip results, **source confirmed** for test scope. No statement about unseen downstream tests.

## Totals

18 findings: Critical 0, High 3, Medium 12, Low 1, Informational 2. By category: confirmed defect 6; concurrency risk 2; documentation discrepancy 2; compatibility limitation 2; reliability risk 1; resource management issue 1; architectural limitation 1; positive architectural characteristic 1; observed operational limitation 1; test coverage limitation 1.
