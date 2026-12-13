# WheelWitness

**Find wheel members that collide or become unsafe on another filesystem before installation.**

## Try the advanced analysis

~~~sh
python wheelwitness.py sample.zip --portability
~~~

The audit compares normalized Unicode and case-folded paths, checks Windows device names and trailing punctuation, and reports symlinks, unsafe paths and file versus directory conflicts. It reads ZIP metadata without extracting or importing code. The sample has no portability warnings. Run the same command against your wheel to review the member names involved.

The heuristic is deliberately conservative. Filesystem rules vary. A clean audit cannot establish package safety, publisher identity or installation compatibility. RECORD checks still run first.

The extra report appears under "portability". Omit --portability for the original JSON shape. For Python callers, call analyze first to validate the inputs, then call portability with the same paths.

<details>
<summary>Example output for the portability field</summary>

~~~json
{
  "collisions": [],
  "conflicts": [],
  "warnings": []
}
~~~

</details>

## Basic usage

From this directory on Windows, macOS or Linux with Python 3.11+.

```sh
python wheelwitness.py sample.zip
python -m unittest -v
```

## Baseline input and interpretation

Pass a wheel or ZIP with one .dist-info/RECORD. The fixture is a minimal ZIP for testing only. Strict subset with SHA-256, no detached signatures, 64 MiB total uncompressed size. Rejects malformed archives. A match proves internal consistency only. It cannot authenticate the author.

## Integration

Import `analyze` from `wheelwitness` and pass pathlib.Path objects in the same order as the CLI. The CLI writes JSON to stdout and exits 0 on analysis, including findings. Invalid input exits 2. Use the JSON fields to set your own automation policy.

## Scope

Version 0.2.0. Uses only the Python standard library. Use trusted, bounded files and treat reports as potentially sensitive. Examples are synthetic. No network access or telemetry.

MIT © 2026 Magnexis
