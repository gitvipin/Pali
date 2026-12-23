# Logging Guide

Pali provides a simple logging setup utility that integrates with Python's standard logging module.

## Overview

Pali is a convenience layer for Python's standard logging library. One call
can create directories and configure destinations, formatting and rotation.
`getLogger()` returns the same standard logger as `logging.getLogger()`.
Use it with application-managed logging without calling setup. Pali does not
read an INI file automatically.

## Basic Setup

### Simple Setup

```python
from pali import setup_logging, getLogger

# Initialize logging (call once at startup)
setup_logging()

# Get a logger for your module
log = getLogger(__name__)

# Use the logger
log.info("Application started")
log.debug("Debug message")
log.warning("Warning message")
log.error("Error message")
log.critical("Critical message")
```

### Custom Configuration

```python
from pali import setup_logging, getLogger
import logging

# Setup with custom parameters
setup_logging(
    log_dir='./logs',              # Where to write log files
    log_file='myapp.log',          # Log file name
    log_level=logging.DEBUG        # Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
)

log = getLogger(__name__)
log.debug("This debug message will now be logged")
```

## Logging Levels

From least to most severe:

```python
import logging

logging.DEBUG       # Detailed information for diagnostics
logging.INFO        # Confirmation that things are working as expected (Pali setup default)
logging.WARNING     # Something unexpected or indicative of a problem
logging.ERROR       # A serious problem
logging.CRITICAL    # A very serious problem
```

### Level Examples

```python
from pali import getLogger

log = getLogger(__name__)

# DEBUG - detailed tracing
log.debug(f"Processing item: {item_id}")
log.debug(f"Request parameters: {params}")

# INFO - normal operation
log.info("Server started on port 8000")
log.info(f"Processed {count} items")

# WARNING - something unexpected
log.warning(f"Connection timeout after {timeout}s")
log.warning("Deprecated method used")

# ERROR - a problem occurred
log.error(f"Failed to save data: {error}")
log.error("Database connection failed")

# CRITICAL - serious problem
log.critical("Out of memory!")
log.critical("Configuration is invalid")
```

## Public API

```text
setup_logging(log_dir=None, log_file=None, log_level=logging.INFO, *,
              name=None, console=False, file=True, max_bytes=0,
              backup_count=0, log_format=None, date_format=None)
getLogger(module_name)
set_module_log_level(module_name, log_level)
cleanup_logging(name=None)
```

The original three setup arguments can still be passed positionally. By default,
setup configures root at INFO and appends to `./pali.log`. For file output,
Pali creates the file's parent directories as needed, including nested
directories. Console-only setup ignores the path arguments.

| Options | Destination |
| --- | --- |
| `console=False, file=True` (default) | File |
| `console=True, file=False` | Standard error |
| `console=True, file=True` | Both |
| `console=False, file=False` | Invalid |

### Named and console-only logging

```python
from pali import cleanup_logging, getLogger, setup_logging

setup_logging(name="myapp", log_level="DEBUG", console=True, file=False)
getLogger("myapp.worker").debug("Worker started")
cleanup_logging(name="myapp")
```

Omit `name` (or pass `None`) to configure root. Named setup leaves root alone
and disables propagation at the configured logger so records handled there
are not also sent to its ancestors. Children still follow Python's hierarchy:
with `NOTSET` they inherit the effective level, and their records propagate
unless disabled lower in the hierarchy. Existing handlers stay attached.

### Size-based rotation

```python
from pali import setup_logging

setup_logging(log_dir="./logs", log_file="myapp.log",
              max_bytes=10 * 1024 * 1024, backup_count=5)
```

Both values must be positive integers to enable rotation, or both zero for
an ordinary file handler. Rotation requires file output. Python's
`RotatingFileHandler` rolls over near the byte threshold and retains up to
`backup_count` backups (`myapp.log.1` is the newest). Both handlers append at
setup; rotation can subsequently move and discard older files according to
retention. The threshold is not an absolute storage quota. The standard
rotating handler is not safe for uncoordinated multiprocess rotation.

