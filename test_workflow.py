import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import wheelwitness_analysis as feature

ROOT = Path(__file__).resolve().parent


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def save(self, data, filename="input.json"):
        path = self.folder / filename
        path.write_text(json.dumps(data), encoding="utf8")
        return path

    def invoke(self, *extra):
        return subprocess.run(
            [
                sys.executable,
                *["wheelwitness.py", "sample.zip", "--compare", "sample.zip"],
                *extra,
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
            timeout=15,
        )

    def test_exact_ceiling(self):
        run = self.invoke("--limit", "path_changes=0")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout)["compare"]["path_changes"], 0)

    def test_multiple_checks(self):
        run = self.invoke("--limit", "path_changes=0", "--limit", "path_changes=-1")
        self.assertEqual(run.returncode, 1, run.stderr)
        self.assertEqual(
            [r["passed"] for r in json.loads(run.stdout)["checks"]], [True, False]
        )

    def test_invalid_ceiling(self):
        for arg in (
            "missing=2",
            "path_changes=nan",
            "path_changes=inf",
            "path_changes",
        ):
            run = self.invoke("--limit", arg)
            self.assertEqual(run.returncode, 2)
            self.assertNotIn("Traceback", run.stderr)
            self.assertFalse(run.stdout)

    def make(self, name, entries):
        import zipfile

        p = self.folder / name
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("x.dist-info/RECORD", "x.dist-info/RECORD,,\n")
            for k, v in entries:
                z.writestr(k, v)
        return p

    def test_reordered(self):
        files = [("x", "1"), ("y", "2")]
        r = feature.compare(self.make("a", files), self.make("b", files[::-1]))
        self.assertTrue(r["same_payload"])
        self.assertFalse(r["same_archive"])
        self.assertEqual(r["candidate_integrity_issues"], 2)

    def test_move(self):
        r = feature.compare(
            self.make("a", [("x", "1")]), self.make("b", [("y.pth", "1")])
        )
        self.assertEqual(r["review"]["startup"], ["y.pth"])
        self.assertEqual(len(r["moved"]), 1)

    def test_ambiguous(self):
        r = feature.compare(
            self.make("a", [("x", "1"), ("y", "1")]), self.make("b", [("z", "1")])
        )
        self.assertFalse(r["moved"])
        self.assertEqual(len(r["ambiguous"]), 1)
