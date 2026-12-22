# Installation

This guide covers all the ways to install Pali.

## Requirements

Pali historically advertised Python 2.7+ and Python 3.4+. The final 1.x
packaging changes were tested on CPython 3.10.12 on Linux; Python 2 and older
Python 3 versions were not verified. Legacy compatibility code remains in
place, and an explicit runtime minimum is deferred to 2.0.0.

The installation commands below use pip.

## Install from PyPI (Recommended)

The easiest way to install Pali is using pip:

```bash
pip install pali
```

## Install from Source

If you prefer to install from source or want the latest development version:

Building or installing from a checkout or source distribution requires Python
3.9+ for the build tooling. This is not a new Pali runtime minimum. Installing a
compatible prebuilt wheel does not run the build backend; the distributed
wheel is tagged `py3-none-any` and is not installable on Python 2.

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
>>> import pali
>>> print(pali.__version__)
1.1.0
```

If you see the version number without errors, Pali is installed correctly!

## Next Steps

Once installed, check out:
- [Quick Start](quick-start.md) - Get running with your first example
- [Thread Pool](../guide/thread-pool.md) - Learn the core concepts

## Troubleshooting

### ImportError: No module named pali

Make sure Pali is installed by running `pip install pali` or `python -m pip install .` from the source directory.

### Can't install from source

Use Python 3.9+ and a pip version that supports isolated builds from
`pyproject.toml`. Pip installs the build backend in an isolated environment.

## Getting Help

If you encounter any issues during installation, please:
1. Check the [FAQ](../guide/faq.md) (coming soon)
2. Open an issue on [GitHub](https://github.com/gitvipin/pali/issues)
