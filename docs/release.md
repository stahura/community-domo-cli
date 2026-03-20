# Release

## Local build

```bash
python3 -m pip install --upgrade build twine
python3 -m build
python3 -m twine check dist/*
```

## Upload to PyPI

```bash
python3 -m twine upload dist/*
```

## Trusted publishing (recommended)

Use the included GitHub Actions workflow and configure PyPI trusted publishing for this repository.

Workflow:

- runs tests
- builds package
- publishes on release tag (`v*`)
