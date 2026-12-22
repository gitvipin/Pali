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
same regression suite on Python 3.9 through 3.14, with a coverage summary on
3.13. The matrix lists test targets, not a runtime compatibility guarantee.

A separate Python 3.13 job builds and validates the source distribution and
wheel, then checks imports, version metadata, and dependencies in a clean
wheel installation outside the checkout. It uses Build and Twine as
development-only tools and does not publish packages.

## Building Distributions

With Python 3.9+ and an activated virtual environment, run:

```bash
python -m pip install build
python -m build
```

This writes the source distribution and a wheel built from it to `dist/`.

## Getting Help

- Check existing [issues](https://github.com/gitvipin/pali/issues) to see if your idea is already discussed
- Start a [discussion](https://github.com/gitvipin/pali/discussions) for feature ideas or questions
- Review existing code for patterns and conventions

## Code of Conduct

Be respectful and constructive in all interactions. We're building this together!

---

Thank you for contributing to Pali!