### Setup, failure and cleanup

The first successful setup wins for each logger. Repeated calls for that
logger are ignored until `cleanup_logging()` (or
`cleanup_logging(name="myapp")` for a named logger). Pali serializes setup
and cleanup within the process, not arbitrary external logger mutations.
This does not make configuration changes atomic to threads emitting records.
Configure at startup and coordinate cleanup with writers when uninterrupted
logging matters. Pali does not provide cross-process coordination.

Initialization errors propagate. Failed setup leaves the previous level,
propagation and handlers unchanged and can be retried. Newly created
directories or files may remain. Cleanup detaches, flushes and closes
only the selected logger's Pali-created handlers, and restores settings
that still match the values Pali set. Settings subsequently changed to
different values are left alone; assigning the same value externally is
indistinguishable from Pali's own assignment. Repeated cleanup is safe
and allows reinitialization.

Applications own permissions, ownership, path security, cross-process
coordination, sensitive information and logging failure policy. Use native
handlers directly for specialized logging needs.

## Log Format

Default log format:

```
2024-01-15 10:30:45,123::INFO::MainThread::module[  42]::Application started
timestamp::level::thread::module[line]::message
```

Fields:
- `%(asctime)s` - Timestamp
- `%(levelname)s` - Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `%(threadName)s` - Name of the thread
- `%(module)s` - Module name
- `%(lineno)04s` - Line number
- `%(message)s` - Log message

Use standard percent-style fields and a custom timestamp format on either
or both Pali-owned destinations:

```python
from pali import setup_logging

setup_logging(console=True, file=True,
              log_format="%(asctime)s %(levelname)s %(name)s %(message)s",
              date_format="%Y-%m-%d %H:%M:%S")
```

Pali uses standard `Formatter` validation. Fields supplied through `extra`,
for example, still need to be present when a record is formatted.

## Using Loggers in Your Code

### Module-Level Logger

```python
# mymodule.py
from pali import getLogger

log = getLogger(__name__)

def process_data(data):
    log.info(f"Processing data with {len(data)} items")
    try:
        result = do_work(data)
        log.info("Processing complete")
        return result
    except Exception as e:
        log.error(f"Processing failed: {e}")
        raise
```

### Class-Based Logger

```python
from pali import getLogger

class DataProcessor:
    def __init__(self):
        self.log = getLogger(__name__)
    
    def process(self, data):
        self.log.info("Starting processing")
        try:
            result = self._do_work(data)
            self.log.info("Processing finished")
            return result
        except Exception as e:
            self.log.error(f"Error: {e}")
            raise
    
    def _do_work(self, data):
        self.log.debug(f"Work with {len(data)} items")
        return [x * 2 for x in data]
```

## Controlling Module Log Levels

Set specific log levels for different modules:

```python
from pali import setup_logging, set_module_log_level
import logging

# Setup general logging
setup_logging(log_level=logging.INFO)

# Reduce verbosity of third-party libraries
set_module_log_level('requests', 'WARNING')  # Don't log requests debug info
set_module_log_level('urllib3', 'WARNING')   # Don't log urllib3 debug info

# Increase verbosity for your own modules
set_module_log_level('myapp.database', 'DEBUG')
```

Both level APIs accept standard integers, names such as `"DEBUG"` and
`"WARN"`, and valid custom levels accepted by Python. Set a module to
`"NOTSET"` (or zero) to restore inheritance. At root, `NOTSET` means no
minimum logger level. Pali-owned handlers leave their thresholds at
`NOTSET`, so a child set explicitly to DEBUG can log through a root at INFO.
External handler thresholds and filters are unchanged.

## Complete Example

**File: `main.py`**

