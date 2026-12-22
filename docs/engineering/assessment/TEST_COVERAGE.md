# Test coverage and behavioral verification

[Assessment index and revision](README.md). These results characterize the assessed revision, not a support matrix.

## Environment and results

CPython 3.10.12, Linux x86-64 (Ubuntu 22.04.5 LTS), C.UTF-8, standard-library unittest. Source was imported from the assessed checkout without using pre-existing build outputs, caches or global user settings. One subprocess and one disposable working directory per discovery group. Assertions enabled, bytecode output disabled, 90-second test timeout plus 5-second kill grace.

| Discovery group | Collected / reported run | Test bodies executed | Passed | Failures / errors | Skipped | Expected failures / unexpected successes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| tests/core | 11 | 11 | 11 | 0 / 0 | 0 | 0 / 0 |
| tests/docs_examples | 55 | 53 | 53 | 0 / 0 | 2 | 0 / 0 |
| tests/misc | 29 | 29 | 29 | 0 / 0 | 0 | 0 / 0 |
| **Source total** | **95** | **93** | **93** | **0 / 0** | **2** | **0 / 0** |
| Extracted-wheel tests/misc rerun | 29 | 29 | 29 | 0 / 0 | 0 | 0 / 0 |

Unittest includes skips in the reported run count. The docs tests skipped `test_close_method` (“Close test needs fix.”) and `test_manual_pool_creation_and_close` (“Manual pool management is not recommended, but should still work.”), both in `tests/docs_examples/test_thread_pool_examples.py`. The former would enqueue into an unstarted pool before close; it was not enabled. `tests/core/test_worker.py::test_simple` is a standalone function (not unittest-discovered); no manual demo scripts were executed. Core used about 80 seconds primarily because of workload sleeps/polls; no runtimes are benchmarking evidence.

## Reproduction commands

Run from the root of the assessed revision; use GNU timeout and an equivalent Python executable. The first two groups are equivalent to the discovery definitions in `tests.sh`; misc is additional. The release script is not a test command and was not executed.

```sh
repo=$PWD
for group in core docs_examples misc; do
  (
    set -eu
    d=$(mktemp -d)
    trap 'rm -rf -- "$d"' EXIT
    cd "$d"
    env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TMPDIR="$d" PYTHONPATH="$repo" \
      timeout -k 5s 90s /usr/bin/python -B -m unittest discover -v \
      -p '*.py' -s "$repo/tests/$group"
  ) || exit "$?"
done
```

Distribution smoke: build with already installed setuptools/wheel, extract the wheel to a private import path, run the packaged import tests outside the source tree. This is an installed-layout import check, not a test of pip resolution, publishing, site installation, or the full suite from a wheel. The sdist was built, not installed. Setuptools emitted its legacy setup/install warning.

```sh
(
  set -eu
  d=$(mktemp -d)
  trap 'rm -rf -- "$d"' EXIT
  mkdir "$d/src" "$d/run" "$d/tmp"
  git archive 14a73b7fbc2c47a9fe32318bc0b013e22ac78e2d \
    LICENSE README.md setup.py pali examples tests | tar -x -C "$d/src"
  cd "$d/src"
  env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TMPDIR="$d/tmp" \
    timeout -k 3s 30s /usr/bin/python -B setup.py -q sdist bdist_wheel
  unzip -q dist/pali-1.1.0-py3-none-any.whl -d "$d/install"
  cd "$d/run"
  env -i PATH=/usr/bin:/bin LC_ALL=C.UTF-8 TMPDIR="$d/tmp" PYTHONPATH="$d/install" \
    timeout -k 3s 30s /usr/bin/python -B -m unittest discover -v \
    -p '*.py' -s "$d/install/tests/misc"
)
```

## Qualitative coverage by implementation

No repository coverage configuration, coverage command or installed coverage module was found. No dependency was installed, and no module-level percentages are reported. In particular, a main-thread trace alone would be misleading for the worker-heavy modules.

