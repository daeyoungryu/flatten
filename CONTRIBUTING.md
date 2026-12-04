# Contributing to flatten-polymorph

Run the read-only example first from a fresh checkout:

```sh
python -m pip install -e ".[dev]"
python -m flatten analyze examples/simple_closed_single.py --json
python -m pytest -q tests/test_public_analyze.py
```

For an analysis issue, provide your Python version, operating system,
flatten commit or version, the command, and a small synthetic Python example.
Remove machine names, paths, credentials, and private source before posting.
For a proposed fix, add a test for the behavior and state which environments
you actually tested.

Treat runtime tracing and rewriting as experimental. Do not submit material
that contains client data or that you do not have permission to redistribute.
