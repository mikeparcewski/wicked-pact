# wicked-pact

One working agreement for every coding agent, plus an advisory check that a change kept it.

- `agreement/PACT.md` says how to work: voice, scope, the smallest complete change, verification, what "done" states, and what never to do.
- `agreement/check.py` checks a change against the agreement. It scans the added lines for suppressed checks. Then it asks an independent reviewer (any agent CLI) whether the change did what the task asked and kept the agreement.
- `install.py` puts the agreement where each agent on the machine reads it.

It needs Python 3.8+ and git, and nothing else. It works on macOS, Linux and Windows.

## Install

```sh
git clone https://github.com/mikeparcewski/wicked-pact
python3 wicked-pact/install.py            # `python` on Windows
```

`install.py` copies the agreement and the check into `~/.wicked-pact`. Then it writes the agreement as one marked block into the user-level instruction file of every agent whose config directory exists:

| Agent | File | Config root override |
|---|---|---|
| Claude Code | `~/.claude/CLAUDE.md` | `CLAUDE_CONFIG_DIR` |
| Codex | `~/.codex/AGENTS.md` | `CODEX_HOME` |
| opencode | `~/.config/opencode/AGENTS.md` | `XDG_CONFIG_HOME` |
| pi | `~/.pi/agent/AGENTS.md` | |

Text outside the block is left alone. Running the installer again replaces the block in place.

- `--agent NAME` (repeatable) installs for those agents only, and creates the config directory if needed.
- `--dry-run` prints what it would do.
- `--uninstall` removes the blocks and `~/.wicked-pact`.
- `WICKED_PACT_HOME` moves the pact home. The block then names that path.

An agent that reads only the repo's `AGENTS.md`, such as Copilot, Cursor or Antigravity, gets the agreement from `agreement/PACT.md` copied or linked into that repo's file.

## The check

From inside the repo that changed:

```sh
python3 ~/.wicked-pact/check.py --task task.md --evidence evidence.md
```

- `--task` is the original request or acceptance criteria.
- `--evidence` is the author's draft summary. It defaults to the commit messages since the base.
- `--base` is the commit to diff against. It defaults to the merge-base with the remote default branch.

The diff covers committed, uncommitted and new files. A throwaway index leaves your staging area untouched.

The reviewer is any command that reads a prompt on stdin and prints the answer. Its first line must be `VERDICT: PASS` or `VERDICT: FAIL`:

```sh
export AGREEMENT_REVIEW_CMD='claude -p'     # Claude Code
export AGREEMENT_REVIEW_CMD='codex exec -'  # Codex
```

Use a different agent or model from the author's where you can. An independent reviewer is the point of the check.

| Last line | Exit | Meaning |
|---|---|---|
| `agreement-check: PASSED` | 0 | The scan is clean and the reviewer said PASS, or nothing changed |
| `agreement-check: FINDINGS` | 1 | The scan or the reviewer found a broken rule |
| `agreement-check: INCOMPLETE` | 2 | The check could not finish: no reviewer, no task file, or no verdict |

The check is advisory. Report its outcome; it does not block anything.

## Tests

```sh
python3 -m unittest discover -s tests
```

## Releases

Every push to main runs the tests on ubuntu, macos and windows. If `VERSION` names a version with no GitHub release yet, the release workflow then publishes `v<VERSION>` at that commit (or at the existing `v<VERSION>` tag, if one was made by hand), with that version's `CHANGELOG.md` section as the notes. To release, bump `VERSION` and add the section in the same pull request.

## License

MIT
