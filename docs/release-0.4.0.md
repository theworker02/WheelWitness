# WheelWitness 0.4.0

Compare Python wheel payloads, verify RECORD entries and identify cross-platform filename collisions without installing code.

## Highlights

- Separate wheel payload changes from differences in ZIP packaging.
- Save a portable offline report with --html. Filter and sort candidate review, inspect the original JSON, or print the results.
- Use --limit to apply repeatable numeric ceilings with distinct exit codes for findings and invalid inputs.
- Updated documentation, tested examples and a dedicated project mark.

## Getting started

Download and extract the source archive. Run this command from its root with Python 3.11 or newer.

~~~sh
python wheelwitness.py sample.zip --compare sample.zip --html review.html
~~~

The sample compares an archive with itself. Both digests agree. The comparison is a reproducible control for a later comparison of two distinct builds.

## Compatibility

Existing invocations retain JSON on standard output. Keep the entire source folder together. No third-party runtime packages are needed. Reports contain the full analysis and should be shared only with authorized readers.

Pair this with an independently trusted source of release hashes. A package can contain a consistent RECORD and still have an untrusted origin.
