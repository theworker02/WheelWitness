import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = [HERE / name for name in ["sample.zip"]]


class CommandTests(unittest.TestCase):
    def invoke(self, first=FILES[0]):
        return subprocess.run(
            [sys.executable, HERE / "wheelwitness.py", first, *FILES[1:]],
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )

    def test_example(self):
        run = self.invoke()
        self.assertEqual(run.returncode, 0, run.stderr)
        result = json.loads(run.stdout)
        self.assertEqual(result, {"changed": [], "missing": [], "extra": []})

    def test_missing(self):
        with tempfile.TemporaryDirectory() as folder:
            missing = Path(folder) / "missing"
            self.assertEqual(self.invoke(missing).returncode, 2)
            self.assertFalse(missing.exists())

    def test_directory(self):
        self.assertEqual(self.invoke(HERE).returncode, 2)

    def test_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad"
            path.write_bytes(b"bad zip")
            run = self.invoke(path)
            self.assertEqual(run.returncode, 2)
            self.assertFalse(run.stdout)
            self.assertNotIn("Traceback", run.stderr)

    def test_empty(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "empty"
            path.write_bytes(b"")
            self.assertEqual(self.invoke(path).returncode, 2)

    def test_changed_member(self):
        import zipfile

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "changed.zip"
            with zipfile.ZipFile(FILES[0]) as src, zipfile.ZipFile(path, "w") as out:
                for name in src.namelist():
                    out.writestr(
                        name, b"changed" if name == "demo.py" else src.read(name)
                    )
            self.assertEqual(
                json.loads(self.invoke(path).stdout)["changed"], ["demo.py"]
            )
