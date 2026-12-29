import os
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

from synapse.__main__ import demo
from synapse.core import Radar, git, scan
from synapse.insights import rank
from synapse.relay import Remote, server


class Release(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()
        demo(self.root)

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(content)

    def test_index_only(self):
        git(self.root, "add", "pricing.py")
        git(self.root, "restore", "--source=HEAD", "--worktree", "pricing.py")
        self.assertFalse(scan(self.root)["echo"])
        self.assertEqual(scan(self.root, staged=True)["echo"][0]["restored"], 1)

    def test_index_import(self):
        self.write("example.py", "import cart")
        git(self.root, "add", "example.py")
        self.write("example.py", "import receipts")
        self.assertIn(["cart.py", "example.py"], scan(self.root, staged=True)["edges"])

    def test_web(self):
        self.write("lib/index.ts", "export function hello() { return 1 }")
        self.write("app.jsx", "import {hello} from './lib'")
        self.write("app.test.tsx", "const view = require('./app')")
        d = scan(self.root, simulate="lib/index.ts")
        self.assertEqual(d["distance"]["app.test.tsx"], 2)
        self.assertIn("hello", d["changes"]["lib/index.ts"])
        self.assertEqual(d["tests"], ["app.test.tsx"])

    def test_java(self):
        self.write("Fee.java", "package pay; public class Fee {}")
        self.write("FeeTest.java", "package check; import pay.Fee; class FeeTest {}")
        self.assertEqual(
            scan(self.root, simulate="Fee.java")["tests"], ["FeeTest.java"]
        )

    def test_cycle(self):
        self.write("a.ts", "import './b'")
        self.write("b.ts", "import './a'")
        self.assertEqual(scan(self.root)["cycles"], [["a.ts", "b.ts"]])

    def test_training(self):
        rows = [
            {"files": ["api.py"], "fix": True},
            {"files": ["helpers.py"], "fix": False},
        ] * 4
        self.assertGreater(rank(rows, ["api.py"])[0]["weight"], 0)
        self.assertFalse(rank(rows[:2], ["api.py"]))

    def test_malformed_peer(self):
        with tempfile.TemporaryDirectory() as td:
            self.write("example.py", "import cart")
            (Path(td) / "old.pulse").write_text("broken")
            self.assertEqual(Radar(Path(td), "one").update("main", {}), [])

    def test_relay(self):
        with patch.dict(os.environ, SYNAPSE_TOKEN="test" * 12):
            hub = server(0)
            self.addCleanup(hub.server_close)
            self.addCleanup(hub.shutdown)
            threading.Thread(target=hub.serve_forever, daemon=True).start()
            url = "http://127.0.0.1:" + str(hub.server_port)
            a, b = Remote(url, "a"), Remote(url, "b")
            changes = {"api.py": ["get"]}
            a.update("main", changes)
            self.assertEqual(b.update("feature", changes)[0]["overlap"], changes)
            a.close()
            self.assertEqual(b.update("feature", changes), [])
            with (
                patch.dict(os.environ, SYNAPSE_TOKEN="other" * 10),
                self.assertRaises(HTTPError),
            ):
                Remote(url, "unknown").update("main", {})

    def test_invalid_relay(self):
        with self.assertRaises(ValueError):
            Remote("http://example.org", "a")

    def test_data_escape(self):
        self.write("a <tag>.py", "import cart")
        self.assertIn("a <tag>.py", scan(self.root)["files"])
