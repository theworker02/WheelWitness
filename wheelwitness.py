"""Verify Python wheel contents against SHA-256 RECORD entries in memory."""

import argparse
import base64
import csv
import hashlib
import io
import json
import zipfile
import zlib
from pathlib import Path

LIMIT = 64 * 1024 * 1024


def inspect(z: zipfile.ZipFile) -> dict:
    files = [x for x in z.infolist() if not x.is_dir()]
    names = {x.filename for x in files}
    if len(names) != len(files) or sum(x.file_size for x in files) > LIMIT:
        raise ValueError("Duplicate or oversized members")
    (record,) = [n for n in names if n.endswith(".dist-info/RECORD")]
    expected = {}
    for name, digest, size in csv.reader(
        io.StringIO(z.read(record).decode("utf8")), strict=True
    ):
        if not name or name in expected:
            raise ValueError("Invalid RECORD")
        expected[name] = (digest, size)
    if expected.get(record) != ("", ""):
        raise ValueError("Invalid self entry")
    changed = []
    for name in sorted((names & expected.keys()) - {record}):
        data = z.read(name)
        token = (
            base64.urlsafe_b64encode(hashlib.sha256(data).digest()).decode().rstrip("=")
        )
        if expected[name] != ("sha256=" + token, str(len(data))):
            changed.append(name)
    return {
        "changed": changed,
        "missing": sorted(expected.keys() - names),
        "extra": sorted(names - expected.keys()),
    }


def analyze(path0: Path) -> dict[str, object]:
    try:
        with zipfile.ZipFile(path0) as z:
            return inspect(z)
    except (zipfile.BadZipFile, zlib.error, RuntimeError, csv.Error, EOFError) as exc:
        raise ValueError("Unreadable archive") from exc


def portability(path: Path) -> dict:
    import stat
    import unicodedata

    devices = {"con", "prn", "aux", "nul"} | {
        prefix + str(i) for prefix in ("com", "lpt") for i in range(1, 10)
    }
    buckets = {}
    files = set()
    warnings = []
    with zipfile.ZipFile(path) as archive:
        for member in archive.infolist():
            name = member.filename
            parts = name.replace("\\", "/").removesuffix("/").split("/")
            key = tuple(
                unicodedata.normalize("NFC", part).casefold().rstrip(" .")
                for part in parts
            )
            reasons = []
            if "\\" in name or any(p in {"", ".", ".."} for p in parts):
                reasons.append("unsafe_path")
            if any(
                p.endswith((" ", ".")) or any(c in '<>:"|?*' or ord(c) < 32 for c in p)
                for p in parts
            ):
                reasons.append("windows_path")
            if any(p.split(".")[0].rstrip() in devices for p in key):
                reasons.append("reserved_device")
            if stat.S_ISLNK(member.external_attr >> 16):
                reasons.append("symlink")
            if reasons:
                warnings.append({"member": name, "reasons": reasons})
            buckets.setdefault(key, []).append(name)
            if not member.is_dir():
                files.add(key)
    conflicts = []
    for key, names in buckets.items():
        for i in range(1, len(key)):
            if key[:i] in files:
                conflicts.append({"prefix": buckets[key[:i]], "children": names})
    return {
        "collisions": [sorted(v) for v in buckets.values() if len(v) > 1],
        "conflicts": conflicts,
        "warnings": warnings,
    }


def evaluate_limits(report: dict, limits: list[str]) -> list[dict]:
    """Require every requested numeric ceiling to be satisfied."""
    import math

    checks = []
    for rule in limits:
        field, sep, raw = rule.partition("=")
        actual = report.get(field)
        if not sep or type(actual) not in (int, float):
            raise ValueError(
                "Input limit must reference a numeric field in the new analysis"
            )
        maximum = int(raw) if raw.lstrip("-").isdigit() else float(raw)
        if not math.isfinite(maximum) or not math.isfinite(actual):
            raise ValueError("Input limits must be finite")
        checks.append(
            {
                "field": field,
                "maximum": maximum,
                "actual": actual,
                "passed": actual <= maximum,
            }
        )
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path0", type=Path, metavar="SAMPLE")
    parser.add_argument(
        "--portability",
        action="store_true",
        help="Find wheel members that collide or become unsafe on another filesystem before installation.",
    )
    parser.add_argument(
        "--compare",
        type=Path,
        help="Separate wheel payload changes from differences in ZIP packaging.",
    )
    parser.add_argument(
        "--limit",
        action="append",
        default=[],
        metavar="FIELD=MAX",
        help="Fail with status 1 if a numeric compare metric exceeds its ceiling. Repeatable.",
    )
    parser.add_argument(
        "--html",
        type=Path,
        metavar="NEW_FILE.html",
        help="Save an offline report without overwriting an existing file",
    )
    parser.add_argument("--version", action="version", version="%(prog)s 0.4.0")
    args = parser.parse_args()
    if args.limit and not (args.compare is not None):
        parser.error("--limit requires --compare")
    try:
        result = analyze(args.path0)
        if args.portability:
            result["portability"] = portability(args.path0)
        if args.compare is not None:
            from wheelwitness_analysis import compare

            report = compare(args.path0, args.compare)
            result["compare"] = report
            if args.limit:
                result["checks"] = evaluate_limits(report, args.limit)
        payload = json.dumps(result, indent=2, allow_nan=False)
        if args.html is not None:
            from report_view import export_report

            export_report(args.html, payload)
        print(payload)
        if any(not check["passed"] for check in result.get("checks", [])):
            raise SystemExit(1)
    except FileExistsError:
        parser.error("Report destination already exists. Choose a new .html filename.")
    except ValueError as exc:
        if type(exc) is ValueError and exc.args and str(exc).startswith("Input "):
            parser.error(str(exc))
        parser.error(
            "Invalid data or metric limit. Check input schema and FIELD=MAX values."
        )
    except (
        OSError,
        IndexError,
        TypeError,
        KeyError,
        AttributeError,
        OverflowError,
        RecursionError,
    ) as exc:
        parser.error(
            f"Cannot process input ({type(exc).__name__}). Check input files and the format in README.md."
        )


if __name__ == "__main__":
    main()
