# Installation

This guide covers all the ways to install Pali.

## Requirements

The [GitHub Actions workflow](../../.github/workflows/ci.yml) targets CPython
3.9, 3.10, 3.11, 3.12, 3.13, and 3.14 on Ubuntu. Separately, local
release-infrastructure validation passed the regression suite on each of
these versions on Linux (two tests were skipped in each run). This does
not establish successful hosted CI runs or support for other platforms.

Pali historically advertised Python 2.7+ and Python 3.4+. Python 2 and
Python 3.4–3.8 were not revalidated. Legacy compatibility code remains in
place; the final 1.x package declares no explicit runtime Python minimum
(`Requires-Python`). Setting a formal runtime minimum is deferred to 2.0.0.

The installation commands below use pip.

## Install from PyPI (Recommended)

The easiest way to install Pali is using pip:

```bash
python -m pip install pali
```

## Install from Source

If you prefer to install from source or want the latest development version:

Building or installing from a checkout or source distribution requires Python
3.9+ for the setuptools build tooling specified in
[pyproject.toml](../../pyproject.toml). This is not a Pali runtime minimum.
Installing a compatible prebuilt wheel does not run the build backend. The
wheel is built with the `py3-none-any` tag and cannot be installed on Python 2.

### Using git

```bash
git clone https://github.com/gitvipin/pali.git
cd pali
python -m pip install .
```

### Using a source archive

```bash
wget https://github.com/gitvipin/pali/archive/master.zip
unzip master.zip
cd pali-master
python -m pip install .
```

## Verify Installation

To verify that Pali was installed correctly, open a Python shell and import it:

```python
import pali
print(pali.__version__)
```

If you see the version number without errors, Pali is installed correctly!

## Next Steps

Once installed, check out:
- [Quick Start](quick-start.md) - Get running with your first example
- [Thread Pool](../guide/thread-pool.md) - Learn the core concepts

## Troubleshooting

### ImportError: No module named pali

Make sure Pali is installed by running `python -m pip install pali` or `python -m pip install .` from the source directory.

### Can't install from source

Use Python 3.9+ and a pip version that supports isolated builds from
`pyproject.toml`. Pip installs the build backend in an isolated environment.

## Getting Help

If you encounter installation issues, open an issue on [GitHub](https://github.com/gitvipin/pali/issues).
