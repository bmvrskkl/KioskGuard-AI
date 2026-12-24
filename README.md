# KioskGuard AI
**Autonomous incident investigation for service continuity in distributed ticketing kiosks**

Sowndhariya & Harshad · IIT Madras Shaastra – FedEx · Level 1 · Read-only simulation

[Watch the 75-second demo](Demo.mp4) · [Read the subtitles](guide/Demo.srt) · [Explore 36 investigations](guide/reviews.md) · [Technical design](Design.pdf) · [Usage](USAGE.md) · [Credits](CREDITS.md)

## The passenger paid. Where is the ticket?

Imagine a commuter buying a metro ticket. The payment succeeds. The kiosk stays online. No ticket comes out. Should the passenger pay again? Is one printer broken? Could the same thing be happening across the network?

KioskGuard helps the on-call engineer answer the technical questions. It follows a payment through the ticketing software, compares stations, checks competing causes and shows what still needs human review. It cannot charge a passenger, issue a refund or change a machine.

![Case 15 shows the payment succeeded and the ticket data was rejected before printing](guide/payment.png)

### Why this matters

Sowndhariya saw queues around ticket machines at La Défense, where travellers bought single tickets and recharged passes. In Mumbai she noticed slow responses and reluctance to risk a failed payment. These observations inspired the project. All failures, times and monetary amounts here are simulated.

A long queue can mean a rush of arrivals, slow software or both. Conversely, a kiosk can take money without producing a ticket **even when nobody waits a minute**. Engineers need to check whether each transaction finished, alongside availability and queue length.

## Follow one investigation in the demo

**KG-015** means KioskGuard case 15, one half-hour sample. **E** numbers identify evidence in [the exported report](outputs/15.json). A zone groups stations for comparison. A QR ticket carries a scannable code.

| Video | Question | What the agent found |
|---|---|---|
| 0:00 | What triggered the investigation? | Station 8 reported a problem reading ticket data at 08:10 on simulated day 15. |
| 0:06 | How many transactions were affected? | Across 27,778 attempts, 653 had confirmed payments without a QR ticket. Errors involved 168 devices at 42 stations. |
| 0:12 | Is it local or widespread? | At the ticket-reading step, 653 of 2,043 attempts failed in Zone 0 (32%). Other zones recorded 0 of 11,782 at that step. Only attempts reaching this step enter those denominators. |
| 0:18 | Which causes still fit? | Nine possibilities remained after comparing zones. Audit records left five. Execution logs left one, still unproven. |
| 0:24 | Did the ticket reach the printer? | The audit counted 653 rejected records. Sample 388904 stopped when the next service tried to read the ticket, before printing. |
| 0:30 | Why was it rejected? | Settings showed that the sending service used format 2 and the receiving service accepted format 1. Engineers call this a schema mismatch. |
| 0:36 | Did the timing fit? | The version changed at 08:05:31. The first recorded failure followed 19 seconds later. The alert came later still. Timing supports the diagnosis alongside the rejections and incompatible settings. |

![Time-ordered configuration change, first recorded failure and alert](guide/timing.png)

**Business impact.** ₹22,460 in payments needs reconciliation. Actual financial loss is unknown. The 653 attempts may include repeat customers. No wait exceeded 60 seconds in this case. The agent does not estimate missed trains or assume the passengers paid twice.

**Engineer handoff.** Compare the format sent with the one the receiving service accepts. Check rejected records against the version history. The dashboard leaves the decision pending.

### Can the agent admit uncertainty?

At **0:41**, select **Withhold audit** and click **Investigate** again. The payment and ticket records still show the disruption. Without the rejection records the agent cannot substantiate the cause. Urgency stays high while confidence falls to low. Restore **All evidence** afterwards.

![Same payment impact with an unresolved cause when audit records are withheld](guide/uncertain.png)

At **0:51**, [case 2](outputs/02.json) shows 1,039 waits over a minute during a rush, with no observed software breach. At **0:56**, [case 23](outputs/23.json) shows an alert without matching disruption. At **1:01**, the demo returns to the engineer's review. The video uses timed captures from the working application, with close-ups and subtitles.

## What happens inside a kiosk?

| Journey | Recorded steps in a successful attempt | What could go wrong? |
|---|---|---|
| Single ticket | Screen → fare → payment → create QR data → read QR data → print → sync | The payment succeeds but a record is rejected before printing. |
| Metro smart card (CSC) | Screen → read card → payment → write balance → acknowledge update → sync | The balance update lacks confirmation. The final balance needs verification. |
| National Common Mobility Card (NCMC) | Screen → read card → issuer → write balance → acknowledge update → sync | The issuing service may deny, delay or limit requests. A missing response leaves the debit uncertain. |

The simulation covers kiosk transactions. Mobile ticket sales, staffed counters, gates, train operations and physical repairs are outside its scope. Peer comparisons use central records. Kiosks do not control one another.

## How the investigator chooses its next check

1. **Observe.** Group alerts in the selected interval. Compare arrivals and waits with payment, fulfilment and stage records.
2. **Locate.** Group affected attempts by stage and zone. Trace a sample transaction and compare the same step elsewhere. [Case 4](outputs/04.json) contains two concurrent problems.
3. **Investigate.** Start with nine candidate explanations. Choose a permitted evidence source using the open questions it can address and its assigned cost. Recalculate after each read. An open explanation still needs evidence. A contradicted one conflicts with an observation.
4. **Diagnose.** Require the relevant checks to agree. Inspect change history and order the events. Leave the cause unresolved when evidence is incomplete or conflicting.
5. **Hand off.** Report urgency, confidence, affected transactions and suggested checks. Save a local copy for human review. No changes are executed.

