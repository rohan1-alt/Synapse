import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from synapse.__main__ import demo
from synapse.core import Radar, git, scan


class Repository(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        demo(self.root)

    def test_echo(self):
        (hit,) = scan(self.root)["echo"]
        self.assertEqual((hit["lost"], hit["restored"]), (1, 1))

    def test_clean(self):
        git(self.root, "restore", "pricing.py")
        self.assertFalse(scan(self.root)["changes"])

    def test_staged(self):
        git(self.root, "add", "pricing.py")
        self.assertEqual(scan(self.root)["changes"], {"pricing.py": ["total"]})

    def test_simulate(self):
        data = scan(self.root, simulate="orders.py")
        self.assertEqual(data["tests"], ["test_orders.py"])
        self.assertEqual(data["distance"]["reports.py"], 2)

    def test_deleted(self):
        (self.root / "pricing.py").unlink()
        self.assertEqual(scan(self.root)["distance"]["checkout.py"], 2)

    def test_relative(self):
        (self.root / "pkg").mkdir()
        (self.root / "pkg/a.py").write_text("from . import b")
        (self.root / "pkg/b.py").write_text("from . import a")
        self.assertEqual(
            scan(self.root, simulate="pkg/a.py")["distance"]["pkg/b.py"], 1
        )

    def test_base(self):
        self.assertFalse(scan(self.root, "HEAD~1")["changes"])

    def test_first_commit(self):
        git(self.root, "restore", "pricing.py")
        git(self.root, "switch", "--orphan", "new")
        (self.root / "hello world.py").write_text("def hi(): pass")
        self.assertEqual(scan(self.root)["changes"], {"hello world.py": ["hi"]})

    def test_team(self):
        with TemporaryDirectory() as directory:
            a, b = [Radar(Path(directory), name) for name in ("Alice", "Bob")]
            changes = scan(self.root)["changes"]
            a.update("first", changes)
            (peer,) = b.update("second", changes)
            self.assertEqual(peer["overlap"], {"pricing.py": ["total"]})
            a.close()
            self.assertEqual(b.update("second", changes), [])

    def test_invalid_python(self):
        (self.root / "bad.py").write_text("def (")
        self.assertTrue(scan(self.root)["warnings"])
