# wicked-pact

This repo ships the working agreement (`agreement/PACT.md`), its advisory check (`agreement/check.py`), the reviewer prompt (`agreement/review.md`) and the installer (`install.py`).

- Python 3.8+ standard library only. No dependencies. Every script must run on macOS, Linux and Windows.
- `agreement/` is what gets installed. `install.py` copies exactly `PACT.md`, `review.md`, `check.py` and `VERSION`.
- `VERSION` is the single version. It goes into the installed block marker (`<!-- wicked-pact:begin vX -->`). Bump it and add a `## X.Y.Z` section to `CHANGELOG.md` in the same change (`tests/test_release.py` fails without it).
- Releases are automatic: a push to main whose `VERSION` has no GitHub release yet publishes `vX.Y.Z` (`.github/workflows/release.yml`, `.github/scripts/release.py`). Never tag by hand.
- A change to the check's outcomes (PASSED, FINDINGS, INCOMPLETE and their exit codes) changes what agents report. Say so in the CHANGELOG.
- Tests: `python3 -m unittest discover -s tests`. CI runs them on ubuntu, macos and windows.
