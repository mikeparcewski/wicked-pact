import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = os.path.join(ROOT, "agreement", "check.py")

REVIEWER = """import os, sys
prompt = sys.stdin.read()
seen = os.environ.get("SEEN")
if seen:
    with open(seen, "w", encoding="utf-8") as f:
        f.write(prompt)
sys.stdout.write(os.environ["ANSWER"] + "\\n")
"""


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = os.path.join(self.tmp.name, "repo")
        os.makedirs(self.repo)
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "t")
        self.put("app.js", "export const one = 1;\n")
        self.put("AGENTS.md", "# repo\nThis repo is a fixture.\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")
        self.base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo, capture_output=True, text=True).stdout.strip()
        self.task = self.put("../task.md", "Add a two constant.\n")
        self.reviewer = self.put("../reviewer.py", REVIEWER)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, rel, text):
        path = os.path.normpath(os.path.join(self.repo, rel))
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def run_check(self, *args, answer=None, seen=None):
        env = {k: v for k, v in os.environ.items() if k != "AGREEMENT_REVIEW_CMD"}
        if answer is not None:
            env["AGREEMENT_REVIEW_CMD"] = f'"{sys.executable}" "{self.reviewer}"'
            env["ANSWER"] = answer
        if seen:
            env["SEEN"] = seen
        r = subprocess.run([sys.executable, CHECK, *args], cwd=self.repo, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout

    def test_no_change_passes(self):
        code, out = self.run_check("--base", self.base, "--task", self.task)
        self.assertEqual(code, 0)
        self.assertTrue(out.rstrip().endswith("agreement-check: PASSED"))

    def test_without_a_reviewer_it_is_incomplete(self):
        self.put("app.js", "export const one = 1;\nexport const two = 2;\n")
        code, out = self.run_check("--base", self.base, "--task", self.task)
        self.assertEqual(code, 2)
        self.assertIn("AGREEMENT_REVIEW_CMD is not set", out)
        self.assertTrue(out.rstrip().endswith("agreement-check: INCOMPLETE"))

    def test_an_added_suppression_is_a_finding(self):
        self.put("app.js", "// eslint-disable-next-line\nexport const one = 1;\n")
        code, out = self.run_check("--base", self.base, "--task", self.task)
        self.assertEqual(code, 1)
        self.assertIn("MECHANICAL: FINDINGS", out)
        self.assertIn("eslint-disable", out)

    def test_reviewer_pass_fail_and_no_verdict(self):
        self.put("app.js", "export const one = 1;\nexport const two = 2;\n")
        self.assertEqual(self.run_check("--base", self.base, "--task", self.task, answer="VERDICT: PASS")[0], 0)
        self.assertEqual(self.run_check("--base", self.base, "--task", self.task, answer="VERDICT: FAIL")[0], 1)
        code, out = self.run_check("--base", self.base, "--task", self.task, answer="Looks good to me")
        self.assertEqual(code, 2)
        self.assertIn("did not start with VERDICT", out)

    def test_the_reviewer_sees_task_agreements_and_new_files_and_the_index_is_untouched(self):
        self.put("new.js", "export const three = 3;\n")
        seen = os.path.join(self.tmp.name, "seen.txt")
        code, _ = self.run_check("--base", self.base, "--task", self.task, answer="VERDICT: PASS", seen=seen)
        self.assertEqual(code, 0)
        with open(seen, encoding="utf-8") as f:
            prompt = f.read()
        self.assertIn("# Agreement review", prompt)
        self.assertIn("Add a two constant.", prompt)
        self.assertIn("Working agreement (wicked-pact)", prompt)
        self.assertIn("This repo is a fixture.", prompt)
        self.assertIn("export const three = 3;", prompt)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=self.repo, capture_output=True, text=True).stdout
        self.assertIn("?? new.js", status)

    def test_without_a_base_or_remote_it_is_incomplete(self):
        code, out = self.run_check("--task", self.task)
        self.assertEqual(code, 2)
        self.assertIn("cannot find a base commit", out)


if __name__ == "__main__":
    unittest.main()
