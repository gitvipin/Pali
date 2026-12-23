# Known issues

This register tracks the retained behavior relevant to Pali 2.0. The
[v1.1.0 assessment](engineering/assessment/README.md) is the historical
evidence, not a claim that all cases were retested. **Verified** means the
assessment observed the behavior at runtime or in a test; **source** means
the behavior follows from inspection; **risk** marks an outcome not
reproduced. Update the disposition and evidence here as issues are resolved
or reclassified. No resolution release is scheduled.

## Workers and task pools

| Component and issue | Evidence, behavior and impact | Workaround | Disposition and reference |
| --- | --- | --- | --- |
| `WorkerThread`: idle stop | **Verified:** `stop()` sets a flag but does not wake an idle blocking queue read. An already-waiting worker can consume one more item; the flag is not a liveness check. | Do not treat `stop()` as a join. For a directly managed worker with its own queue, a benign wake-up task can unblock it; use a bounded join and check liveness. | Deferred. [FND-002](engineering/assessment/FINDINGS.md#fnd-002), [AS-SVC-003](engineering/assessment/SERVICE_LIFECYCLE.md#as-svc-003--worker-execution-and-cooperative-stop) |
| `WorkerPool` and `ThreadPool`: shutdown | **Source:** `close()` waits for queue accounting then requests stops, but neither closes admission nor joins workers. **Risk:** work queued without active consumers or work that never accounts for completion can block close indefinitely. | Start consumers before relying on drain, stop producers before closing, and ensure submitted work finishes. Use an executor with an explicit shutdown contract if worker termination is required. | Deferred. [FND-002](engineering/assessment/FINDINGS.md#fnd-002) |
| `WorkerPool` and `ThreadPool`: finished task tracking | **Verified:** ordinary workers never populate the queue that `finished()` counts; completed work can still report zero. `remaining()` measures approximate queue depth, not work in flight. | Record completion and outcome in application-owned state with appropriate synchronization. | Deferred. [FND-004](engineering/assessment/FINDINGS.md#fnd-004) |

**Open design question:** The long-term direction of the retained custom
`ThreadPool` remains under evaluation, including whether to reuse Python's
standard executor behind or instead of its task-based interface. This is
not a retirement or redesign commitment.

## Tasks and pipelines

| Component and issue | Evidence, behavior and impact | Workaround | Disposition and reference |
| --- | --- | --- | --- |
| `Task`: exception suppression | **Verified:** base `run()` suppresses ordinary exceptions from `_run()` without reporting an error or returning a result. Return from `run()` does not imply success. | Record results and errors explicitly inside application task code. | Deferred. [FND-008](engineering/assessment/FINDINGS.md#fnd-008) |
| `Task`: lifecycle state | **Verified/source:** the observed failing task stayed `NEW`; base execution does not manage transitions, and the setter does not validate them. Python 3 also permits constructing the base class despite the abstractness docstring. | Implement `_run()` in a subclass; track progress and outcome explicitly rather than treating `state` as a managed lifecycle. | Deferred; future state contract undecided. [FND-008](engineering/assessment/FINDINGS.md#fnd-008), [AS-OTH-001](engineering/assessment/CROSS_CUTTING.md#as-oth-001--task-extension-and-ordering-metadata) |
| `Pipeline` and `Assembly`: failure visibility | **Test verified:** a raising stage is logged and later stages are skipped. **Source:** neither pipeline return nor assembly queue drain provides an aggregate success result. | Record failures in each pipeline's application-owned data and inspect outcomes separately from completion; monitor pipeline error logs. | Deferred. [FND-008](engineering/assessment/FINDINGS.md#fnd-008), [AS-OTH-002](engineering/assessment/CROSS_CUTTING.md#as-oth-002--serial-stages-and-concurrent-assembly) |
| `Stage` and `Pipeline`: progress metadata | **Source:** the implementation iterates a sequence, not the linked list described in the module docstring, and does not maintain stage state or next pointers. | Do not use those internal fields to observe progress. | Deferred documentation discrepancy; ordered iteration itself is not a defect. [FND-017](engineering/assessment/FINDINGS.md#fnd-017) |

## Loop and buffer lifecycle

| Component and issue | Evidence, behavior and impact | Workaround | Disposition and reference |
| --- | --- | --- | --- |
| `ThreadTaskLoop`: stop before start | **Verified:** stopping an unstarted loop raises `AttributeError` while trying to log a missing instance name. | Call `stop()` only after a successful start; track lifecycle in the caller. | Deferred. [FND-003](engineering/assessment/FINDINGS.md#fnd-003) |
| `ThreadTaskLoop`: restart | **Source:** after stop the event stays clear, so `start()` alone starts no callback work. A failed thread start can also leave the stored reference set and block a subsequent start. | Prefer a fresh instance after confirmed termination. For intentional reuse, confirm the old callback and thread have exited before calling `switch_on()` and `start()`. | Deferred lifecycle limitation; no automatic restart contract. [AS-SVC-002](engineering/assessment/SERVICE_LIFECYCLE.md#as-svc-002--event-controlled-thread-loop), [FND-003](engineering/assessment/FINDINGS.md#fnd-003) |
| `ThreadTaskLoop`: timeout and overlap | **Source:** stop discards the thread reference after a bounded join even if the callback is running. **Risk:** re-enabling the switch can overlap an old loop with a new thread. | Bound and pace callbacks, and use application-owned coordination to confirm shutdown before restarting; do not treat return from stop as proof of exit. | Deferred; overlap was not reproduced. [FND-003](engineering/assessment/FINDINGS.md#fnd-003) |
| `ProducerConsumer`: class name on error paths | **Verified** for empty buffer, **source** for full buffer/default callbacks: the default name accesses a misspelled attribute and can raise `AttributeError` instead of following the normal empty/full handling. | Set a nonempty `NAME` in a subclass (or override `cname`) and implement the producer/consumer callbacks as needed. The loop limitations above still apply. | Deferred. [FND-007](engineering/assessment/FINDINGS.md#fnd-007), [AS-OTH-003](engineering/assessment/CROSS_CUTTING.md#as-oth-003--bounded-producerconsumer-fifo) |

## Imports and other deferred findings

| Component and issue | Evidence, behavior and impact | Workaround | Disposition and reference |
| --- | --- | --- | --- |
| `pali.config` and `pali.task`: legacy alias collisions | **Verified/source:** legacy module aliases shadow subpackages for some import forms; for example, `from pali.config import Parameter` can fail. | Prefer root exports such as `from pali import Parameter, Task`, or import specific implementation modules. | Deferred; unrelated aliases remain. [FND-009](engineering/assessment/FINDINGS.md#fnd-009) |
| `ConfigManager`: sections and rereads | Switching back to DEFAULT now works, and `read()` returns successfully read filenames. `[COMMON]` remains an ordinary section; inherited `get()` still takes a section and option. Rereads merge and can retain removed keys. | Use a fresh parser for replacement. | Section switching and read return fixed in P2-002; standard merge behavior retained. [FND-006](engineering/assessment/FINDINGS.md#fnd-006) |
| `ConfigManager` and parameter registry: shared state | Omitted and `None` registries still share global state; supplied mappings share only when passed by reference to multiple managers. The singleton retains its initial successful path. | Pass a separate dictionary (including an empty one) to isolate registrations. Avoid unsynchronized shared mutations. | Empty-registry handling fixed in P2-002; intentional sharing retained. [FND-013](engineering/assessment/FINDINGS.md#fnd-013) |
| Parameter variants: fallback and serial selection | Configured overrides no longer advance the fallback cursor. Actual fallback reads with empty enabled variants still raise; cycling is by list position, not by cohort or configured distribution. | Use nonempty enabled variants and application-owned cohort policy if needed. | Eager fallback fixed in P2-002; serial cycling retained. [FND-005](engineering/assessment/FINDINGS.md#fnd-005), [FND-016](engineering/assessment/FINDINGS.md#fnd-016) |
| Logging: append, initialization and concurrency | **Fixed in P2-003:** file handlers append; failed setup preserves logger configuration; setup and cleanup are serialized in-process. Standard file handlers still do not coordinate writes or rotation across processes. | Coordinate shared-file logging in the application, or use separate outputs. | In-process defects resolved; multiprocess coordination deferred. [FND-011](engineering/assessment/FINDINGS.md#fnd-011), [FND-012](engineering/assessment/FINDINGS.md#fnd-012) |
| Platform coverage | **Test limitation:** Ubuntu CI does not certify macOS or Windows. | Validate on your deployment platform. | Runtime floor and obsolete example imports addressed; platform limits remain. [FND-010](engineering/assessment/FINDINGS.md#fnd-010) |
| Regression coverage: shutdown and completion | **Test limitation:** two ThreadPool documentation tests remain skipped (close and manual pool management). Import discovery includes misc tests, but the skipped scenarios and permissive completion assertions do not prove reliable shutdown or counting. | Use targeted lifecycle checks for application workloads. | Discovery addressed since assessment; remaining coverage limits deferred. [FND-018](engineering/assessment/FINDINGS.md#fnd-018) |

Configuration source layering, automatic reload and file watching,
parameter range validation, advanced variant selection, detached service
lifecycle management, scoped logging, and advanced logging coordination
remain outside the 2.0 release scope.

For retired interfaces and the Python floor, see the
[migration guide's assessment disposition](MIGRATION_2.0.md#assessment-disposition).
