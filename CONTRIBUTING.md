# Contributing to Synapse

Start with the [demo](README.md#quick-start). For a bug, include the smallest example you can share. For a feature, describe a Git workflow that would benefit. Check [SECURITY.md](SECURITY.md) before reporting sensitive problems.

## Make a change

1. Fork the project, clone your fork and branch from the latest main.
2. Use Python 3.10+ and Git 2.43+. A virtual environment keeps optional browser tools isolated.
3. Make one focused change and add a test that fails without the fix. Use temporary Git repositories. Keep personal history and credentials out of fixtures.
4. Run the checks below. For UI changes include a screenshot made from the demo.
5. Open a pull request describing the behavior, how you verified it and any remaining limitations.

```bash
python -m unittest -v
python integration.py
python -m synapse scan --demo
```

For the optional Chromium test, run the following in a development environment.

```bash
python -m pip install playwright
python -m playwright install chromium
python browser.py
```

## Where to work

| Path | Responsibility |
| --- | --- |
| synapse/core.py and insights.py | Git inspection, imports and history |
| synapse/review.py and generate.py | Merge analysis and test generation |
| synapse/relay.py | Team presence transport |
| synapse/__main__.py and index.html | CLI, dashboard server and browser UI |
| vscode/ | Editor commands |
| examples/ | Optional integrations, separate from CI |

## Packaging

Run `python -m pip wheel . --no-deps --wheel-dir dist` and `python make_vsix.py` from the source root. Verify each package in a clean environment. Keep generated files out of the source tree when committing. Publish the wheel and VSIX as release assets if desired.

Contributions are distributed under the [MIT license](LICENSE). Follow our [code of conduct](CODE_OF_CONDUCT.md).