| Implementation | Existing evidence | Limits |
| --- | --- | --- |
| config.config | `tests/core/test_config.py::test_config` tests singleton initialization, named vs DEFAULT precedence and inheritance in a real temporary INI. `tests/docs_examples/test_configuration_examples.py` covers file reads, type conversion, section changes, parameter defaults and in-memory writes. | No systematic malformed/permission errors, reread/deletion semantics, inherited serialization or registry/active-section concurrency. |
| config.params | Core checks registration and variant membership; `test_ab_testing_examples.py` includes serial order, small sets, disabled and mixed modes, distribution and typed fallback. | No empty-list exception, concurrent iterator, override-consumption, or unenforced variant typing contract assertions. |
| utils.logger | `test_logging_examples.py` writes and reads real temp files, captures module DEBUG and emits task messages. Teardown removes root handlers, resets flag and level; named logger levels can remain changed. | No truncation, repeat setup, directory/file failure, logging races, multiprocess behavior or cross-platform handler cleanup test. |
| threading.worker | `test_worker_pool.py` covers manual/context draining and single-worker FIFO; `test_wp_scale.py` runs real queues/threads with 3,000 task instances and repeated submissions; `test_tp_workers.py` covers lazy stop with crude sleep scheduling. Docs tests add constructor parameters, enqueue, state examples and non-negative count checks. | No reliable idle-worker join or no-consumer drain assertion; queue admission/close races, worker exceptions outside normal accounting and concurrent completion correctness not established. State examples do not demonstrate automatic state transitions. |
| threading.thread, utils.bbuffer | `test_bbuffer.py::test_thread_task_loop` and `test_bounded_buffer` exercise real callbacks and sleeping named producer/consumer loops. | Timing-dependent, no unnamed empty/full error, join-timeout ownership, repeated start/stop or failure recovery checks. |
| task.task, task.pipeline | `test_task.py::test_first`, quick-start and task examples cover subclassing/results/priority comparison. Pipeline examples cover stage order, shared records, stop-on-error, concurrent pipelines and real CSV/JSON writes. | Errors captured by a user-written safe-task example do not prove core Task failure propagation; not a stress test or proof of resource cleanup after every failure path. |
| utils.console, threading.parallel | Console import smoke only; no executor behavior test located. | No real process creation, timeout or platform stop handling asserted; no batch result/nonblocking/shutdown tests. |
| Package facade, common, constants | `tests/misc/test_imports.py` covers new and legacy import identity, exports and metadata. Defaults and platform helpers mostly exercised indirectly. | Colliding import forms and Python/OS differences not asserted; checkout and extracted wheel use same Linux interpreter. |

Integration boundaries: real stdlib SQLite in `test_database_task_reads_rows`; HTTP fake module/Mock in `test_fetch_task_handles_successful_requests`; synthetic filesystem and threads in other examples. The file hash example checks ordinary library use only. No external services were contacted. Temporary paths are generally context-managed or removed in tests; some global state and daemon workers can persist within a group until process exit. Timeouts bound the isolated runs; none expired. No test files or dependencies changed.

## Focused probes distinct from the suite

Use the same clean temporary directory/process envelope (with 10–20-second timeout) and import Pali from the checkout. The following observations are reproducible with tiny synthetic inputs; they are not new test cases in the repo.

| Probe inputs and calls | Observed |
| --- | --- |
| Seed temporary `pali.log`; `setup_logging()`; `setup_logging(log_file='second.log')`; log INFO and shut down Python logging | Initial text replaced, formatted entry present, alternate file absent. Separate fresh process with `log_file='missing/nested.log', log_level=logging.DEBUG` raised FileNotFoundError after root level changed. |
| Synthetic INI with `[DEFAULT]` option `X=9`, `[A]` option `old=yes`, and `[COMMON]` option `other=present`; `get_param('x')`, `get_param('other',section='A')`; switch to A and back to DEFAULT; overwrite input with only `[A]` and reread | Mixed-case and COMMON lookups returned None; switching back raised AssertionError; reread returned None and kept old. Calling inherited `get('X')` raised TypeError in a separate probe. |
| With two independent parsers of synthetic INI, pass `{}` to one; mutate `X` through that manager, serialize to `io.StringIO` | Managers shared default registry but not parser state; serialized output reflected mutation while second parser retained the original text. |
| Register X with base 0/int and enabled variants [1,2,3]; INI X=9; `get_param('X')` then underlying `Parameter.get_val()`; separate enabled empty list; then mixed-type list with arbitrary distribution | 9, then 2; StopIteration for empty; mixed types cycled in input order. |
| `ThreadTaskLoop().stop()`; `ProducerConsumer().pop_from_buffer()`; a Task subclass whose `_run` raises ValueError | Two AttributeErrors; the Task returned None and stayed NEW. Plain Task also instantiated. |
| Inject a Queue subclass whose `get` sets an Event before blocking. Start WorkerThread, wait for event, call stop, join briefly; then put a benign Task and join bounded | Alive after stop; then exited once queue received an item. A separate one-task ThreadPool run reported finished count zero. |
| `Console().run_command('synthetic')` | AttributeError before process creation. No child, signals or process kills executed. |
| Prime the singleton from a synthetic INI, import `pali.threading.parallel`, submit Event.set with blocking=False | Returned None after work completion. No timing or race-frequency measurement. |
| `importlib.import_module('pali.config')`; `from pali.config import Parameter`; compare to root package attribute | Implementation module returned, ImportError for Parameter, original root attribute still exposes Parameter. |

Temporary probe directories and distribution staging were removed on exit. Daemon activity from tests or probes was confined to the isolated test processes; no persistent services were started.
