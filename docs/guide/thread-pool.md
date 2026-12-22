# Thread Pool Guide

ThreadPool is the core component of Pali. It manages a pool of worker threads that execute tasks concurrently.

## Overview

A ThreadPool maintains a queue of tasks and assigns them to available worker threads. This allows you to process multiple tasks in parallel without manually managing individual threads.

### Key Components

- **ThreadPool**: Manages the pool of worker threads
- **WorkerThread**: Individual thread that executes tasks
- **Task Queue**: Queue that holds pending tasks

## Creating a Thread Pool

### Basic Usage

```python
from pali import ThreadPool

# Given task1 and task2, each with a run() method:
tpool = ThreadPool(4)
tpool.start()
try:
    tpool.append_task(task1)
    tpool.append_task(task2)
finally:
    tpool.close()
```

# Create a thread pool with 4 worker threads
tpool = ThreadPool(4)

# Add tasks
tpool.append_task(task1)
tpool.append_task(task2)

# Don't forget to stop the pool!
tpool.close()
```

### Using Context Manager (Recommended)

The context manager calls `start()` on entry and `close()` on exit:

```python
from pali import ThreadPool

tasks = [MyTask(i) for i in range(10)]

with ThreadPool(4) as tpool:
    for task in tasks:
        tpool.append_task(task)
# Pool is automatically closed here
```

## ThreadPool Parameters

### `max_threads` (optional)

The number of worker threads to create (default: 10).

```python
# Single-threaded processing
with ThreadPool(1) as tpool:
    pass

# Multi-threaded processing
with ThreadPool(10) as tpool:
    pass
```

**Note**: More threads don't always mean faster processing. Consider:
- Number of CPU cores on your system
- Whether tasks are CPU-bound or I/O-bound
- System memory available

**Guidelines:**
- **I/O-bound tasks** (network, database): Tune concurrency against latency and service limits.
- **CPU-bound Python code**: On GIL-enabled CPython, more threads do not generally speed up pure Python computation.

### `max_queue_size` (optional)

Maximum number of tasks that can be queued at once (default: 3000).

```python
with ThreadPool(4, max_queue_size=5000) as tpool:
    pass
```

### `verbose` (optional)

Enable debug logging for detailed thread activity (default: False).

```python
with ThreadPool(4, verbose=True) as tpool:
    pass
```

This will log thread operations such as taking tasks from the queue.

## ThreadPool Interface

### `append_task(task)`

Add a task to the thread pool for processing.

```python
tpool.append_task(my_task)
```

Submission blocks when the queue is full. Workers dequeue in FIFO order,
but execution and completion order may differ.

### `close()`

Waits for queue accounting to drain, then requests that daemon workers
stop. It does not join them or wake an idle worker blocked on a queue read.
It does not cancel running work. Start the pool before submitting work,
stop submitting before closing, and do not reuse the same workers after
close. Closing can block indefinitely if unprocessed work cannot drain.

### `remaining()`

Get the approximate number of queued tasks, excluding work already dequeued by workers.

```python
pending = tpool.remaining()
print(f"Tasks waiting: {pending}")
```

### `finished()`

Returns the size of the finished queue. The built-in workers do not add
anything to that queue, so this is normally zero even after tasks run.
Keep task references and record results or errors on each task instead.

### `get_workers()`

Get a list of all worker threads.

```python
workers = tpool.get_workers()
print(f"Number of workers: {len(workers)}")
```

## Task Lifecycle

Workers invoke each task’s `run()` method. The base `Task` starts in
`NEW`; neither the pool nor `Task.run()` updates its state. Pool exit
means the queue was drained, not that every task succeeded. See the
[Tasks Guide](tasks.md#task-lifecycle).

# ... in worker thread ...
# t.state becomes Task.READY
# t.state becomes Task.RUNNING
# t.state becomes Task.FINISHED
```

## Common Patterns

### Processing a Large Batch

```python
from pali import ThreadPool, Task

class ProcessFileTask(Task):
    def __init__(self, filename):
        super(ProcessFileTask, self).__init__()
        self.filename = filename
        self.result = None
    
    def _run(self):
        with open(self.filename, 'r') as f:
            self.result = f.read().upper()

# Process 100 files with 8 threads
files = [f"file_{i}.txt" for i in range(100)]
tasks = [ProcessFileTask(f) for f in files]

with ThreadPool(8) as tpool:
    for t in tasks:
        tpool.append_task(t)

# Collect results
results = [t.result for t in tasks]
```

### Producer-Consumer Pattern

```python
import time
from pali import ThreadPool, Task

class ConsumerTask(Task):
    def __init__(self, job_id):
        super(ConsumerTask, self).__init__()
        self.job_id = job_id
        self.status = "pending"
    
    def _run(self):
        time.sleep(1)  # Simulate work
        self.status = "complete"

with ThreadPool(4) as tpool:
    # Add tasks as they become available
    for i in range(20):
        tpool.append_task(ConsumerTask(i))
        if i % 5 == 0:
            print(f"Pending tasks: {tpool.remaining()}")
        time.sleep(0.1)  # Simulate work being produced

print(f"All done! Final pending: {tpool.remaining()}")
```

### Waiting for Specific Tasks

Use an application-owned completion signal (such as a `threading.Event`
set in a task’s `finally` block) if you need to wait for one task before
the pool closes. `remaining() == 0` does not mean all work has finished.

## Error Handling

The base `Task.run()` suppresses ordinary exceptions from `_run()`
without logging them. The worker logs ordinary exceptions that escape a
custom `run()` method and continues processing other work. To make failures
visible to the caller, catch and store them in `_run()`:

```python
from pali import Task, ThreadPool

class DivideTask(Task):
    def __init__(self, divisor):
        super().__init__()
        self.divisor = divisor
        self.result = None
        self.error = None

    def _run(self):
        try:
            self.result = 1 / self.divisor
        except ZeroDivisionError as error:
            self.error = error

tasks = [DivideTask(2), DivideTask(0)]
with ThreadPool(2) as pool:
    for task in tasks:
        pool.append_task(task)

assert tasks[0].result == 0.5
assert isinstance(tasks[1].error, ZeroDivisionError)
```

## Performance Tuning

### Thread Count

Start with a small pool and measure throughput for the workload. Threads
can overlap blocking I/O, but also consume memory and can overload a
shared downstream service.

# Use all CPU cores
num_cores = multiprocessing.cpu_count()
with ThreadPool(num_cores) as tpool:
    pass
```

### Queue Size

For very large batches, increase queue size:

```python
with ThreadPool(8, max_queue_size=10000) as tpool:
    # Can queue 10,000 tasks
    pass
```

### Monitoring

Use `remaining()` as an approximate backlog measure, not a completion
count or throughput metric. Track successful and failed work separately
in your application.

## Advanced Topics

### Manual Thread Control

```python
tpool = ThreadPool(4)
tpool.start()

# Add tasks...

# Get worker threads
workers = tpool.get_workers()
for w in workers:
    print(f"Worker: {w.name}, Disabled: {w.is_disabled()}")

tpool.close()
```

### Custom Worker Threads

Use the pool interface for normal operation. `WorkerPool` itself supplies
queues and bookkeeping but does not create or start workers. A worker’s
`stop()`/`disable()` sets a flag, not a pause or cancellation operation;
`enable()` clears it but cannot restart an exited Python thread.

## Next Steps

- [Tasks Guide](tasks.md) - Learn how to create custom tasks
- [Pipelines Guide](pipeline.md) - Use pipelines for complex workflows
- [Examples](examples.md) - See application patterns and script limitations
