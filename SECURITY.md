# Security and data handling

WheelWitness reads files with your user permissions. Use bounded inputs from known sources. Analysis can consume memory proportional to the data and results. Run large jobs under appropriate resource limits.

Pair this with an independently trusted source of release hashes. A package can contain a consistent RECORD and still have an untrusted origin.

The report embeds the full JSON result. Filtering is a viewing aid and does not redact data. Keep reports outside public directories. Only open reports generated from code you trust. The exporter uses exclusive file creation and escapes input before embedding it.

For vulnerabilities, use GitHub's private reporting option if available. Otherwise contact the maintainer privately before posting technical details. Include the version, platform, impact and a minimal synthetic reproducer. Never attach real inventories, credentials or customer exports to public issues.
