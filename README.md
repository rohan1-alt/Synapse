<div align="center">
  <img src="docs/mark.svg" alt="" width="72">
  <h1>Synapse</h1>
  <p><strong>See what a change touches before you commit.</strong></p>
  <p>
    <img alt="Python 3.10 or later" src="https://img.shields.io/badge/Python-3.10%2B-4169a1">
    <img alt="Git 2.43 or later" src="https://img.shields.io/badge/Git-2.43%2B-d85c30">
    <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-24846b"></a>
  </p>
  <a href="#quick-start">Quick start</a> · <a href="docs/guide.md">User guide</a> · <a href="CONTRIBUTING.md">Contribute</a> · <a href="CHANGELOG.md">Changelog</a>
</div>

A change to one pricing function can affect checkout, reports and several tests. Synapse traces those imports, checks whether your diff reverses a past fix, and shows where a teammate is editing the same code.

![Synapse demo showing the 3D dependency graph for pricing.py and a history panel with two commits](docs/dashboard.png)

## Quick start

You need Python 3.10+ and Git 2.43+ on your PATH. The demo runs from source with the Python standard library.

```bash
git clone https://github.com/rohan1-alt/Synapse.git
cd Synapse
python -m synapse --demo
```

On Windows, double-click **Demo.cmd** or use `py` in place of `python`. The dashboard opens on your computer. The demo creates a temporary repository, so you can try it without choosing a project. Press Ctrl+C in the terminal to stop.

**Try the demo** — open GitEcho to see how a change brought back negative prices. Click the pricing node to inspect its importers. Choose **3D orbit** and drag the graph, then open **History** to compare two commits.

## Use it on a project

From the Synapse source folder, run the dashboard against a trusted local checkout.

```bash
python -m synapse --repo "/path/to/your/project"
```

Or install the CLI with `python -m pip install .` from the Synapse folder, then run the following commands inside your project. Replace `main` and the example file with a local branch and file that exist in your project.

| Question | Command |
| --- | --- |
| What changed in my working tree? | `synapse scan` |
| Did I stage a reversal of a previous fix? | `synapse echo --staged --check` |
| Which modules import this file? | `synapse simulate src/pricing.py` |
| Could these committed branches conflict? | `synapse merge main --check` |
| Can I capture the old behavior in a test? | `synapse generate --output test_changes.py` |
| How do I open the interactive dashboard? | `synapse` |

## What the results mean

| Tool | Evidence | Limits |
| --- | --- | --- |
| **GitEcho** | Lines in your diff that reverse earlier fix commits | A match is a review prompt. Intentional reversions can match too. |
| **CodeRipple** | Import paths, circular dependencies and suggested tests | Python uses its syntax tree. JS, TS and Java use heuristics. Dynamic imports can be missed. |
| **GitRadar** | Overlapping files and function names from participating teammates | Requires an opt-in shared folder or private relay. |
| **Merge preview** | Git conflicts and new Python argument or import errors | Compares committed revisions. Dynamic behavior still needs testing. |
| **Test generator** | Numeric examples from an earlier Python function body | Supports simple expressions. Review expectations before running generated code. |

The risk map learns from recent commit labels when enough history exists. Its weights show association with historical fixes. They do not measure the probability that a change contains a bug.

## How it works

```mermaid
flowchart TD
  G["Git history and diff"] --> E["GitEcho"]
  G --> M["Temporary merge preview"]
  F["Working tree or index"] --> C["CodeRipple import graph"]
  F --> R["Optional GitRadar presence"]
  E --> D["Local dashboard and CLI"]
  M --> D
  C --> D
  R --> D
```

The dashboard listens on loopback. Team sharing is off by default. Reports can contain private paths, names and commit subjects. See the [security notes](SECURITY.md) before sharing them.

## Development

```bash
python -m unittest -v
python integration.py
```

The [contributor guide](CONTRIBUTING.md) covers the browser test, building the Python wheel and packaging the [VS Code extension](vscode/README.md). See [verification notes](VERIFICATION.md) for what was tested and [the user guide](docs/guide.md) for setup, analysis limits and optional GitHub integrations.

## License

[MIT](LICENSE) · [Roadmap](docs/roadmap.md) · [Code of conduct](CODE_OF_CONDUCT.md)
