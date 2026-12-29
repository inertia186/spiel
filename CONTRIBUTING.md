# Contributing

SPIEL is maintainer-led. Start with a game that illustrates the need.
For substantial grammar or architecture proposals, explain the limitation,
alternatives and compatibility impact before changing the compiler.

## Local checks

From a checkout, use Python 3.10 or newer.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
python -m unittest discover -s tests -v
python tests/check_docs.py
```

Native tests run when the PICO-8 executable is available. Otherwise they
are marked skipped. Set `PICO8_BIN` to an absolute executable path to use
a different installation. Before release run the suite without skips,
then run `spiel test` and inspect the recordings. See the
[original demo contract](docs/testing/demo-contract.md).

Build with `python -m pip install build` and `python -m build`. Install the
wheel in a clean environment and repeat the tests from the checkout. The
[hosted checks](.github/workflows/portable.yml) cover portable builds and
tests. Native behavior, token limits and visual inspection need separate
evidence. Cartport maintains tests against its actual game data.

Keep documentation, examples and tests together. Record significant trade-offs
in [decisions](docs/decisions). Describe what you tested, any known gaps and
the source of new assets. Contributors are responsible for their submissions,
including work developed with AI assistance.
