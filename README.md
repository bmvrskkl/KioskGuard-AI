# KioskGuard AI
**Autonomous incident investigation for service continuity in distributed ticketing kiosks**

Sowndhariya and Harshad • Shaastra 2027 • Level 1 • AI-assisted project

[Captioned demo](Demo.mp4) · [Technical design](Design.pdf) · [Credits and disclosure](CREDITS.md) · [Usage](USAGE.md)

A slow kiosk and an overloaded concourse can look alike to a passenger. KioskGuard reads a synthetic metro data platform to investigate the difference. It compares stations, follows the transaction trail, tests competing explanations and reports uncertainty. It cannot change services, issue refunds or operate devices.

## 1. Review immediately
Download and extract the repository. Open **KioskGuard.html** locally in a modern browser. This offline view replays the 36 exported investigations and does not need a server. Select KG-015, inspect Hypotheses, then expand E5, E6 and E8 under Evidence. Compare KG-002, a queue surge with healthy recorded services. Save report exports a local review copy.

## 2. Run the real agent
From the extracted repository root, with [uv](https://docs.astral.sh/uv/) installed, run:

```sh
uv run start.py
```

This launches the local desk at http://127.0.0.1:8765/ and opens the browser. The first run downloads DuckDB and builds the database from seed if compressed blocks are absent. Allow several minutes and 2 GB of free disk space. A full archive with blocks restores a verified database instead. The server shows saved reports until you click **Investigate**. Wait for “Fresh local run”. Use Ctrl+C to stop. No API key or account required.

**Fast one-window run** from the supplied example, without generating the full dataset:

```sh
uv run --with-requirements requirements.txt agent.py 15 --db inputs/example.duckdb
```

If uv is unavailable, use a Python 3.12 virtual environment, install requirements.txt with pip and run python start.py. Linux with CPython 3.12 and DuckDB 1.4.4 was used for testing. Mac and Windows execution were not independently verified.

## 3. Challenge the diagnosis
- KG-015 • 653 paid attempts without QR issuance. The producer and reader disagree. E6 shows invalid records. Select Withhold audit and Investigate again. The diagnosis should become unresolved. Restore all evidence before the next run.
- KG-002 • 1,039 waits longer than a minute. Compare arrivals and stage observations before blaming a machine.
- KG-004 • two simultaneous mechanisms in different zones.
- KG-023 • unsupported alert, no observed service breach.
- KG-025 and KG-035 • unknown mechanism. KG-034 • incomplete evidence.
- KG-001 • issuer access problem. A timeout or denial is not proof of a debit.

## 4. CLI and tests
After starting the desk once or running `uv run start.py --restore`, use these from the same directory:

```sh
uv run --with-requirements requirements.txt agent.py 15
uv run --with-requirements requirements.txt agent.py 15 --omit audit
uv run --with-requirements requirements.txt test.py
uv run --with-requirements requirements.txt generate.py --out alternate --seed 5729 --attempts 108000
uv run --with-requirements requirements.txt agent.py 4 --db alternate/evidence/network.duckdb
uv run --with-requirements requirements.txt batch.py alternate new_results
```

The last command evaluates the alternate simulator output with its separate answer key. Alternative seeds change window order. To reproduce the published benchmark, run generate.py with just --out reproduction and then batch.py reproduction scores. build.py is a developer utility to rebuild static review assets and compressed blocks from data/evidence/network.duckdb and outputs/*.json. Run in a disposable copy. Do not give the investigator access to evaluation labels. Batch scoring is separate from diagnosis.

### Optional hosted planner
Only if authorized for external API use, configure OPENAI_API_KEY privately in the process environment and pass --hosted to agent.py. It can incur charges. Never put keys in a file committed to GitHub. Only local hypothesis names, statuses, tool schemas and utility scores are sent. A missing key, failure or disallowed selection reverts to local planning. This mode was tested with mocks and missing-key fallback only. Published results use local symbolic search and statistics.

## What is supplied
- agent.py, planner.py and start.py implement the investigator, optional planner and local desk. desk.html is the template. The browser never chooses a root cause.
- inputs/example.duckdb contains a complete Day 15 evidence subset. inputs/signals.csv gives starting signals. See [Data dictionary](SCHEMA.md) for the full input and output format. Only trusted synthetic databases matching this schema are supported.
- outputs/01.json through 36.json contain diagnoses, supporting observations, source references, tool purposes, timeline, changing hypothesis states and usage. KioskGuard.html is the human-readable equivalent. outputs/comparison.csv contains evaluator-only scores. It is never loaded by agent.py.
- [Design](Design.pdf) covers architecture, extension, safeguards and limits. [Usage](USAGE.md) separates model usage from development assistance.

## Limits
The 36 cases are sampled half-hour windows, not a continuous month. The engine groups alerts within a selected window, then reads all stage observations in that interval. Snapshots can postdate the first alert. The tests cover three synthetic journey paths and nine mechanism families. A new data source needs normalization. Unknown or contradictory evidence should be escalated to an engineer. The human remains responsible for any intervention. No automatic remediation, live operator data, calibrated passenger counts or proven savings are claimed.

## Reading a case
Each case selects a simulated operating interval. The first abnormal alert appears above Diagnosis. The agent checks all associated records in that period, so two independent failures can appear in one report. Priority measures urgency. Confidence measures how well the evidence supports the explanation. A severe problem can have an unknown cause.

- Start with the headline, then follow the recorded steps of one transaction. An exclamation mark marks a slow or failed step. A stage shown as at risk may have no recorded event.
- Compare the same step across zones and expand the list of stations with the most affected attempts. Use the labelled evidence buttons to open the measurements. The amount shown needs reconciliation. It is not proof of lost revenue.
- The suggested check is for the engineer. The report stops here. Save report downloads a JSON copy locally. The app cannot authorize a fix or act on any system. Remediation, validation and rollback packages belong to Level 2.
- The captioned video uses timed screen captures from the working local application. It starts with a saved case, queries the evidence again and tests missing audit data. Durations are edited for readability.
- To regenerate just the offline view from the case exports, run python build.py --desk-only. The prebuilt view is included.

## Evaluation limits
The main and lighter runs are documented in USAGE.md. The lighter run had two disagreements between a planned rush and the measured waiting time. A matching verdict in this simulator does not predict accuracy on unseen incidents. Local diagnosis uses explicit predicates and an adaptive search over evidence sources. It does not train a model, ingest arbitrary production logs, inspect a real Git history or stream live station data.
