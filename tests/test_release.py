import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("release", os.path.join(ROOT, ".github", "scripts", "release.py"))
release = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release)


class ReleaseTest(unittest.TestCase):
    def test_the_current_version_has_changelog_notes(self):
        # A VERSION bump without notes would fail the release after merge; catch it on the PR.
        version = release.read("VERSION").strip()
        self.assertTrue(release.notes(version, release.read("CHANGELOG.md")), f"no '## {version}' notes in CHANGELOG.md")

    def test_notes_stop_at_the_next_version(self):
        log = "# Changelog\n\n## 0.2.0\n\n- new\n\n## 0.1.0\n\n- old\n"
        self.assertEqual(release.notes("0.2.0", log), "- new")
        self.assertEqual(release.notes("0.1.0", log), "- old")
        self.assertEqual(release.notes("0.1.1", log), "")
        self.assertEqual(release.notes("0.1", log), "")


if __name__ == "__main__":
    unittest.main()
