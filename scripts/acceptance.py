"""Tests for install.py and check-skills.py. Everything runs in temporary folders."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="godfly-skills-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.claude, self.codex = self.root / "claude", self.root / "codex"
        self.skills = self.claude / "skills"
        self.source = self.root / "source"
        self.write(self.source / "one/SKILL.md", "one v2")
        self.write(self.source / "one/scripts/run.sh", "#!/bin/sh\n").chmod(0o755)
        self.write(self.source / "two/SKILL.md", "two")

    def write(self, path, text):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def install(self, *args, source=None):
        env = dict(os.environ, CLAUDE_CONFIG_DIR=str(self.claude), CODEX_HOME=str(self.codex),
                   HOME=str(self.root))
        return subprocess.run([sys.executable, "-B", str(REPO / "scripts/install.py"), "--from",
                               str(source or self.source), *args], env=env, capture_output=True, text=True)

    def backups(self):
        folder = self.claude / "skill-backups"
        return sorted(folder.iterdir()) if folder.exists() else []


class Install(Base):
    def test_preview_changes_nothing(self):
        self.write(self.skills / "one/SKILL.md", "one v1")
        r = self.install()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("update  one", r.stdout)
        self.assertEqual((self.skills / "one/SKILL.md").read_text(), "one v1")
        self.assertFalse((self.skills / "two").exists())
        self.assertEqual(self.backups(), [])

    def test_update_removes_stale_files_and_keeps_a_backup(self):
        self.write(self.skills / "one/SKILL.md", "one v1")
        self.write(self.skills / "one/old.md", "stale")
        r = self.install("--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual((self.skills / "one/SKILL.md").read_text(), "one v2")
        self.assertFalse((self.skills / "one/old.md").exists())
        self.assertTrue(os.access(self.skills / "one/scripts/run.sh", os.X_OK))
        backup, = self.backups()
        self.assertEqual((backup / "one/old.md").read_text(), "stale")
        self.assertEqual([p.name for p in backup.iterdir()], ["one"])

    def test_second_run_is_a_no_op(self):
        self.claude.mkdir()
        self.assertEqual(self.install("--apply").returncode, 0)
        r = self.install("--apply")
        self.assertIn("Already up to date", r.stdout)
        self.assertEqual(self.backups(), [])

    def test_unmanaged_and_symlinked_skills_are_untouched(self):
        self.write(self.skills / "mine/SKILL.md", "mine")
        self.write(self.root / "elsewhere/SKILL.md", "linked")
        (self.skills / "one").symlink_to(self.root / "elsewhere")
        r = self.install("--apply")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("not managed here: mine", r.stdout)
        self.assertTrue((self.skills / "one").is_symlink())
        self.assertEqual((self.root / "elsewhere/SKILL.md").read_text(), "linked")
        self.assertEqual((self.skills / "mine/SKILL.md").read_text(), "mine")

    def test_retire_moves_to_backup(self):
        self.write(self.skills / "old/SKILL.md", "old")
        r = self.install("--apply", "--retire", "old", "--retire", "never-installed")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.skills / "old").exists())
        backup, = self.backups()
        self.assertEqual((backup / "old/SKILL.md").read_text(), "old")

    def test_bad_input_changes_nothing(self):
        self.write(self.skills / "one/SKILL.md", "one v1")
        for args in (["--retire", "../one"], ["--skill", "missing"], ["--retire", "one"]):
            self.assertNotEqual(self.install("--apply", *args).returncode, 0, args)
        self.assertNotEqual(self.install("--apply", source=self.skills).returncode, 0)
        self.assertEqual((self.skills / "one/SKILL.md").read_text(), "one v1")
        self.assertEqual(self.backups(), [])

    def test_both_hosts(self):
        self.claude.mkdir()
        self.codex.mkdir()
        self.assertEqual(self.install("--apply", "--skill", "two").returncode, 0)
        for host in (self.claude, self.codex):
            self.assertEqual([p.name for p in (host / "skills").iterdir()], ["two"])


class Check(Base):
    def check(self, text, extra=None):
        repo = self.root / "repo"
        shutil.rmtree(repo, ignore_errors=True)
        (repo / "scripts").mkdir(parents=True)
        shutil.copy(REPO / "scripts/check-skills.py", repo / "scripts")
        self.write(repo / "skills/demo/SKILL.md", text)
        self.write(repo / "README.md", "[demo](skills/demo/SKILL.md)")
        for name, body in (extra or {}).items():
            self.write(repo / "skills/demo" / name, body)
        return subprocess.run([sys.executable, "-B", str(repo / "scripts/check-skills.py")],
                              capture_output=True, text=True)

    def test_this_repository_passes(self):
        r = subprocess.run([sys.executable, "-B", str(REPO / "scripts/check-skills.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_good_and_bad_skills(self):
        head = "---\nname: demo\ndescription: Does a thing.\n"
        self.assertEqual(self.check(head + "allowed-tools: Read, Bash(git log:*)\n---\nHi\n").returncode, 0)
        cases = {
            "must match the folder": "---\nname: other\ndescription: x\n---\n",
            "1 to 1024": "---\nname: demo\ndescription: " + "x" * 1025 + "\n---\n",
            "unknown field": head + "allowed_tools: Read\n---\n",
            "quote the description": "---\nname: demo\ndescription: Use this: always\n---\n",
            "does not start on line 1": "\n" + head + "---\n",
            "broken link": head + "---\n[x](missing.md)\n",
        }
        for tools in ("Bash", "Read, Write", "Bash(git:*)", "Bash(*)", "Bash(git *)"):
            r = self.check(head + f"allowed-tools: {tools}\n---\n")
            self.assertIn("pre-approves", r.stdout, tools)
        for message, text in cases.items():
            r = self.check(text)
            self.assertEqual(r.returncode, 1, message)
            self.assertIn(message, r.stdout)
        r = self.check(head + "---\nHi\n", {"orphan.md": "x"})
        self.assertIn("nothing links to this file", r.stdout)


if __name__ == "__main__":
    unittest.main()
