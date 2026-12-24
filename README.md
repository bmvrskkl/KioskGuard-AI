# KioskGuard AI
**Autonomous incident investigation for service continuity in distributed ticketing kiosks**

Sowndhariya & Harshad · IIT Madras Shaastra – FedEx · Level 1

[Watch our 75-second demo](Demo.mp4) · [Subtitles](guide/Demo.srt) · [36 case reports](guide/reviews.md) · [Design](Design.pdf) · [Usage](USAGE.md) · [Credits and development disclosure](CREDITS.md)

## Why we chose metro kiosks

At La Défense, Sowndhariya saw queues even though many commuters already had passes. People buying single tickets and people recharging passes still needed the machines. In Mumbai, she noticed slow responses after a tap. Even within her family, uncertainty about a failed payment made a staffed counter feel safer.

That left us with a question. **When a queue starts growing, how can the engineer tell whether more people have arrived, a machine is slowing down, or a shared service has failed across stations?**

We want to help engineers protect ticketing and recharge services. We follow each transaction, compare stations and show what went wrong, how far it spread and which checks matter first. We leave every operational decision to a person.

## Two machine types, three passenger journeys

![A ticket vending machine sells QR tickets. An add value machine supports smart card and National Common Mobility Card recharges. KioskGuard reads the shared service records.](guide/network.png)

We used [historical Delhi Metro equipment figures and public card guidance](CREDITS.md) to set the scale of our simulation. We generated the stations, traffic, software failures and records. Our diagram describes our model. Actual machine capabilities and service connections can vary.

| What the passenger wants | What we follow | A case to try |
|---|---|---|
| Buy a QR ticket at a ticket vending machine (TVM) | Choose a fare → pay → create the ticket code → read it → print → sync | [Case 15](outputs/15.json) · 653 payments succeeded, but the ticket reader rejected the records. |
| Recharge a metro smart card at an add value machine (AVM) | Read card → pay → write the balance → confirm the update → sync | [Case 21](outputs/21.json) · 403 updates lacked confirmation. Work was waiting with no software workers assigned. The balance needs verification. |
| Recharge a National Common Mobility Card (NCMC) at an AVM | Read card → contact the issuer → write the balance → confirm the update → sync | [Case 1](outputs/01.json) · Access expired and the issuer denied requests. We cannot establish the outcome of 313 payments from these records. |

We compare kiosks through their shared records. They do not control one another. Our scope ends at kiosk services. We do not simulate mobile ticket sales, gates, staffed counters, physical repairs or train operations.

<details>
<summary>See the two recharge investigations on the dashboard</summary>

![Metro smart-card update without confirmation](guide/smart-card.png)

![NCMC issuer access failure](guide/ncmc.png)

</details>

## A queue can grow even when the software works

In [Case 2](outputs/02.json), 1,039 attempts across the network involved waits over a minute. We saw a surge in arrivals and no matching technical failure. Before escalating to the software team, we wanted to know how much spare capacity one station had.

![Passenger impact at Station 17, with the estimated effect of one fewer recharge machine](guide/queue.png)

At Station 17 all five recharge machines completed transactions. We replayed the same arrivals and service times with fewer machines available.

| Available recharge machines | Peak number waiting | Interpretation |
|---|---:|---|
| 5 | 27 | Baseline in the simulation |
| 4 | 35 | One fewer machine |
| 3 | 43 | Two fewer machines |

This helps an engineer and station staff discuss where extra assistance may be needed. We never took a machine offline. The [queue replay](capacity.py) holds demand fixed. It cannot predict who would switch queues or leave.

## A short queue can hide a serious failure

In **Case 15**, nobody waited longer than a minute. Yet 653 confirmed payments had no corresponding ticket. This is why we check completed transactions as well as waiting times.

![What happened in Case 15 on the simplified dashboard](guide/payment.png)

