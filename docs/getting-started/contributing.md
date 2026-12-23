# Contributing to Pali

We welcome contributions! Here's how you can help make Pali better.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** to your local machine
3. **Create a feature branch** for your work:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Making Changes

1. **Write your code** following the existing style and patterns
2. **Add tests** for any new functionality
3. **Update documentation** if adding new features or changing behavior
4. **Run the test suite** to ensure nothing breaks:
   ```bash
   sh tests.sh
   ```

## Committing Your Changes

Write clear, descriptive commit messages:

```bash
git commit -m "Add feature: description of what was added"
```

Avoid vague messages like "Fix bug" or "Updates" – be specific about what changed and why.

## Pushing and Creating a Pull Request

1. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open a Pull Request** on the main repository with:
   - A clear title describing the change
   - A description of what was changed and why
   - Reference to any related issues
   - Test results showing tests pass

## Guidelines

### Code Quality
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to public functions and classes
- Include inline comments for complex logic

### Testing
- Write unit tests for new functionality
- Ensure all existing tests pass
- Aim for good test coverage

### Documentation
- Update docstrings if changing function signatures
- Update relevant guide files if adding features
- Add examples if introducing new patterns

### Commit History
- Keep commits atomic and logical
- Write descriptive commit messages
- Avoid mixing unrelated changes

## Running Tests Locally

From the repository root, with your preferred Python environment active:

```bash
sh tests.sh
```

No third-party tooling is required for the standard test run.
The script runs the core, docs examples, and miscellaneous `unittest` groups and
exits nonzero if any group fails. To run just one group with verbose output:

```bash
python -m unittest discover -s tests/core -v
```

To measure coverage across all three groups, install coverage.py in a development
virtual environment and use the same entry point:

```bash
python -m pip install coverage
sh tests.sh --coverage
```

This replaces the previous coverage data and prints a line coverage summary for
the `pali` package. There is no minimum coverage requirement.

## Continuous Integration

The [CI workflow](../../.github/workflows/ci.yml) runs on Ubuntu for pushes to
`master`, pull requests targeting `master`, and manual dispatch. It runs the
same regression suite on Python 3.10 through 3.14, with a coverage summary on
3.13. The matrix lists test targets, not a runtime compatibility guarantee.

A separate Python 3.13 job builds and validates the source distribution and
wheel, then checks imports, version metadata, and dependencies in a clean
wheel installation outside the checkout. It uses Build and Twine as
development-only tools and does not publish packages.

## Building and Publishing Distributions

Use a POSIX shell with Git and tar, and activate a dedicated Python 3.10+
virtual environment from outside the checkout. Use a Python version supported
by the versions of Build and Twine you install. These are release tools, not
Pali runtime dependencies.

```sh
python -m venv ../pali-release-env
. ../pali-release-env/bin/activate
python -m pip install build twine
```

| Command | Result |
| --- | --- |
| `sh tests.sh` | Run the complete source regression suite. |
| `sh tests.sh --coverage` | Run the suite with coverage (install `coverage` separately). |
| `sh run.sh build` | Build one wheel and one sdist in isolation from the committed snapshot. |
| `sh run.sh check` | Verify existing distributions and run Twine's strict metadata check. |
| `sh run.sh` | Build and then check. No tests or upload. |
| `sh run.sh testpypi` | Check and upload the existing artifacts to TestPyPI. |
| `sh run.sh pypi` | Check and upload the existing artifacts to production PyPI after interactive confirmation. |

### Recommended release sequence

1. Run the regression suite independently with `sh tests.sh`.
2. Run `sh run.sh` once (or run `build` and then `check` separately).
3. Optionally upload to TestPyPI. In a fresh virtual environment outside the
   checkout, install that exact version using
   `python -m pip install --no-deps --index-url https://test.pypi.org/simple/ 'pali==VERSION'`.
   Replace `VERSION` with the version printed by the script. Smoke-test
   imports, check that `pali.__version__` matches installed metadata, and run
   `python -m pip check`. To exercise both artifact formats, install the
   wheel and sdist by their printed paths in separate clean virtual environments.
4. Without rebuilding, run `sh run.sh pypi`. Verify the displayed version,
   paths and production URL, then type `yes` in an interactive terminal.
   TestPyPI publication is not a prerequisite for production.

Regression tests exercise source behavior. Strict Twine checks validate
distribution metadata and the package description; they do not replace
regression tests or smoke tests against an installed distribution.

### Artifacts and provenance

The script owns `.pali-release/dist/`; keep unrelated files elsewhere.
An isolated build stages outputs before promoting them there. Starting another
build invalidates the old set, even if the new build fails. Existing outputs
in the repository's ordinary `dist/` directory are not used or changed.

The local manifest records Pali's version (from
[pali/_version.py](../../pali/_version.py)), source commit, clean tracked
status, and the exact filenames and SHA-256 hashes of both distributions.
It is neither distributed nor uploaded. Build, validation and upload require
a clean tracked working tree, including the index. Builds use a Git archive so
untracked and ignored files cannot enter the distributions. After committing
any source changes, rebuild: checks reject artifacts from a different commit.
Upload checks also reject missing, extra, wrong-version or modified artifacts.

### Authentication and retry

Use Twine's normal authentication: named `testpypi` and `pypi` sections
in `.pypirc`, a supported keyring, environment variables
(`TWINE_USERNAME` and `TWINE_PASSWORD`), or interactive prompts. For an API
token, the username is `__token__`; the token is the password. Use separate
credentials for the two repositories. The commands require the official
repository URLs and ignore `TWINE_REPOSITORY_URL` so it cannot redirect an
upload. Do not put tokens in commands or commit them.

If authentication or upload fails, fix the error and retry the same upload
command; it does not rerun tests or rebuild. If the repository accepted only
one file, run `sh run.sh check`, then verify the accepted filename and its
published SHA-256 against the local manifest. If they match, use
`python -m twine upload --repository testpypi PATH_TO_MISSING_FILE` (or
`--repository pypi` for production) with only the missing artifact. For this
manual recovery, unset any `TWINE_REPOSITORY_URL` override, verify the named
repository's URL and confirm the intended destination yourself: raw Twine
does not apply the script's production prompt. If the checksum differs, stop
and investigate. Do not overwrite a release or suppress duplicate-file errors
with `--skip-existing`.

The offline release workflow tests can be run with
`python -m unittest discover -s tools -v` in the release environment. They
simulate uploads and require no credentials.

## Getting Help

- Check existing [issues](https://github.com/gitvipin/pali/issues) to see if your idea is already discussed
- Start a [discussion](https://github.com/gitvipin/pali/discussions) for feature ideas or questions
- Review existing code for patterns and conventions

## Code of Conduct

Be respectful and constructive in all interactions. We're building this together!

---

Thank you for contributing to Pali!
