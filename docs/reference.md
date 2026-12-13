# WheelWitness reference

## Workflow

1. Run the baseline command to validate the inputs and establish a reference.
2. Enable the dedicated analysis and review its numeric fields.
3. Apply limits only after checking the units and missing-value conventions.
4. Archive the JSON with the tool version and input provenance. An HTML report retains its JSON, even when rows are filtered out.

| Purpose | Command |
| --- | --- |
| Baseline | python wheelwitness.py sample.zip |
| Alternative analysis | python wheelwitness.py sample.zip --portability |
| Wheel comparison | python wheelwitness.py sample.zip --compare sample.zip |

## Input boundaries

Pass a wheel or ZIP with one .dist-info/RECORD. The fixture is a minimal ZIP for testing only. Strict subset with SHA-256, no detached signatures, 64 MiB total uncompressed size. Rejects malformed archives. A match proves internal consistency only. It cannot authenticate the author.

Compare a baseline wheel with a candidate. A deterministic digest includes sorted member paths and uncompressed content hashes, excluding RECORD and detached RECORD signatures. ZIP ordering, timestamps and compression are ignored for this digest. The full archive digest still covers these bytes. Both RECORD reports and portability checks are included.

Unique identical-content filename moves are paired. Repeated content remains ambiguous. Review import-time files, native libraries and metadata separately. A matching payload digest says nothing about provenance or permission changes. No member is executed, extracted or imported. This mode inherits the 64 MiB size cap and strict RECORD subset.

## Report fields

The compare object drives the interactive view. The summary uses path_changes, candidate_integrity_issues, candidate_portability_issues. The table displays category, count. Search operates on displayed cells. Long lists may be easier to process directly from JSON.

The sample compares an archive with itself. Both digests agree. The comparison is a reproducible control for a later comparison of two distinct builds.

## Python usage

~~~python
from pathlib import Path
from wheelwitness import analyze
from wheelwitness_analysis import compare

baseline = analyze(Path("sample.zip"))
report = compare(Path("sample.zip"), Path("sample.zip"))
print(report["path_changes"])
~~~

Use analyze before the optional function so the baseline input validation runs. Library calls raise exceptions instead of returning command exit codes.

## Interpreting results

Pair this with an independently trusted source of release hashes. A package can contain a consistent RECORD and still have an untrusted origin.

The audit compares normalized Unicode and case-folded paths, checks Windows device names and trailing punctuation, and reports symlinks, unsafe paths and file versus directory conflicts. It reads ZIP metadata without extracting or importing code. The sample has no portability warnings. Run the same command against your wheel to review the member names involved.

The heuristic is deliberately conservative. Filesystem rules vary. A clean audit cannot establish package safety, publisher identity or installation compatibility. RECORD checks still run first.

## Report handling

Use --html with a new destination. The page embeds its logo and data and can be opened without this checkout. Numeric display values are rounded for readability. The embedded JSON preserves the original serialized precision. The report contains no remote dependencies.
