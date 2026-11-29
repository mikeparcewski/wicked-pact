"""Publish the GitHub release for VERSION if it is not out yet. Runs on every push to main.

A merge that does not bump VERSION finds its release already published and does nothing.
A bump publishes v<VERSION> at the pushed commit, with the CHANGELOG.md section for that
version as the notes. If the tag already exists (made by hand), the release uses it.
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


def notes(version, changelog):
    """The text under '## <version>' up to the next '## ' heading, or '' if there is none."""
    m = re.search(r"^## " + re.escape(version) + r"[ \t]*\n(.*?)(?=^## |\Z)", changelog, re.S | re.M)
    return m.group(1).strip() if m else ""


def released(tag):
    return subprocess.run(["gh", "release", "view", tag], capture_output=True).returncode == 0


def main():
    version = read("VERSION").strip()
    tag = "v" + version
    if released(tag):
        print(f"{tag} is already released; nothing to do")
        return 0
    body = notes(version, read("CHANGELOG.md"))
    if not body:
        print(f"CHANGELOG.md has no notes under '## {version}'", file=sys.stderr)
        return 1
    r = subprocess.run(
        ["gh", "release", "create", tag, "--target", os.environ["GITHUB_SHA"],
         "--title", f"wicked-pact {version}", "--notes-file", "-"],
        input=body + "\n", text=True,
    )
    if r.returncode != 0 and released(tag):
        print(f"{tag} was released by a concurrent run")
        return 0
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
