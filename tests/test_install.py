import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTALL = os.path.join(ROOT, "install.py")
MOVED = ("CLAUDE_CONFIG_DIR", "CODEX_HOME", "XDG_CONFIG_HOME", "WICKED_PACT_HOME")


class InstallTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.home = self.tmp.name
        self.env = {k: v for k, v in os.environ.items() if k not in MOVED}
        self.env.update(HOME=self.home, USERPROFILE=self.home)

    def tearDown(self):
        self.tmp.cleanup()

    def path(self, *parts):
        return os.path.join(self.home, *parts)

    def read(self, *parts):
        with open(self.path(*parts), encoding="utf-8") as f:
            return f.read()

    def run_install(self, *args):
        return subprocess.run([sys.executable, INSTALL, *args], env=self.env, capture_output=True, text=True)

    def test_installs_for_found_agents_keeps_user_text_and_updates_in_place(self):
        os.makedirs(self.path(".claude"))
        os.makedirs(self.path(".codex"))
        with open(self.path(".claude", "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Mine\nKeep this.\n")
        self.assertEqual(self.run_install().returncode, 0)
        self.assertEqual(self.run_install().returncode, 0)
        claude = self.read(".claude", "CLAUDE.md")
        self.assertTrue(claude.startswith("# Mine\nKeep this.\n"))
        self.assertEqual(claude.count("<!-- wicked-pact:begin"), 1)
        self.assertIn("Working agreement (wicked-pact)", self.read(".codex", "AGENTS.md"))
        self.assertFalse(os.path.exists(self.path(".config", "opencode", "AGENTS.md")))
        for f in ("PACT.md", "review.md", "check.py", "VERSION"):
            self.assertTrue(os.path.isfile(self.path(".wicked-pact", f)), f)

    def test_uninstall_removes_only_what_it_wrote(self):
        os.makedirs(self.path(".claude"))
        os.makedirs(self.path(".codex"))
        with open(self.path(".claude", "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Mine\n")
        self.run_install()
        self.assertEqual(self.run_install("--uninstall").returncode, 0)
        self.assertEqual(self.read(".claude", "CLAUDE.md"), "# Mine\n")
        self.assertFalse(os.path.exists(self.path(".codex", "AGENTS.md")))
        self.assertFalse(os.path.exists(self.path(".wicked-pact")))

    def test_a_seat_config_root_and_pact_home_are_honoured(self):
        seat = self.path("seat", "codex")
        self.env.update(CODEX_HOME=seat, WICKED_PACT_HOME=self.path("seat", "pact"))
        self.assertEqual(self.run_install("--agent", "codex").returncode, 0)
        text = self.read("seat", "codex", "AGENTS.md")
        self.assertIn(self.path("seat", "pact").replace(os.sep, "/") + "/check.py", text)
        self.assertTrue(os.path.isfile(self.path("seat", "pact", "check.py")))

    def test_dry_run_writes_nothing(self):
        os.makedirs(self.path(".codex"))
        r = self.run_install("--dry-run")
        self.assertEqual(r.returncode, 0)
        self.assertIn("would write", r.stdout)
        self.assertFalse(os.path.exists(self.path(".codex", "AGENTS.md")))
        self.assertFalse(os.path.exists(self.path(".wicked-pact")))

    def test_no_agent_found_says_so(self):
        r = self.run_install()
        self.assertEqual(r.returncode, 1)
        self.assertIn("no agent config directory found", r.stderr)
        self.assertFalse(os.path.exists(self.path(".wicked-pact")))


if __name__ == "__main__":
    unittest.main()
