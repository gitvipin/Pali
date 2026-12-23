# Changelog

All notable changes to Pali are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0]

### Highlights
- Pali now requires Python 3.10 or later. The primary `ThreadPool`,
  `WorkerPool`, `WorkerThread`, `Task`, `Pipeline`, and `Assembly` APIs
  are retained, along with existing import aliases for retained APIs.

### Breaking changes
- Removed obsolete Python 2 compatibility branches, `Console` and its
  modules, and the optional `pali.threading.parallel` executor helper.

### New capabilities
- Start an independent `ConfigManager` in memory or load an optional INI
  file. Use standard ConfigParser workflows with `read_dict`, `read_string`,
  `read_file` and `write`. Existing typed `Parameter` fallbacks and dynamic
  value selection remain available.
- Configure the root logger or named loggers with console output, file
  output, or both. File logging supports size-based rotation and backup
  retention. Set message and timestamp formats and per-module levels,
  including `NOTSET`, and use `cleanup_logging` to release Pali's handlers.

### Bug fixes
- Configured values no longer consume registered fallback variants.
  `DEFAULT` works as a section and supplies inherited values. An explicit
  empty registry no longer falls back to the global registry.
- `ConfigManager.read` accepts paths or iterables of paths and optional
  encoding, and returns the filenames successfully read. Initialization
  surfaces file and parsing errors; optional initialization ignores only
  missing files.
- Log files append rather than truncate. Setup is serialized and
  idempotent per logger; failed setup restores logger state and can be
  retried. Parent directories are created as needed.