The default agent uses **symbolic reasoning**. It applies explicit rules to measured values and adapts which records it reads next. The case number selects data. It does not supply the answer. No generative model or API key is required for this path. See [investigation logic](agent.py), [optional planner](planner.py) and [report formatting](review.py).

### Nine possible causes and the evidence required

| Failure | Evidence checked together | Example |
|---|---|---|
| Incompatible formats | Sender and receiver versions differ and records are rejected | [15](outputs/15.json) |
| Stalled processing | No workers configured, work waiting and consumers idle | [21](outputs/21.json) |
| Wrong calculation | Scaling factors differ and invalid amounts appear | [8](outputs/08.json) |
| Cloud service unavailable | Elevated provider errors and upstream service-unavailable responses | [12](outputs/12.json) |
| Access denied | Expired credential and denied requests | [1](outputs/01.json) |
| Request limit exceeded | Traffic above the configured limit and recorded throttling | [6](outputs/06.json) |
| Overloaded machine | Utilization at least 95% and scheduling stalls | [20](outputs/20.json) |
| Duplicate records | Repeated identifiers with uniqueness checks disabled | [5](outputs/05.json) |
| Application regression | Changed build, failed trial checks and runtime exceptions | [3](outputs/03.json) |

### How to read the dashboard

**Diagnosis** gives the finding. **Hypotheses** shows how the possible causes narrowed. **Evidence** opens the measurements. **Timeline** orders events. **Passenger impact** counts affected attempts and waits. **Priority queue** helps triage cases. **Usage** reports the work performed.

High urgency can follow from 10 affected stations, 100 paid issuance failures or 100 waits over a minute. Confidence describes the strength of the explanation. It is a qualitative label, not a probability.

## Scale and evaluation

The [synthetic generator](generate.py) creates 288 stations, 1,170 ticket machines and 1,130 recharge machines. The main run contains one million attempts, 6,467,540 stage events and 3,951 alerts across 36 sampled half-hours. [Historical sources and simulation assumptions](CREDITS.md) explain the scale.

| Experiment | Adaptive investigation | Full sweep |
|---|---:|---:|
| Main run, verdict and cause categories matched | 36/36 | 36/36 |
| Logical evidence reads | 300 | 356 |
| Lighter run, 108,000 attempts | 34/36 | 34/36 |

The adaptive policy used **56 fewer reads (15.7%)**. A read may involve several database queries. Total runtime was longer in the recorded benchmark. Two lighter-load cases had a planned rush but no measured wait, so both approaches marked them healthy. Agreement includes cases expected to remain unresolved. These are simulator checks. Field accuracy and engineering time saved remain unmeasured.

[Main results](outputs/comparison.csv) · [Lighter run](outputs/lighter.csv) · [Usage and limitations](USAGE.md)

## Level 1 submission guide

| Item | Where to review it |
|---|---|
| Source and setup | [Agent](agent.py), [launcher](start.py), [tests](test.py) and instructions below |
| Design and data | [Four-page design](Design.pdf) and [data dictionary](SCHEMA.md) |
| Diagnostic handoffs and decision traces | [All 36 reports](guide/reviews.md) link to the observations, alternatives, timestamps, tool calls and pending engineer decisions. Level 1 stops before remediation. |
| Usage and authorship | [Usage declaration](USAGE.md) and [team, AI assistance, sources and licences](CREDITS.md) |

## Run it yourself

### 1. Review immediately
Download and extract the repository. Open **KioskGuard.html** locally in a modern browser. This offline view replays the 36 exported investigations and does not need a server. Select KG-015, inspect Hypotheses, then expand E5, E6 and E8 under Evidence. Compare KG-002, a queue surge with healthy recorded services. Save report exports a local review copy.

### 2. Run the real agent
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

### 3. Challenge the diagnosis
- KG-015 • 653 paid attempts without QR issuance. The producer and reader disagree. E6 shows invalid records. Select Withhold audit and Investigate again. The diagnosis should become unresolved. Restore all evidence before the next run.
- KG-002 • 1,039 waits longer than a minute. Compare arrivals and stage observations before blaming a machine.
- KG-004 • two simultaneous mechanisms in different zones.
- KG-023 • unsupported alert, no observed service breach.
- KG-025 and KG-035 • unknown mechanism. KG-034 • incomplete evidence.
- KG-001 • issuer access problem. A timeout or denial is not proof of a debit.

### 4. CLI and tests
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

### What is supplied
- agent.py, planner.py and start.py implement the investigator, optional planner and local desk. desk.html is the template. The browser never chooses a root cause.
- inputs/example.duckdb contains a complete Day 15 evidence subset. inputs/signals.csv gives starting signals. See [Data dictionary](SCHEMA.md) for the full input and output format. Only trusted synthetic databases matching this schema are supported.
- outputs/01.json through 36.json contain diagnoses, supporting observations, source references, tool purposes, timeline, changing hypothesis states and usage. KioskGuard.html is the human-readable equivalent. outputs/comparison.csv contains evaluator-only scores. It is never loaded by agent.py.
- [Design](Design.pdf) covers architecture, extension, safeguards and limits. [Usage](USAGE.md) separates model usage from development assistance.

### Limits
The 36 cases are sampled half-hour windows, not a continuous month. The engine groups alerts within a selected window, then reads all stage observations in that interval. Snapshots can postdate the first alert. The tests cover three synthetic journey paths and nine mechanism families. A new data source needs normalization. Unknown or contradictory evidence should be escalated to an engineer. The human remains responsible for any intervention. No automatic remediation, live operator data, calibrated passenger counts or proven savings are claimed.

