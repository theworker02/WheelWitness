<p align="center"><img src="assets/logo.svg" width="90" height="90" alt="WheelWitness logo"></p>
<h1 align="center">WheelWitness</h1>
<p align="center">Compare Python wheel payloads, verify RECORD entries and identify cross-platform filename collisions without installing code.</p>
<p align="center"><a href="#quick-start">Quick start</a> · <a href="#reading-the-report">Report guide</a> · <a href="docs/reference.md">Reference</a> · <a href="CHANGELOG.md">Changes</a> · <a href="LICENSE">MIT license</a></p>

## About

Two wheels can have different archive hashes yet contain the same code. WheelWitness compares uncompressed members separately from ZIP metadata, checks each recorded digest and surfaces paths that may conflict on another filesystem.

WheelWitness is a local Python tool from Magnexis. You can pipe results into another process, check a threshold in a build or send a colleague a self-contained HTML report. Analysis runs on your machine without a server, an account or third-party runtime packages.

![WheelWitness offline report showing candidate review from the supplied fixture](assets/report.png)

## Quick start

Use Python 3.11 or newer on Windows, macOS or Linux. Download the [release source](https://github.com/theworker02/WheelWitness/releases/latest) and extract it, or clone the repository.

~~~sh
git clone https://github.com/theworker02/WheelWitness.git
cd WheelWitness
python wheelwitness.py --version
~~~

From the repository root, run the small synthetic example first.

~~~sh
python wheelwitness.py sample.zip
~~~

To inspect the wheel comparison results, run

~~~sh
python wheelwitness.py sample.zip --compare sample.zip --limit path_changes=0 --html review.html
~~~

Open the new file in your browser. The terminal still prints JSON. A report cannot replace an existing file, so choose a different filename for the next run. If your system uses python3 or py, substitute that executable for python.

## Reading the report

The sample compares an archive with itself. Both digests agree. The comparison is a reproducible control for a later comparison of two distinct builds.

The screenshot uses this same example. The table shows **candidate review**. Use the column headings to sort, type in the filter to narrow the rows, or expand the JSON to inspect the complete analysis. Bars compare the absolute values in the second column. The numbers retain their signs. **Save JSON** always exports the full result. **Print report** uses the visible table.

Pair this with an independently trusted source of release hashes. A package can contain a consistent RECORD and still have an untrusted origin.

## Input contract

Pass a wheel or ZIP with one .dist-info/RECORD. The fixture is a minimal ZIP for testing only. Strict subset with SHA-256, no detached signatures, 64 MiB total uncompressed size. Rejects malformed archives. A match proves internal consistency only. It cannot authenticate the author.

See the [command reference](docs/reference.md) for assumptions, output fields, and the interpretation of edge cases. The [example JSON](example-report.json) is a complete result you can use to develop an integration.

## Choosing an analysis

### Wheel comparison

Compare a baseline wheel with a candidate. A deterministic digest includes sorted member paths and uncompressed content hashes, excluding RECORD and detached RECORD signatures. ZIP ordering, timestamps and compression are ignored for this digest. The full archive digest still covers these bytes. Both RECORD reports and portability checks are included.

Unique identical-content filename moves are paired. Repeated content remains ambiguous. Review import-time files, native libraries and metadata separately. A matching payload digest says nothing about provenance or permission changes. No member is executed, extracted or imported. This mode inherits the 64 MiB size cap and strict RECORD subset.

### Find wheel members that collide or become unsafe on another filesystem before installation

~~~sh
python wheelwitness.py sample.zip --portability
~~~

The audit compares normalized Unicode and case-folded paths, checks Windows device names and trailing punctuation, and reports symlinks, unsafe paths and file versus directory conflicts. It reads ZIP metadata without extracting or importing code. The sample has no portability warnings. Run the same command against your wheel to review the member names involved.

The heuristic is deliberately conservative. Filesystem rules vary. A clean audit cannot establish package safety, publisher identity or installation compatibility. RECORD checks still run first.

The selectors can be combined in one invocation. The default mode reports an index of sections in HTML. Use the compare option to see the dedicated table shown above.

## Build checks

Use repeatable limits when a result should affect a build. Each check uses a numeric field in the compare object. Equality passes. Base your threshold on representative inputs. The value below intentionally fails against the bundled sample.

~~~sh
python wheelwitness.py sample.zip --compare sample.zip --limit path_changes=-1
~~~

| Status | Meaning | Action |
| --- | --- | --- |
| 0 | Analysis completed and all supplied limits passed | Read the JSON before interpreting findings |
| 1 | A measured value exceeded a limit | Inspect the checks array and the report |
| 2 | A command, input or file operation was invalid | Read standard error and correct the invocation |

## Troubleshooting

- **The output file already exists.** Choose a fresh path with an .html suffix in a writable folder.
- **A field is missing.** Check the selector and compare your result with the example. The default command omits optional analyses.
- **The report opens without the interactive table.** Allow local scripts for this trusted file or use the JSON section. The report makes no network requests.
- **A fixture cannot be found.** Run the command from the extracted project directory. Keep the Python modules and assets folder together.

## Development

~~~sh
python -m unittest -v
python wheelwitness.py --help
~~~

Start with [the contribution guide](CONTRIBUTING.md) for repository structure and validation steps. Read [security and data handling](SECURITY.md) before sharing inputs or reports.

## License

Released under the [MIT License](LICENSE) by Magnexis.
