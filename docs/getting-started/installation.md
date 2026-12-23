# Installation

This guide covers all the ways to install Pali.

## Requirements

Pali 2.0 requires Python 3.10 or later for both wheel installs and source
builds. The package declares this minimum as `Requires-Python: >=3.10`.
The [GitHub Actions workflow](../../.github/workflows/ci.yml) targets CPython
3.10–3.14 on Ubuntu; that matrix does not certify other platforms.

See the [Pali 2.0 migration guide](../MIGRATION_2.0.md) if you are upgrading
from 1.x. The installation commands below use pip.

## Install from PyPI (Recommended)

The easiest way to install Pali is using pip:

```bash
python -m pip install pali
```

## Install from Source

If you prefer to install from source or want the latest development version:

A source build uses the setuptools backend specified in
[pyproject.toml](../../pyproject.toml). Installing a compatible prebuilt
wheel does not run the build backend.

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

Use Python 3.10+ and a pip version that supports isolated builds from
`pyproject.toml`. Pip installs the build backend in an isolated environment.

## Getting Help

If you encounter installation issues, open an issue on [GitHub](https://github.com/gitvipin/pali/issues).
