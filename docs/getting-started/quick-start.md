# Quick Start

Get up and running with Pali in 5 minutes!

## Basic Example: Your First Thread Pool

Let's start with the simplest example - creating a task and processing it with a thread pool.

### Step 1: Import Required Modules

```python
from pali import Task, ThreadPool
```

### Step 2: Define a Task

Create a custom task by extending `Task`. The `_run()` method is where your work happens:

```python
class GreetingTask(Task):
    def __init__(self, name):
        super(GreetingTask, self).__init__()
        self.name = name
        self.greeting = None
    
    def _run(self):
        # Task.run() calls this method
        self.greeting = f"Hello, {self.name}!"
```

### Step 3: Create Tasks and Process with Thread Pool

```python
# Create a list of tasks
names = ["Alice", "Bob", "Charlie"]
tasks = [GreetingTask(name) for name in names]

# Process them with a thread pool (3 concurrent threads)
with ThreadPool(3) as tpool:
    for t in tasks:
        tpool.append_task(t)

# Results are available after the pool completes
for t in tasks:
    print(t.greeting)
```

### Output

```
Hello, Alice!
Hello, Bob!
Hello, Charlie!
```

## Complete Working Example

Save this as `hello_pali.py`:

```python
from pali import Task, ThreadPool

class NumberTask(Task):
    def __init__(self, number):
        super(NumberTask, self).__init__()
        self.number = number
        self.square = None
    
    def _run(self):
        self.square = self.number ** 2

def main():
    # Create 10 tasks to square numbers 0-9
    tasks = [NumberTask(i) for i in range(10)]
    
    # Use 4 threads to process them
    with ThreadPool(4) as tpool:
        for t in tasks:
            tpool.append_task(t)
    
    # Print results
    for t in tasks:
        print(f"{t.number}² = {t.square}")

if __name__ == "__main__":
    main()
```

Run it:

```bash
python hello_pali.py
```

Expected output:

```
0² = 0
1² = 1
2² = 4
3² = 9
4² = 16
5² = 25
6² = 36
7² = 49
8² = 64
9² = 81
```

## Key Concepts

- **Task**: A unit of work. Extend `Task` and implement `_run()`
- **ThreadPool**: Manages a pool of worker threads. Use as a context manager with `with` statement
- **Worker Thread**: Executes tasks from the pool. Number of threads is specified when creating `ThreadPool`

## What's Next?

- [Thread Pool](../guide/thread-pool.md) - Learn more about configuring and using thread pools
- [Tasks](../guide/tasks.md) - Understand task lifecycle and advanced task features
- [Examples](../guide/examples.md) - Browse runnable patterns and notes on the example scripts

## Common Questions

**Q: Do I need to manage threads manually?**
No! The ThreadPool handles all thread creation and management for you.

**Q: What if I don't use a context manager (`with` statement)?**
You can, but you'll need to start the pool before submitting work and close it afterward (using the tasks from above):

```python
from pali import ThreadPool

tpool = ThreadPool(3)
tpool.start()
try:
    for t in tasks:
        tpool.append_task(t)
finally:
    tpool.close()
```

Using `with` calls `start()` and `close()` for you. Closing drains submitted work but does not join all worker threads.

**Q: Can I use Pali with Python 2?**

Python 2 was historically advertised but was not verified for the final 1.x
release and cannot install the Python 3 wheel. See the
[installation guide](installation.md) for runtime validation and build requirements.

## Troubleshooting

**ImportError: No module named pali**
Make sure you've installed Pali: `python -m pip install pali`

**My task produced no result**
Implement `_run()` in your subclass and store its result on the task. The base `Task.run()` suppresses ordinary exceptions; record errors inside `_run()` if callers need to distinguish failure from success.

**My tasks aren't running concurrently**
- Make sure you're using multiple threads: `ThreadPool(num_threads)` where num_threads > 1
- Without a context manager, call `start()` before submitting tasks
- Each thread picks up the next available task from the queue

For more help, check [Thread Pool Guide](../guide/thread-pool.md) or open an issue on [GitHub](https://github.com/gitvipin/pali/issues).