```python
from pali import setup_logging, getLogger
from pali import ThreadPool
from pali import Task
import logging
import time

# Setup logging at application startup
setup_logging(
    log_dir='./logs',
    log_file='application.log',
    log_level=logging.INFO
)

log = getLogger(__name__)

class WorkTask(Task):
    def __init__(self, task_id, duration):
        super(WorkTask, self).__init__()
        self.task_id = task_id
        self.duration = duration
        self.log = getLogger(__name__)
    
    def _run(self):
        self.log.info(f"Task {self.task_id} started")
        try:
            time.sleep(self.duration)
            self.log.info(f"Task {self.task_id} completed in {self.duration}s")
        except Exception as e:
            self.log.error(f"Task {self.task_id} failed: {e}")

def main():
    log.info("=" * 50)
    log.info("Application started")
    log.info("=" * 50)
    
    try:
        tasks = [WorkTask(i, i*0.1) for i in range(5)]
        
        log.info(f"Creating thread pool with 3 threads")
        with ThreadPool(3) as tpool:
            for t in tasks:
                log.debug(f"Appending task {t.task_id}")
                tpool.append_task(t)
        
        log.info("Task queue drained")
        
    except Exception as e:
        log.error(f"Application error: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    main()
    log.info("Application finished")
```

**Sample lines in `logs/application.log` (order and thread names vary):**

```
2024-01-15 10:30:45,000::INFO::MainThread::main[  44]::==================================================
2024-01-15 10:30:45,001::INFO::MainThread::main[  45]::Application started
2024-01-15 10:30:45,002::INFO::MainThread::main[  46]::==================================================
2024-01-15 10:30:45,003::INFO::MainThread::main[  51]::Creating thread pool with 3 threads
2024-01-15 10:30:45,009::INFO::Thread-1::main[  15]::Task 0 started
2024-01-15 10:30:45,010::INFO::Thread-2::main[  15]::Task 1 started
2024-01-15 10:30:45,011::INFO::Thread-3::main[  15]::Task 2 started
2024-01-15 10:30:45,019::INFO::Thread-1::main[  17]::Task 0 completed in 0.0s
2024-01-15 10:30:45,020::INFO::Thread-1::main[  15]::Task 3 started
```

## Best Practices

### 1. Use Appropriate Log Levels

```python
log = getLogger(__name__)

# Bad - everything is INFO
log.info("Starting operation")
log.info(f"Value: {x}")
log.info(f"Another value: {y}")

# Good - use appropriate levels
log.info("Starting operation")
log.debug(f"Value: {x}")
log.debug(f"Another value: {y}")
```

### 2. Include Context in Error Logs

```python
log = getLogger(__name__)

# Bad
try:
    save_user(user_id)
except Exception as e:
    log.error("Error occurred")

# Good
try:
    save_user(user_id)
except Exception as e:
    log.error(f"Failed to save user {user_id}: {e}")
```

### 3. Use exc_info for Exceptions

```python
log = getLogger(__name__)

try:
    risky_operation()
except Exception as e:
    # This includes full stack trace
    log.error("Operation failed", exc_info=True)
```

### 4. Initialize Logging Once

```python
# main.py - Initialize once at startup
import logging
from pali import setup_logging

setup_logging(log_dir='./logs', log_level=logging.INFO)

# All other modules
from pali import getLogger

log = getLogger(__name__)
```

### 5. Use Loggers, Not print()

```python
# Avoid
print("Processing item", item_id)

# Good
log = getLogger(__name__)
log.info(f"Processing item {item_id}")
```

## Troubleshooting

### Logs Not Being Written

Check that setup was called and that the process can write to the
destination. Check the effective level on the emitting logger and any
handler filters. To change the root level after setup, use the standard
`logging.getLogger().setLevel(...)` API, not another setup call.

### Only Seeing Some Log Levels

```python
from pali import setup_logging
import logging

# Choose a root level before the first setup
setup_logging(log_level=logging.DEBUG)

# Or set specific module levels
from pali import set_module_log_level
set_module_log_level('myapp', 'DEBUG')
```

## Next Steps

- [Configuration Guide](configuration.md) - Read application settings from config files
- [Thread Pool Guide](thread-pool.md) - Use logging with thread pools
- [A/B Testing Guide](ab-testing.md) - Log A/B testing events
