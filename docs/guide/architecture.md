# Architecture

Pali provides several architectural patterns for building concurrent and sequential applications. This guide explains the core models and how they work together.

## ThreadPool Model

The ThreadPool manages a fixed number of worker threads that process tasks from a queue:

```
ThreadPool (manages N worker threads)
├── Worker Thread 1 (processes tasks)
├── Worker Thread 2 (processes tasks)
├── Worker Thread 3 (processes tasks)
└── ...

Task Queue → Worker Threads → Task Execution
```

### How It Works
1. Tasks are added to a queue
2. Available worker threads pick up tasks from the queue
3. Each worker calls the task's `run()` method, which calls `_run()` for a standard task
4. Task code can store results and errors as attributes
5. After the pool drains, callers can inspect those attributes

**Best for:** I/O-bound operations (network requests, file I/O, database queries), batch processing, and concurrent task execution.

## Pipeline Model

The Pipeline executes stages sequentially, with each stage processing shared data:

```
Pipeline
├── Stage 1 (validation)
├── Stage 2 (processing)
└── Stage 3 (output)
     ↓
   Shared Data Dictionary
```

### How It Works
1. Each stage receives the shared data dictionary
2. Stage processes and modifies the data
3. Next stage receives updated data
4. Final stage produces output

**Best for:** ETL workflows, data transformation, sequential processing with dependencies.

## Assembly Model

The Assembly manages multiple pipelines running in parallel:

```
Assembly (manages multiple pipelines in parallel)
├── Pipeline 1 (server A)
├── Pipeline 2 (server B)
└── Pipeline 3 (server C)
```

### How It Works
1. Multiple independent pipelines run concurrently
2. Give each pipeline its own stages and data to avoid sharing mutable state
3. A stage failure stops its pipeline without cancelling other pipelines
4. Useful for processing multiple items through same workflow

**Best for:** Processing multiple independent workflows, independent in-process batch workflows.

## Choosing the Right Model

| Use Case | Model | Why |
|----------|-------|-----|
| Parallel tasks, same operation | ThreadPool | Efficient for I/O-bound work |
| Sequential stages, shared data | Pipeline | Maintains execution order and state |
| Multiple parallel workflows | Assembly | Processes multiple items independently |
| Mixed: parallel execution of sequential workflows | ThreadPool + Pipeline | Combine models for complex scenarios |

## Performance Characteristics

### ThreadPool
- **Thread Overhead**: Fixed number of threads created once
- **Scalability**: Can overlap I/O; speedup depends on the workload and interpreter
- **Memory**: Queued tasks and their data remain in memory

### Pipeline
- **Execution**: Linear, predictable
- **Memory**: Single data dictionary shared across stages
- **Speed**: Runtime includes work from every executed stage

### Assembly
- **Concurrency**: Multiple pipelines process independently
- **Resource**: Limited by the worker count and available resources
- **Complexity**: Higher management overhead

---

For new code, prefer top-level public imports such as
`from pali import Task, Pipeline, ConfigManager, Parameter`. Many legacy
paths still work, but module aliases shadow some subpackage exports:
`from pali.task import Pipeline` and `from pali.config import Parameter`
are not supported import forms in this checkout.

For examples of these patterns in action, see [Application Examples](examples.md).
