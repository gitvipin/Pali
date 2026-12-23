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
| `ConfigManager`: sections and rereads | **Verified:** `[COMMON]` is not inherited like `[DEFAULT]`; inherited `get` needs section and option, switching back to DEFAULT can assert, and reread can retain removed keys. | Use explicit sections and a fresh parser when a clean reload is needed. | Deferred in this workstream. [FND-006](engineering/assessment/FINDINGS.md#fnd-006) |
| `ConfigManager` and parameter registry: shared state | **Verified** for shared default registry vs per-instance parser data; **source/risk** for mutation interactions. The singleton retains its initial successful path; instance maps may be shared by reference. | Use direct instances with separately owned, nonempty parameter maps where isolation is required. Avoid unsynchronized shared mutations. | Deferred in this workstream. [FND-013](engineering/assessment/FINDINGS.md#fnd-013) |
| Parameter variants: eager fallback and serial selection | **Verified:** an INI override can still advance the fallback cursor; enabled empty variants fail on direct access. Sequential cycling is by list position, not by cohort or configured distribution. | Avoid mixing enabled variant fallback with overridden keys; use nonempty variants and application-owned cohort policy if needed. | Eager fallback deferred; serial cycling is a current design limitation, not a cohort defect. [FND-005](engineering/assessment/FINDINGS.md#fnd-005), [FND-016](engineering/assessment/FINDINGS.md#fnd-016) |
| Logging: file truncation and partial setup | **Verified:** first setup uses write mode; failed open can leave root level changed. **Risk:** concurrent setup or multiple processes using one file can race or lose records. | Configure standard logging in the application when preservation or coordinated output is required; avoid sharing Pali's output path across processes. | Deferred in this workstream. [FND-011](engineering/assessment/FINDINGS.md#fnd-011), [FND-012](engineering/assessment/FINDINGS.md#fnd-012) |
| Legacy examples and platform coverage | **Source/test limitation:** some standalone scripts use obsolete `src` imports; Ubuntu CI does not certify macOS or Windows. | Use the [current guide examples](guide/examples.md) and validate on your deployment platform. | Runtime floor addressed; example and platform limits remain. [FND-010](engineering/assessment/FINDINGS.md#fnd-010) |
| Regression coverage: shutdown and completion | **Test limitation:** import discovery now includes misc tests, but skipped shutdown scenarios and permissive completion assertions do not prove reliable shutdown or counting. | Use targeted lifecycle checks for application workloads. | Discovery addressed since assessment; remaining coverage limits deferred. [FND-018](engineering/assessment/FINDINGS.md#fnd-018) |

For retired interfaces and the Python floor, see the
[migration guide's assessment disposition](MIGRATION_2.0.md#assessment-disposition).
