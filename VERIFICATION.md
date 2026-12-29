# SYNAPSE 3.0.0 verification

Test environment used Linux, Python 3.12, Git 2.56.1, Chromium and Node. No live GitHub deployment or pushes were performed.

- Installed the packaged wheel offline in a fresh virtual environment. All 28 unittest cases passed from outside the source directory.
- Git produced a clean textual merge in the incompatible-signature fixture. The analyzer identified the required tax parameter at the new call site. HEAD, working status and object counts stayed unchanged. The optional-parameter fixture passed. Missing functions and a genuine text conflict were reported separately.
- Generated unittest code caught the negative checkout value on the broken fixture and passed after restoring the fixed version. Existing output files were preserved.
- Historical imports changed correctly across two commits. Chromium exercised eight dashboard panels, simulation, graph inspection, history, orbit dragging, test and JSON downloads, and mobile-width layout.
- Two dashboard processes detected a shared edit then cleared the warning. Relay tests verified presence, matching, departure and wrong-token rejection.
- The VS Code API mock exercised all three commands against the packaged CLI. VSIX packaging and workflow syntax were checked locally.

Windows and macOS runtime behavior, a live VS Code installation, GitHub Actions/App execution, production relay hosting and large-repository performance were not tested. No predictive accuracy is claimed. Read README.md for static analysis and test generation limits.
