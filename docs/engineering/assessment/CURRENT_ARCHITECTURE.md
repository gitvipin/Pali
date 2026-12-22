# Current architecture

[Assessment index and revision](README.md).

Pali 1.1.0 is an importable toolkit, not an application runtime. The [Architecture Guide](../../guide/architecture.md) explicitly describes the ThreadPool, Pipeline and Assembly patterns. The package dependency and ownership model below is reconstructed from the implementation, not a statement of promised contracts.

```mermaid
flowchart LR
    App[Calling application] --> API[pali top-level facade]
    API --> C[ConfigManager and Parameter]
    API --> W[Threads and workers]
    API --> T[Task / Pipeline / Assembly]
    API --> U[Logging / buffer / Console]
    T --> W
    U -->|buffer wraps loop| W
    C -->|INI| CP[configparser]
    C --> L[Standard logging]
    W --> L
    T --> L
    U --> L
    P[Optional parallel submodule] --> C
    P --> E[ThreadPoolExecutor]
```

| Component | Entry points and ownership | Evidence |
| --- | --- | --- |
| Package facade | `Task`, `Pipeline`, `Assembly`, `Stage`; `Thread`, `ThreadTaskLoop`, `ThreadPool`, `WorkerPool`, `WorkerThread`; `ConfigManager`, `get_config_manager`, `get_param`, `Parameter`, `DistType`; `ProducerConsumer`, `Console`; `getLogger`, `setup_logging`, `set_module_log_level`. Also exposes subpackage/module attributes. | `pali/__init__.py:6–62` |
| Configuration | `pali/config` owns parsers per instance, shared registration/defaults, first-use singleton and mutable parameter cursors. Additional module APIs `config.set_param`, `params.add_param` and legacy `params.get_param`. | `pali/config/config.py:17–116`, `pali/config/params.py:21–70` |
| Concurrency | `pali/threading` owns thread/event and queue abstractions; callers may manage pools explicitly or use context entry/exit. Separately imported `parallel.ThreadPool` is a function, not the top-level pool class. | `pali/threading/{thread,worker,parallel}.py` |
| Work composition | `pali/task` extends `Task._run` and `Stage.run`. Pipelines share caller data across sequential stages, assemblies submit pipelines to a fixed pool. | `pali/task/task.py:18–69`, `pali/task/pipeline.py:39–112` |
| Utilities and common | `pali/utils` holds logger integration, bounded buffer and child-process wrapper. `common` resolves platform/version and queue alias; `constants` holds config/log defaults. | `pali/utils/{logger,bbuffer,console}.py`, `pali/{common,constants}.py` |

## Initialization and compatibility

Root import eagerly loads public implementations, obtains named loggers, samples platform/version and sets up module state/registry/lock; it does not itself read configuration, start a thread, spawn a command or open a log file. Optional `pali.threading.parallel` is an exception to lazy config access: import resolves a setting through the singleton. Most resources are explicit: parser load at construction, logger setup on call, workers created by pool construction and started on demand, buffered loops created by constructor, and commands intended to be launched on call.

Flat legacy import aliases are installed in `sys.modules`. Many aliases resolve to identical class objects, as the 29 source and 29 wheel-extracted import checks show; the `pali.task` and `pali.config` slots also collide with their subpackage names. See [FND-009](FINDINGS.md#fnd-009). Legacy Python branches include queue selection and daemon property assignment; older-style `__metaclass__` does not enforce abstractness on tested Python 3. Use-case and compatibility claims from [release notes](../../../release_notes.txt) and [installation docs](../../getting-started/installation.md) are documentary evidence, not broad runtime certification.

## Distribution and platform evidence

`setup.py:3–27` uses setuptools, executes `pali/__init__.py` for version, uses README for long description and unrestricted `find_packages()`; no `install_requires`, extras, `python_requires` or entry points. Local sdist and wheel builds succeeded; the wheel includes `examples` and `tests`. The README and installation guide claim Python 2.7+ or 3.4+, metadata advertises Python 2 and OS Independent, and the built wheel was tagged `py3-none-any`. The mandatory top-level `configparser` import requires an undeclared backport on stock Python 2; no Python 2 execution was attempted. No verified Python support range beyond the tested CPython 3.10.12 subset, and no OS claim beyond the exercised Linux x86-64 paths. In particular, Console's ostensible platform branches were not reached. Production imports are standard library; setuptools/wheel are build-time, unittest/SQLite are test dependencies in this run, and the release script invokes Twine (not run). Third-party/OS integrations in examples are not installed or implied as package requirements. See [FND-010](FINDINGS.md#fnd-010).
