"""Exercise two real dashboard processes and their shared heartbeat."""

import json
import sys
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen
from synapse.__main__ import demo
from synapse.core import git

with tempfile.TemporaryDirectory() as folder:
    root = Path(folder)
    processes = []
    urls = []
    try:
        for name in ["A", "B"]:
            repo = root / name
            repo.mkdir()
            demo(repo)
            proc = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "synapse",
                    "--repo",
                    str(repo),
                    "--share",
                    str(root / "sync"),
                    "--name",
                    name,
                    "--no-browser",
                ],
                stdout=subprocess.PIPE,
                text=True,
            )
            processes.append(proc)
            urls.append(proc.stdout.readline().split()[0])

        def snapshot():
            with urlopen(urls[1] + "/data", timeout=10) as response:
                return json.load(response)

        with urlopen(urls[0], timeout=10) as response:
            assert b"CodeRipple" in response.read()
        assert snapshot()["peers"][0]["overlap"] == {"pricing.py": ["total"]}
        git(repo, "restore", "pricing.py")
        for _ in range(20):
            time.sleep(0.5)
            if not snapshot()["changes"]:
                break
        assert not snapshot()["peers"][0]["overlap"]
        print("Two live dashboards detected overlap and cleared it after restore.")
    finally:
        for proc in processes:
            proc.terminate()
            proc.wait(timeout=8)