### Release engineering improvements
- Run regression tests, package builds and strict distribution validation
  independently. The local workflow builds once from a committed snapshot,
  records provenance and SHA-256 checksums, and rejects stale or modified
  artifacts. TestPyPI and production uploads reuse the checked artifacts,
  can be retried independently, and require explicit confirmation for
  production. See the [publishing guide](getting-started/contributing.md#building-and-publishing-distributions).

### Documentation improvements
- Updated installation, configuration, logging and migration guidance and
  corrected examples to use installed-package imports.

### Known limitations
- Shared-file logging and rotation are not coordinated across processes.
  Applications own configuration persistence and filesystem policy.
  See [Known Issues](KNOWN_ISSUES.md) for retained worker shutdown and task
  outcome limitations.

### Migration guidance
- Use `subprocess` instead of Console and
  `concurrent.futures.ThreadPoolExecutor` instead of the retired optional
  executor. The task-based Pali pool does not need to be replaced.
- See [Migrating from 1.x](MIGRATION_2.0.md) for exception, section,
  fallback, and logging behavior changes.

## [1.2.0] — pending publication

The final planned 1.x maintenance release focuses on packaging, development
infrastructure, and documentation. It includes no intentional runtime behavior
changes or public API retirements and does not address the runtime defects
recorded in the engineering assessment.

### Changed
- Align the license file, documentation, and SPDX package metadata on MIT.
- Build distributions with modern setuptools via `pyproject.toml` and derive package metadata and `pali.__version__` from `pali/_version.py`.
- Keep tests and examples in the source distribution but out of the wheel; exclude bytecode caches from both.
- Run all three regression groups through `sh tests.sh`, with optional coverage via `sh tests.sh --coverage`.
- Run regression tests on CPython 3.9–3.14 and validate distributions in GitHub Actions on Ubuntu.
- Build in an isolated temporary location and run strict distribution checks by default. Uploads require an explicit target, and production PyPI requires interactive confirmation.

### Fixed
- Correct installation, API and example documentation to match current behavior and distinguish test evidence from compatibility policy.

---

## [1.1.0] - 2026-06-20

### Added
- Top-level package imports for core public APIs (`from pali import ThreadPool, Task, Pipeline, ConfigManager, ...`).
- Logical subpackages: `pali.threading`, `pali.task`, `pali.config`, and `pali.utils`.
- Import compatibility test suite (`tests/misc/test_imports.py`) covering old and new import styles.
- ConfigManager documentation example tests (`tests/docs_examples/test_configuration_examples.py`).
- Docs example tests added to `tests.sh`.

### Changed
- Reorganized internal modules into subpackages with `sys.modules` aliases for many legacy imports.
- Updated PyPI short description to "Python Applications Lightweight Initiator".
- Improved README onboarding with micro examples and clearer documentation navigation.
- Refined Quick Start and documentation index structure.

### Fixed
- No functional bug fixes in this release.

### Deprecated
- [No deprecations in this release]

### Removed
- [No removals in this release]

### Security
- [No security issues reported for this release]

---

## [1.0.1] - 2026-06-06

### Added
- Added tests for documentation examples covering Task, Pipeline, and Logger usage.
- Refined README content and feature emphasis for clearer onboarding.

### Changed
- Improved documentation example quality and clarity across guides.

### Fixed
- No functional fixes beyond documentation/test coverage improvements.

### Deprecated
- [No deprecations in this release]

### Removed
- [No removals in this release]

### Security
- [No security issues reported for this release]

---

## [1.0.0] - 2026-05-28

### Added
- First stable 1.0.0 release with core task execution, workflow, configuration, and logging support
- ThreadPool implementation with configurable worker threads
- Task and pipeline execution model with lifecycle management
- INI-based configuration management with typed parameters
- A/B testing support for parameter distribution
- Integrated logging setup and thread-aware log formatting

### Changed
- Updated packaging and docs for stable 1.0.0 release

### Fixed
- No critical fixes beyond the stable release preparation

### Deprecated
- [No deprecations in this release]

### Removed
- [No removals in this release]

### Security
- [No security issues reported for this release]

---

## [0.0.6] - Initial Release

### Added

#### Core ThreadPool System
- ThreadPool implementation with configurable worker threads
- WorkerThread class for handling task execution
- Task-based parallel processing model
- Context manager support for automatic resource cleanup
- Task queueing with configurable queue size
- Worker thread management (enable/disable/stop)

#### Task System
- Abstract Task base class with `_run()` implementation pattern
- Task lifecycle management (NEW, READY, RUNNING, FINISHED states)
- Task priority support for custom ordering
- Self-contained task pattern with attribute-based result storage

#### Pipeline System
- Pipeline and Stage abstractions for sequential workflows
- Assembly pattern for running multiple pipelines in parallel
- Shared data dictionary for inter-stage communication
- Pipeline error handling and logging
- Stage execution ordering and state management

#### Configuration Management
- ConfigManager for INI-based configuration files
- Section-based configuration organization
- Type-safe parameter handling (string, int, float, bool)
- Configuration file parsing with defaults
- Parameter override support

#### Parameter System
- Parameter management with type checking
- A/B testing support with parameter values
- A/B value cycling (round-robin distribution)
- Enable/disable A/B testing per parameter
- Global parameter collection (PARAMS)

#### Logging System
- Integrated logging setup function
- Log level configuration
- File-based logging with auto-directory creation
- Per-module log level control
- Thread-aware log formatting

#### Utilities
- BBuffer (Balanced Buffer) utility module
- Common queue abstractions
- Logger wrapper utilities
- Constants module for default configurations

#### Examples
- ThreadPool usage examples (stock.py, party.py, bbuffer.py, ovftool.py)
- Task creation and execution patterns
- Pipeline and stage implementations

#### Testing
- Comprehensive test suite
- Worker pool tests
- ThreadPool functionality tests
- Task execution tests
- Configuration tests
- Parameter and A/B testing tests
- BBuffer utility tests

### Documentation
- MIT License
- README with basic usage examples
- Release notes documenting features

---

## Version History

### 1.2.0
- Final planned 1.x packaging, development infrastructure, and documentation maintenance release.

### 1.1.0
- Package reorganization into subpackages, top-level imports, expanded test coverage, and documentation improvements

### 1.0.1
- Documentation example tests, README refinements, and documentation quality improvements

### 1.0.0
- First stable release with core ThreadPool, Task, Pipeline, Configuration, and A/B Testing capabilities

### 0.0.6
- Initial release with core ThreadPool, Task, Pipeline, Configuration, and A/B Testing capabilities

---

## How to Contribute

When adding changes to Pali, please update this CHANGELOG with:

1. **Added** - New features
2. **Changed** - Changes in existing functionality
3. **Fixed** - Bug fixes
4. **Deprecated** - Soon-to-be removed features
5. **Removed** - Now removed features
6. **Security** - Security fixes or improvements

Each release should have its own section with date in [YYYY-MM-DD] format.

---

## Support

For issues, feature requests, or questions, please visit:
- GitHub Issues: https://github.com/gitvipin/pali/issues
- GitHub Discussions: https://github.com/gitvipin/pali/discussions

---

## Links

- [GitHub Repository](https://github.com/gitvipin/pali)
- [PyPI Package](https://pypi.org/project/pali/)
- [Documentation](../README.md)
