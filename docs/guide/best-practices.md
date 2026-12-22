# Best Practices for Pali

These patterns build on the [Tasks Guide](tasks.md) and [Thread Pool Guide](thread-pool.md). Snippets use application-defined tasks, stages, and operations; import `Task`, `ThreadPool`, and `Stage` from `pali`.

## Task Design

### Do's ✓

- **Create self-contained tasks** with all needed data in `__init__`
  ```python
  class MyTask(Task):
      def __init__(self, user_id, email):
          super(MyTask, self).__init__()
          self.user_id = user_id
          self.email = email
  ```

- **Store results as task attributes** rather than returning from `_run()`
  ```python
  def _run(self):
      self.result = expensive_operation()
      self.success = True
  ```

- **Use the context manager** (`with` statement) for ThreadPool
  ```python
  with ThreadPool(8) as tpool:
      tpool.append_task(MyTask(user_id, email))
  # Exiting drains the queue; it does not join all workers.
  ```

- **Handle exceptions in `_run()` method**
  ```python
  def _run(self):
      try:
          self.result = risky_operation()
      except Exception as e:
          self.error = str(e)
  ```

- **Log important operations** for debugging and monitoring
  ```python
  from pali import getLogger
  logger = getLogger(__name__)
  logger.info(f"Processing user {self.user_id}")
  ```

- **Use type hints** for better IDE support and code clarity
  ```python
  def __init__(self, data: Dict[str, Any]) -> None:
      super(MyTask, self).__init__()
      self.data = data
  ```

### Don'ts ✗

- **Don't pass arguments to `_run()` method**
  ```python
  # Wrong
  task._run(some_argument)
  
  # Right - pass everything in __init__
  task.run()  # uses self.data from __init__
  ```

- **Don't share mutable state between tasks without synchronization**
  ```python
  # Wrong - race conditions
  shared_list = []
  tasks = [MyTask(shared_list) for _ in range(10)]
  
  # Right - use immutable or thread-safe patterns
  tasks = [MyTask(shared_list.copy()) for _ in range(10)]
  ```

- **Don't return values from `_run()`**
  ```python
  # Wrong
  def _run(self):
      return compute_result()
  
  # Right
  def _run(self):
      self.result = compute_result()
  ```

- **Use a pool for queued work** rather than creating a thread for each task.

- **Don't forget to call `close()` if not using context manager**
  ```python
  # If not using 'with' statement, must cleanup
  tpool = ThreadPool(8)
  tpool.start()
  try:
      # Submit tasks here.
      pass
  finally:
      tpool.close()
  ```

## ThreadPool Configuration

### Thread Count Selection

Choose a thread count based on measured throughput and resource limits.
Threads are useful for overlapping I/O. For pure Python computation on
GIL-enabled CPython, adding threads does not generally make it faster.

### Queue Size Management

- **Default**: 3000 tasks
- **For large batch processing**: Increase queue size
  ```python
  tpool = ThreadPool(8, max_queue_size=10000)
  ```
- **Monitor queue depth** to detect bottlenecks

## Logging Configuration

### Production Deployments

```python
import logging
from pali import setup_logging

setup_logging(log_level=logging.WARNING)  # At application startup
```

Use `WARNING` or `ERROR` levels to reduce I/O overhead and storage.

### Development and Debugging

```python
import logging
from pali import setup_logging

setup_logging(log_level=logging.DEBUG)  # An alternative initial setup
```

Use `INFO` for normal development, `DEBUG` for detailed tracing.

## Error Handling

Check application-defined results and errors after the queue drains. The
pool does not set task state or report success. This example assumes each
task has an `id` and records any failure on `error` inside `_run()`:

```python
from pali import ThreadPool, getLogger

logger = getLogger(__name__)
with ThreadPool(8) as tpool:
    for task in tasks:
        tpool.append_task(task)

# Check results
for task in tasks:
    if hasattr(task, 'error') and task.error:
        logger.error(f"Task {task.id} failed: {task.error}")
    else:
        logger.info(f"Task {task.id} succeeded")
```

## Performance Optimization

### Profiling

Profile your application to identify bottlenecks:

```python
import cProfile
import pstats

profiler = cProfile.Profile()
profiler.enable()

# ... run your task processing ...

profiler.disable()
stats = pstats.Stats(profiler)
stats.sort_stats('cumulative')
stats.print_stats(10)  # top 10 functions
```

### Batch Processing

For very large workloads, process in batches:

```python
all_items = range(100000)
batch_size = 1000

for i in range(0, len(all_items), batch_size):
    batch = all_items[i:i+batch_size]
    tasks = [MyTask(item) for item in batch]
    
    with ThreadPool(8) as tpool:
        for task in tasks:
            tpool.append_task(task)
```

## Pipeline Design

### Stage Independence

Keep each stage focused on one operation and make its input and output keys explicit:

```python
class ExtractStage(Stage):
    def run(self, data):
        data['raw'] = self.extract()

class TransformStage(Stage):
    def run(self, data):
        data['transformed'] = self.transform(data['raw'])
```

### Error Propagation

Catch and log a recoverable error if later stages should continue. Otherwise record the failure and raise to stop this pipeline:

```python
class MyStage(Stage):
    def run(self, data):
        try:
            data['result'] = self.process(data)
        except Exception as e:
            data['error'] = str(e)
            logger.exception("Stage failed")
            raise
```

---

For more guidance, see [Architecture](architecture.md) and [Application Examples](examples.md).
