import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from synapse.__main__ import demo
from synapse.core import git, scan
from synapse.generate import cases, generate
from synapse.review import preview, snapshot


class V3(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        demo(self.root)

    def commit(self, name):
        git(self.root, "add", ".")
        git(
            self.root,
            "-c",
            "user.name=Example",
            "-c",
            "user.email=a@example.org",
            "-c",
            "commit.gpgsign=false",
            "commit",
            "-qm",
            name,
        )

    def branch(self, api):
        git(self.root, "restore", "pricing.py")
        git(self.root, "switch", "-c", "api")
        (self.root / "pricing.py").write_text(api)
        self.commit("Update API")
        git(self.root, "switch", "feature/checkout")
        (self.root / "cart.py").write_text(
            "from pricing import total as charge\nvalue = charge(3)\n"
        )
        self.commit("Call pricing")

    def test_clean_text_semantic_failure(self):
        self.branch("def total(price,tax): return price+tax\n")
        before = git(self.root, "status", "--porcelain")
        tip = git(self.root, "rev-parse", "HEAD")
        objects = git(self.root, "count-objects", "-v")
        result = preview(self.root, "api")
        self.assertEqual(result["conflicts"], [])
        self.assertEqual(result["findings"][0]["line"], 2)
        self.assertIn("tax", result["findings"][0]["reason"])
        self.assertEqual(before, git(self.root, "status", "--porcelain"))
        self.assertEqual(tip, git(self.root, "rev-parse", "HEAD"))
        self.assertEqual(objects, git(self.root, "count-objects", "-v"))

    def test_removed(self):
        self.branch("def other(): pass\n")
        self.assertIn("missing", preview(self.root, "api")["findings"][0]["reason"])

    def test_compatible(self):
        self.branch("def total(price, tax=0): return price+tax\n")
        self.assertFalse(preview(self.root, "api")["findings"])

    def test_text_conflict(self):
        self.assertEqual(preview(self.root, "demo-tax")["conflicts"], ["pricing.py"])

    def test_real_snapshot(self):
        (self.root / "new.py").write_text("import pricing")
        self.commit("Add new importer")
        self.assertNotIn(
            ["pricing.py", "new.py"], snapshot(self.root, "HEAD~1")["edges"]
        )
        self.assertIn(["pricing.py", "new.py"], snapshot(self.root, "HEAD")["edges"])

    def test_red_green(self):
        file = self.root / "check.py"
        file.write_text(generate(self.root, scan(self.root)))

        def execute():
            return subprocess.run(
                [sys.executable, "-B", str(file)],
                cwd=self.root,
                capture_output=True,
                check=False,
            )

        failure = execute()
        self.assertIn(b"AssertionError", failure.stderr)
        git(self.root, "restore", "pricing.py")
        self.assertEqual(execute().returncode, 0)

    def test_skip_arbitrary_operations(self):
        self.assertEqual(list(cases('def foo(x): return open("example")')), [])
        self.assertEqual(list(cases("def foo(x): return 2**x")), [])

    def test_no_overwrite(self):
        dest = self.root / "existing.py"
        dest.write_text("untouched")
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "synapse",
                "generate",
                "--repo",
                str(self.root),
                "--output",
                str(dest),
            ],
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertEqual(dest.read_text(), "untouched")
