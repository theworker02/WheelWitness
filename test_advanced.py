import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import wheelwitness as app

ROOT = Path(__file__).resolve().parent


class AdvancedTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "input"

    def save(self, obj):
        self.path.write_text(json.dumps(obj), encoding="utf8")
        return self.path

    def test_command(self):
        proc = subprocess.run(
            [sys.executable, *["wheelwitness.py", "sample.zip", "--portability"]],
            cwd=ROOT,
            capture_output=True,
            check=False,
            text=True,
            timeout=10,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)["portability"]
        self.assertEqual(result, {"collisions": [], "conflicts": [], "warnings": []})

    def test_collisions(self):
        import zipfile

        with zipfile.ZipFile(self.path, "w") as z:
            for name in ("Foo", "foo", "FOO/file", "AUX.txt", "../bad"):
                z.writestr(name, "x")
        report = app.portability(self.path)
        self.assertEqual(report["collisions"], [["Foo", "foo"]])
        self.assertEqual(len(report["conflicts"]), 1)
        self.assertEqual(len(report["warnings"]), 2)

    def test_unicode(self):
        import zipfile

        with zipfile.ZipFile(self.path, "w") as z:
            z.writestr("e\u0301", "x")
            z.writestr("\u00e9", "y")
        self.assertEqual(len(app.portability(self.path)["collisions"]), 1)
