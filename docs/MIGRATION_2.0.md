# Migrating from Pali 1.x to 2.0

These are planned changes for Pali 2.0. The development branch still carries
version 1.2.0 until the separate release version bump.

## Replace Console with subprocess

`pali.Console`, `pali.utils.Console`, `pali.console`, and
`pali.utils.console` are removed without a replacement Pali abstraction.
Pass an argument list to [`subprocess.run`](https://docs.python.org/3/library/subprocess.html#subprocess.run)
for synchronous calls:

```python
import subprocess
import sys

result = subprocess.run(
    [sys.executable, "-c", "print('ready')"],
    capture_output=True,
    text=True,
    check=True,
    timeout=10,
)
print(result.stdout.strip())
```

Handle `subprocess.CalledProcessError` for nonzero exits,
`subprocess.TimeoutExpired` for timeouts, and `OSError` for launch failures.
Use `subprocess.Popen` when you need streaming or explicit process lifetime
management; the application owns cleanup policy.

## Replace the parallel executor helper

The function `pali.threading.parallel.ThreadPool` and its module are removed.
Use [`concurrent.futures.ThreadPoolExecutor`](https://docs.python.org/3/library/concurrent.futures.html#concurrent.futures.ThreadPoolExecutor).
Replace `thread_count` (or the helper's implicit `THREAD_POOL_CONCURRENCY`
lookup) with an explicit integer `max_workers` if you need a fixed limit.
For the old `(callable, identifier, args, kwargs)` input shape, keep the
identifier next to its future:

```python
from concurrent.futures import ThreadPoolExecutor, as_completed

jobs = [(pow, "square", (5, 2), {})]
with ThreadPoolExecutor(max_workers=4) as executor:
    identifiers = {
        executor.submit(function, *args, **kwargs): identifier
        for function, identifier, args, kwargs in jobs
    }
    results = {
        identifiers[future]: future.result()
        for future in as_completed(identifiers)
    }
assert results == {"square": 25}
```

Unlike the helper, this example propagates job exceptions. To keep successful
results only, handle exceptions per future and record failures explicitly.
Leaving the context waits for pending work. To submit without waiting, keep
the executor and futures alive outside a short-lived context and arrange
explicit shutdown; `shutdown(wait=False)` does not stop running jobs or let
the process exit before pending futures finish.

The task-based `pali.ThreadPool` (`pali.threading.worker.ThreadPool` and
legacy `pali.worker.ThreadPool`) is retained unchanged.

## Upgrade to Python 3.10 or later

Upgrade the interpreter used for installation, development, deployment,
and CI, then recreate the virtual environment and reinstall Pali. The new
metadata excludes Python versions below 3.10. If you cannot upgrade yet,
keep your existing tested 1.x version pinned; do not assume 1.x supports
every older runtime.

## Assessment disposition

The historical [v1.1.0 assessment](engineering/assessment/README.md) remains
unchanged in substance. Retirement supersedes the Console
([FND-001](engineering/assessment/FINDINGS.md#fnd-001)) and executor
([FND-014](engineering/assessment/FINDINGS.md#fnd-014)) findings. The explicit
runtime floor addresses the Python-version portion of
[FND-010](engineering/assessment/FINDINGS.md#fnd-010); it does not certify OS
compatibility. See [Known Issues](KNOWN_ISSUES.md) for retained limitations.
