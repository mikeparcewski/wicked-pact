# Changelog

## 0.1.0

- The working agreement (`agreement/PACT.md`) and the reviewer prompt (`agreement/review.md`).
- `agreement/check.py`: the advisory check, a mechanical scan for added suppressions plus an independent review through `AGREEMENT_REVIEW_CMD`. Outcomes: PASSED 0, FINDINGS 1, INCOMPLETE 2.
- `install.py`: writes the agreement as a marked block for Claude Code, Codex, opencode and pi. It honours `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, `XDG_CONFIG_HOME` and `WICKED_PACT_HOME`, and supports `--agent`, `--dry-run` and `--uninstall`.
