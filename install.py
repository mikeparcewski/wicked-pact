#!/usr/bin/env python3
"""Install the working agreement for every coding agent found on this machine.

Usage: install.py [--agent NAME ...] [--uninstall] [--dry-run]

It copies agreement/ (PACT.md, review.md, check.py) and VERSION into the pact home
(WICKED_PACT_HOME, default ~/.wicked-pact). Then it writes the agreement as one marked
block into the user-level instruction file of each agent whose config directory exists.
A block already there is replaced, so running it again updates in place.
--uninstall removes the blocks and the pact home.

Agents and the file each one reads (the env var moves the config root, as a seat does):
  claude    $CLAUDE_CONFIG_DIR or ~/.claude      -> CLAUDE.md
  codex     $CODEX_HOME or ~/.codex              -> AGENTS.md
  opencode  $XDG_CONFIG_HOME/opencode or ~/.config/opencode -> AGENTS.md
  pi        ~/.pi/agent                          -> AGENTS.md
"""
import argparse
import os
import re
import shutil
import sys

SRC = os.path.dirname(os.path.abspath(__file__))
FILES = ("PACT.md", "review.md", "check.py")
DEFAULT_HOME = "~/.wicked-pact"
BEGIN = "<!-- wicked-pact:begin"
END = "<!-- wicked-pact:end -->"
BLOCK = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END) + r"\n?", re.S)


def agents():
    home = os.path.expanduser("~")
    xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config")
    return {
        "claude": (os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude"), "CLAUDE.md"),
        "codex": (os.environ.get("CODEX_HOME") or os.path.join(home, ".codex"), "AGENTS.md"),
        "opencode": (os.path.join(xdg, "opencode"), "AGENTS.md"),
        "pi": (os.path.join(home, ".pi", "agent"), "AGENTS.md"),
    }


def pact_home():
    return os.path.expanduser(os.environ.get("WICKED_PACT_HOME") or DEFAULT_HOME)


def read(path):
    if not os.path.isfile(path):
        return ""
    with open(path, encoding="utf-8") as f:
        return f.read()


def write(path, text, dry):
    if dry:
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def block(version, home):
    text = read(os.path.join(SRC, "agreement", "PACT.md"))
    if home != os.path.expanduser(DEFAULT_HOME):
        text = text.replace(DEFAULT_HOME, home.replace(os.sep, "/"))
    return f"{BEGIN} v{version} -->\n{text.rstrip()}\n{END}\n"


def without_block(text):
    return BLOCK.sub("", text).rstrip("\n") + "\n" if BLOCK.search(text) else text


def main():
    p = argparse.ArgumentParser(usage="install.py [--agent NAME ...] [--uninstall] [--dry-run]")
    p.add_argument("--agent", action="append", choices=sorted(agents()), help="only these agents (default: every one found)")
    p.add_argument("--uninstall", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    a = p.parse_args()

    version = read(os.path.join(SRC, "VERSION")).strip()
    home = pact_home()
    found = {n: v for n, v in agents().items() if (a.agent and n in a.agent) or (not a.agent and os.path.isdir(v[0]))}
    verb = "would " if a.dry_run else ""
    if not found and not a.uninstall:
        print("no agent config directory found; pass --agent NAME to choose one", file=sys.stderr)
        return 1

    for name, (root, fname) in sorted(found.items()):
        path = os.path.join(root, fname)
        old = read(path)
        if a.uninstall:
            if BLOCK.search(old):
                new = without_block(old)
                if new.strip():
                    write(path, new, a.dry_run)
                elif not a.dry_run:
                    os.remove(path)
                print(f"{name}: {verb}remove the block from {path}")
            continue
        new = BLOCK.sub(lambda _: block(version, home), old) if BLOCK.search(old) else (old.rstrip("\n") + "\n\n" if old.strip() else "") + block(version, home)
        write(path, new, a.dry_run)
        print(f"{name}: {verb}write the v{version} block into {path}")

    if a.uninstall:
        if os.path.isfile(os.path.join(home, "VERSION")):
            if not a.dry_run:
                shutil.rmtree(home)
            print(f"{verb}remove {home}")
    else:
        if not a.dry_run:
            os.makedirs(home, exist_ok=True)
            for f in FILES:
                shutil.copyfile(os.path.join(SRC, "agreement", f), os.path.join(home, f))
            shutil.copyfile(os.path.join(SRC, "VERSION"), os.path.join(home, "VERSION"))
        print(f"{verb}copy the agreement and check into {home}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
