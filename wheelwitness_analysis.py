import hashlib
import json
import zipfile
from collections import defaultdict
from pathlib import Path

from wheelwitness import analyze, portability


def category(name: str) -> str:
    key = name.lower()
    if key.endswith((".pth", "/entry_points.txt")):
        return "startup"
    if key.endswith((".so", ".pyd", ".dll", ".dylib")):
        return "native"
    if key.endswith((".py", ".pyc", ".pyi")):
        return "python"
    if ".dist-info/" in key:
        return "metadata"
    return "data"


def describe(path: Path) -> tuple[dict, dict]:
    integrity = analyze(path)
    audit = portability(path)
    entries = {}
    with zipfile.ZipFile(path) as z:
        for item in z.infolist():
            if item.is_dir() or item.filename.endswith(
                (".dist-info/RECORD", ".dist-info/RECORD.jws", ".dist-info/RECORD.p7s")
            ):
                continue
            entries[item.filename] = hashlib.sha256(z.read(item)).hexdigest()
    canonical = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    with path.open("rb") as stream:
        archive = hashlib.file_digest(stream, "sha256").hexdigest()
    return entries, {
        "archive_sha256": archive,
        "payload_sha256": hashlib.sha256(canonical).hexdigest(),
        "integrity": integrity,
        "portability": audit,
    }


def compare(before: Path, after: Path) -> dict:
    old, a = describe(before)
    new, b = describe(after)
    removed = old.keys() - new.keys()
    added = new.keys() - old.keys()
    changes = sorted(k for k in old.keys() & new.keys() if old[k] != new[k])
    groups = defaultdict(lambda: [[], []])
    for name in sorted(removed):
        groups[old[name]][0].append(name)
    for name in sorted(added):
        groups[new[name]][1].append(name)
    moved = []
    ambiguous = []
    for left, right in groups.values():
        if len(left) == len(right) == 1:
            moved.append({"before": left[0], "after": right[0]})
            removed.remove(left[0])
            added.remove(right[0])
        elif left and right:
            ambiguous.append({"removed": left, "added": right})
    review = defaultdict(list)
    for name in sorted(set(changes) | added | {item["after"] for item in moved}):
        review[category(name)].append(name)
    return {
        "before": a,
        "after": b,
        "same_archive": a["archive_sha256"] == b["archive_sha256"],
        "same_payload": old == new,
        "added": sorted(added),
        "removed": sorted(removed),
        "changed": changes,
        "moved": moved,
        "ambiguous": ambiguous,
        "review": dict(review),
        "path_changes": len(changes) + len(added) + len(removed) + len(moved),
        "candidate_integrity_issues": sum(map(len, b["integrity"].values())),
        "candidate_portability_issues": sum(map(len, b["portability"].values())),
    }
