# Application Examples

Pali can be applied to various real-world scenarios. Below are practical examples demonstrating how to use Pali for different types of applications.

## Example 1: Process Numbers in Parallel

```python
from pali import Task, ThreadPool

class SquareTask(Task):
    def __init__(self, number):
        super(SquareTask, self).__init__()
        self.number = number
        self.result = None
    
    def _run(self):
        self.result = self.number ** 2

numbers = list(range(100))
tasks = [SquareTask(n) for n in numbers]

with ThreadPool(8) as tpool:
    for t in tasks:
        tpool.append_task(t)

results = [t.result for t in tasks]
```

## Example 2: Fetch Multiple URLs Concurrently

Install the optional `requests` package and replace the illustrative URLs with reachable endpoints.

```python
from pali import Task, ThreadPool
import requests

class FetchTask(Task):
    def __init__(self, url):
        super(FetchTask, self).__init__()
        self.url = url
        self.response = None
        self.error = None
    
    def _run(self):
        try:
            response = requests.get(self.url, timeout=5)
            response.raise_for_status()
            self.response = response
        except Exception as e:
            self.error = e

urls = ['https://api.example.com/data1', 'https://api.example.com/data2']
tasks = [FetchTask(url) for url in urls]

with ThreadPool(10) as tpool:
    for t in tasks:
        tpool.append_task(t)

for t in tasks:
    if t.error:
        print(f"Failed: {t.url}")
    else:
        print(f"Success: {t.url} - {len(t.response.content)} bytes")
```

## Example 3: ETL Pipeline

Create an `input.csv` file with a `Name` column before running this example.

```python
from pali import Pipeline, Stage
import csv
import json

class ExtractStage(Stage):
    def run(self, data):
        rows = []
        with open(data['input_file']) as f:
            for row in csv.DictReader(f):
                rows.append(row)
        data['raw'] = rows

class TransformStage(Stage):
    def run(self, data):
        transformed = [{'name': row['Name'].upper()} for row in data['raw']]
        data['transformed'] = transformed

class LoadStage(Stage):
    def run(self, data):
        with open(data['output_file'], 'w') as f:
            json.dump(data['transformed'], f)

pipeline = Pipeline(
    "ETL",
    stages=[ExtractStage("extract"), TransformStage("transform"), LoadStage("load")],
    data={'input_file': 'input.csv', 'output_file': 'output.json'}
)
pipeline.run()
```

## Example 4: Simulated I/O Workload

```python
from pali import Task, ThreadPool
import time
import random

class StressTask(Task):
    def __init__(self, task_id):
        super(StressTask, self).__init__()
        self.task_id = task_id
        self.duration = None
    
    def _run(self):
        # Simulate variable waiting time
        self.duration = random.uniform(0.1, 2.0)
        time.sleep(self.duration)

# Create 1000 stress tasks
tasks = [StressTask(i) for i in range(1000)]

# Process with 50 concurrent threads
with ThreadPool(50) as tpool:
    for t in tasks:
        tpool.append_task(t)

print(f"Total tasks: {len(tasks)}")
print(f"Avg duration: {sum(t.duration for t in tasks) / len(tasks):.2f}s")
```

---

## Producer-Consumer and Thread Task Loops

[bbuffer.py](../../examples/bbuffer.py) demonstrates a named
`ProducerConsumer` subclass and a custom `ThreadTaskLoop`. From the
repository root, run `python -B -m examples.bbuffer` in a checkout (it
writes or truncates `pali.log` in the current directory). The buffer
producer waits one second per iteration; the consumer waits two seconds
and logs records. The separate timestamp producer is a daemon and the
script does not explicitly stop it.

`ProducerConsumer.start()` starts one producer and one consumer by
default. Override `produce()` and `consume()` and give the subclass a
nonempty `NAME`: unnamed instances can raise `AttributeError` on the
full/empty paths. Queue operations are nonblocking: for a named instance
a full buffer drops the record and an empty buffer returns `None`.
Stopping the loops does not drain the buffer.

`Thread` wraps the standard thread class and defaults to daemon mode.
`ThreadTaskLoop` runs `_task()` repeatedly while its switch is on; the
default constructor sets the switch but does not start the thread.
Callbacks should return promptly and handle their own errors; the loop
does not catch callback exceptions. `stop()` clears the switch, joins
for up to three seconds, then discards its thread reference even if the
callback is still running. Calling it before `start()` can raise
`AttributeError`. Do not treat it as proof of shutdown or restart while
an earlier callback may still be active.

## Other Utilities and Legacy Scripts

- **Console:** `from pali import Console` works, but `Console.run_command()`
  fails before launching because it calls missing `common.is_windows()`.
  Even if that check were fixed, the positive-timeout path invokes
  helper methods with incompatible arguments. Process control and
  cross-platform behavior are not verified.
- **Executor helper:** `pali.threading.parallel.ThreadPool` is a separate
  function, not the task pool. Importing it reads `THREAD_POOL_CONCURRENCY`
  via the configuration singleton (which requires its configuration file).
  If using the configured value, register it as an integer before import:
  an unregistered INI value is a string. The function accepts
  `(callable, identifier, args, kwargs)` entries and returns successful
  results keyed by identifier. `blocking=False` returns `None` but still
  waits for executor shutdown.
- **Shared utilities:** `pali.common` exposes the standard queue module
  and platform flags; those flags do not imply tested platform support.
  `pali.constants` contains defaults used by configuration and logging,
  not a separate configuration service.
- **Legacy examples:** [party.py](../../examples/party.py),
  [stock.py](../../examples/stock.py), and [ovftool.py](../../examples/ovftool.py)
  import the old `src` package and are not runnable as shipped. The stock
  and OVF scripts also depend on external services or tools. Use the
  examples above for current imports and patterns.