| Our question | What we found |
|---|---|
| Where did we start? | Station 8 raised an alert at 08:10. We examined 27,778 attempts in the same half hour. |
| How far did it spread? | 168 devices at 42 stations showed errors. At the same ticket-reading step, 653 of 2,043 attempts failed in one station group (32%). Other groups recorded zero failures in 11,782 attempts. |
| Could the printer be responsible? | In sample 388904, payment succeeded and the ticket code was created. The receiving service rejected the data before the print step. |
| What narrowed the search? | Audit records left five of nine possible causes. Execution logs left one. We checked the settings to see whether that explanation held up. |
| What was incompatible? | The sender used ticket format 2. The receiving software accepted format 1. The audit recorded 653 rejections. |
| Did the timing fit? | The version changed at 08:05:31. The first recorded failure followed at 08:05:50. The later alert alone would have missed the start. |

![The timeline for the ticket data change and first recorded failure](guide/timing.png)

We flagged **₹22,460 for reconciliation**. We cannot infer actual loss or the number of unique passengers. An engineer can compare the rejected records with the change history before deciding what to do.

### What happens if evidence is missing?

Choose **Case 15 → Hide audit records → Investigate**. We still see the disruption and keep the priority high. Without the rejected records, we lower confidence and leave the cause unresolved. Restore **All evidence** after the test.

![The same incident with low confidence after hiding the audit records](guide/uncertain.png)

### Watch the investigation

| Time | What we demonstrate |
|---|---|
| 0:00–0:19 | Our three services, a passenger rush and a station with one fewer machine |
| 0:19–0:48 | A ticket failure, competing causes, settings, timing and missing evidence |
| 0:48–1:01 | A stalled smart-card update and an issuer access failure |
| 1:01–1:15 | A false alarm, priority across cases and the engineer's decision |

We recorded the working local dashboard and held individual screens for readability. The demonstration uses synthetic evidence. The app has no controls to issue refunds, alter balances or change kiosk settings.

## How we investigate an alert

The dashboard calls the fifteenth sample **Case 15**. In its [downloadable report](outputs/15.json), **KG-015** identifies the same sample and **E** numbers identify the supporting records.

1. **Observe.** Group alerts in the selected interval. Compare arrivals and waits with payment, fulfilment and stage records.
2. **Locate.** Group affected attempts by stage and zone. Trace a sample transaction and compare the same step elsewhere. [Case 4](outputs/04.json) contains two concurrent problems.
3. **Investigate.** Start with nine candidate explanations. Choose a permitted evidence source using the open questions it can address and its assigned cost. Recalculate after each read. An open explanation still needs evidence. A contradicted one conflicts with an observation.
4. **Diagnose.** Require the relevant checks to agree. Inspect change history and order the events. Leave the cause unresolved when evidence is incomplete or conflicting.
5. **Hand off.** Report urgency, confidence, affected transactions and suggested checks. Save a local copy for human review. No changes are executed.

We use **symbolic reasoning**. It applies explicit rules to measured values and adapts which records it reads next. The case number selects data. It does not supply the answer. No generative model or API key is required for this path. See [investigation logic](agent.py), [optional planner](planner.py) and [report formatting](review.py).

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

**What happened?** gives the finding. **Possible causes** shows how the possible causes narrowed. **Evidence** opens the measurements. **Timeline** orders events. **Passenger impact** counts affected attempts and waits. **All cases** helps triage cases. **How it ran** reports the work performed.

High urgency can follow from 10 affected stations, 100 paid issuance failures or 100 waits over a minute. Confidence describes the strength of the explanation. It is a qualitative label, not a probability.

## Scale and evaluation

We use our [synthetic generator](generate.py) to model 288 stations, 1,170 ticket machines and 1,130 recharge machines. The main run contains one million attempts, 6,467,540 stage events and 3,951 alerts across 36 sampled half-hours. [Historical sources and simulation assumptions](CREDITS.md) explain the scale.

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
Download and extract the repository. Open **KioskGuard.html** locally in a modern browser. This offline view replays the 36 exported investigations and does not need a server. Select Case 15, inspect Possible causes, then open Evidence. Compare Case 2, a queue surge with healthy recorded services. Download report exports a local review copy.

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
- KG-015 • 653 paid attempts without QR issuance. The producer and reader disagree. E6 shows invalid records. Select Hide audit records and Investigate again. The diagnosis should become unresolved. Restore all evidence before the next run.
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

