# KioskGuard AI
**Autonomous incident investigation for service continuity in distributed ticketing kiosks**

Sowndhariya & Harshad · IIT Madras Shaastra – FedEx · Level 1

[Watch our 75-second demo](Demo.mp4) · [Subtitles](guide/Demo.srt) · [36 case reports](guide/reviews.md) · [Design](Design.pdf) · [Usage](USAGE.md) · [Credits and development disclosure](CREDITS.md)

## Why we built this

This project started from things we kept noticing while taking the metro in La Défense, France, and Mumbai, India.

At La Défense, even though most regular commuters already had prepaid passes, people still lined up at the kiosks—either to buy single-journey tickets or to recharge passes on the same machines. Even stations with several kiosks got crowded. We also saw passengers asking staff for help when a pass failed to scan, while older riders and people less comfortable with touchscreens went straight to the staffed counter.

In Mumbai, we noticed slow pauses between taps even when stations were fairly quiet. When a payment fails or hangs, people naturally worry whether money got cut. Even in Sowndhariya's own family, walking up to a staffed counter felt safer than dealing with an unclear failed transaction.

That got us thinking: **if kiosks are already stretched on a normal day, what happens when a software issue quietly breaks part of the service?**

## The problem we are trying to solve

Metro riders rely on self-service kiosks working end to end. A single software bug, a broken transaction step, or a backend outage can suddenly cut how many machines actually work—even if every screen still looks "online."

When thousands of kiosks are producing millions of logs, metrics, and transaction records, figuring out *why* things went wrong takes time. Every minute spent guessing leads to:

- Longer queues and missed trains, meetings, or work.
- Payment confusion and people retrying the same transaction.
- Extra load on station staff and the remaining working kiosks.
- Refund, reconciliation, and customer-support headaches.
- Less trust in self-service ticketing overall.

## What KioskGuard AI does

KioskGuard AI investigates incidents across a distributed kiosk network, narrows down the most likely root cause using actual records, shows how far the problem spread and how many passengers were affected, and points engineers to the first checks worth running.

It never takes action on its own—it leaves every operational decision to a person.

> **Our guiding rule: a kiosk being online does not mean it is actually doing its job.**

Normal uptime dashboards stay green when a machine is powered on and responding to pings, even if QR tickets aren't issuing, smart cards aren't confirming writes, or NCMC issuer calls are failing. We check whether passengers can actually finish their transactions from start to finish.

## How the whole system fits together

```mermaid
flowchart TD
    subgraph Field["Self-Service Ticketing Network"]
        TVM["TVM · QR ticket purchase"]
        AVM1["AVM · Smart card recharge"]
        AVM2["AVM · NCMC recharge"]
    end

    TVM & AVM1 & AVM2 --> BE["Shared backend & issuer services"]
    BE --> OBS_DB["DuckDB evidence store: logs, metrics, transactions"]

    subgraph Agent["KioskGuard AI (agent.py)"]
        OBS["1. Observe alerts, waits, payments & fulfilment"]
        LOC["2. Locate affected stage & station group"]
        HYP["3. Check 9 possible causes (open vs. contradicted)"]
        PICK["4. Pick the next useful, low-cost check"]
        GATE{"Do the records agree?"}
        DIAG["5. Report root cause, urgency & confidence"]
        UNRES["Keep urgency high · leave cause unresolved"]
    end

    OBS_DB --> OBS --> LOC --> HYP --> PICK --> GATE
    GATE -- "Still open questions" --> HYP
    GATE -- "Missing or conflicting records" --> UNRES
    GATE -- "Checks match & timeline fits" --> DIAG

    DIAG & UNRES --> HITL["Engineer review (KioskGuard.html / review.py)"]
```

## Two machine types, three passenger journeys

[guide/network.png]

Our real-world observations came from La Défense and Mumbai. To test the agent at a realistic, reproducible scale, we used [historical Delhi Metro equipment figures and public card guidance](CREDITS.md) to build a simulated network of 288 stations, 1,170 ticket machines, and 1,130 recharge machines. All stations, traffic, failures, and logs in this repo are synthetic. Real-world wiring and machine setups will vary.

| What the passenger wants | Steps we trace | A case to try |
|---|---|---|
| Buy a QR ticket at a TVM | Choose a fare → pay → create the ticket code → read it → print → sync | [Case 15](outputs/15.json) · 653 payments went through, but the ticket reader rejected the records. |
| Recharge a metro smart card at an AVM | Read card → pay → write the balance → confirm the update → sync | [Case 21](outputs/21.json) · 403 updates had no confirmation. Work sat waiting with no software workers assigned, so balances need checking. |
| Recharge an NCMC card at an AVM | Read card → contact the issuer → write the balance → confirm the update → sync | [Case 1](outputs/01.json) · Credentials expired and the issuer denied requests. We cannot tell what happened to 313 payments from these records alone. |

Kiosks are compared through their shared backend records; they don't control each other. Our scope stops at kiosk services—we don't model mobile tickets, gates, staffed counters, physical repairs, or train schedules.

<details>
<summary>See the two recharge investigations on the dashboard</summary>

[guide/smart-card.png]

[guide/ncmc.png]

</details>

## A short queue can hide a serious failure

In **Case 15**, nobody waited longer than a minute. Yet 653 confirmed payments never produced a QR ticket. This is why looking at queue length alone misses real outages.

[guide/payment.png]

| Question | What we found |
|---|---|
| Where did it start? | Station 8 raised an alert at 08:10. We checked 27,778 attempts in that half-hour window. |
| How far did it spread? | 168 devices across 42 stations had errors. At the ticket-reading step, 653 of 2,043 attempts failed in one station group (32%). Other groups had zero failures in 11,782 attempts. |
| Was the printer broken? | No. In sample 388904, payment succeeded and the ticket code was created. The receiving service rejected the data before printing even started. |
| How did we narrow it down? | Audit records left 5 of 9 possible causes. Execution logs narrowed it to 1. Settings confirmed the mismatch. |
| What broke? | The sender sent ticket format 2, while the receiver only accepted format 1. The audit log recorded 653 rejections. |
| Did the timing line up? | The version changed at 08:05:31 and the first failure appeared at 08:05:50—nearly 4 minutes before the alert fired. |

[guide/timing.png]

We flagged **₹22,460 for reconciliation**. From these logs alone, we can't claim actual financial loss or exact unique passenger counts. An engineer can review the rejected records alongside the change history and decide what to fix.

### What happens when evidence is missing?

Try **Case 15 → Hide audit records → Investigate**. The agent still flags the incident as high priority, because payments failed. Without the rejected records, though, it drops confidence and leaves the cause **unresolved** instead of guessing. Switch back to **All evidence** after testing.

[guide/uncertain.png]

## A queue can also grow when the software works

The flip side matters too. When stations only have a handful of machines, even normal rush-hour traffic can squeeze capacity. In [Case 2](outputs/02.json), 1,039 attempts across the network waited more than a minute—not because software failed, but because more people arrived at once.

[guide/queue.png]

At Station 17, all five recharge machines were working. We replayed the same arrivals and service times with fewer machines to see how little buffer the station had:

| Available recharge machines | Peak number waiting | What it means |
|---|---:|---|
| 5 | 27 | Baseline in the simulation |
| 4 | 35 | One fewer machine |
| 3 | 43 | Two fewer machines |

That gives engineers and station staff a practical way to plan extra help. We didn't actually turn any machine off. The [queue replay](capacity.py) keeps demand fixed, so it doesn't predict who would walk away or switch lines.

### Watch the investigation

| Time | What's shown |
|---|---|
| 0:00–0:19 | The three kiosk services, a passenger rush, and Station 17 with one fewer machine |
| 0:19–0:48 | Case 15 ticket failure, competing causes, settings, timeline, and missing evidence |
| 0:48–1:01 | Stalled smart-card update (Case 21) and NCMC issuer access failure (Case 1) |
| 1:01–1:15 | A false alarm, triaging across cases, and handing off to the engineer |

We recorded the working local dashboard and held frames briefly so they're easy to read. Everything in the demo uses synthetic evidence, and there are no buttons to issue refunds, edit balances, or change kiosk settings.

## How the agent actually investigates

On the dashboard, the fifteenth window is **Case 15**. Inside its [JSON report](outputs/15.json), **KG-015** is the case ID and **E** numbers point to the exact evidence records used.

1. **Observe.** Group alerts in the half-hour window. Compare arrivals and waits against payment, fulfilment, and stage records.
2. **Locate.** Group failures by stage and station group. Trace a sample transaction and compare that same step in other zones ([Case 4](outputs/04.json) has two separate problems happening at once).
3. **Investigate.** Start with nine candidate causes. Pick the next permitted evidence source based on which open questions it can settle and its assigned cost. After each read, update every cause as *open* or *contradicted*.
4. **Diagnose.** Only name a cause when the required checks agree, change history is checked, and timestamps line up. If records are missing or conflicting, leave the cause unresolved.
5. **Hand off.** Write out urgency, confidence, affected transactions, and suggested checks, and save a local report for the engineer. Nothing gets executed automatically.

Under the hood, we use **symbolic reasoning**—explicit rules run over measured numbers, deciding step by step which records to read next. The case number only picks which data window to load; it doesn't give away the answer. Because **no LLM or API key is needed by default**, every run is deterministic, easy to audit, and simple to reproduce. See [agent.py](agent.py), [planner.py](planner.py), and [review.py](review.py).

### The nine causes we check

| Cause | What has to be true together | Example |
|---|---|---|
| Incompatible formats | Sender and receiver versions differ and records are rejected | [15](outputs/15.json) |
| Stalled processing | No workers configured, work waiting, and consumers idle | [21](outputs/21.json) |
| Wrong calculation | Scaling factors differ and invalid amounts show up | [8](outputs/08.json) |
| Cloud service unavailable | Elevated provider errors and upstream unavailable responses | [12](outputs/12.json) |
| Access denied | Expired credential and denied requests | [1](outputs/01.json) |
| Request limit exceeded | Traffic above the configured limit and throttling logged | [6](outputs/06.json) |
| Overloaded machine | Utilization at 95%+ and scheduling stalls | [20](outputs/20.json) |
| Duplicate records | Repeated identifiers with uniqueness checks turned off | [5](outputs/05.json) |
| Application regression | Changed build, failed trial checks, and runtime exceptions | [3](outputs/03.json) |

### Reading the dashboard

**What happened?** gives the headline finding. **Possible causes** shows how the nine candidates narrowed down. **Evidence** opens the raw measurements. **Timeline** orders key events. **Passenger impact** counts affected attempts and waits. **All cases** helps triage windows side by side. **How it ran** logs the reads and checks performed.

High urgency can trigger from 10 affected stations, 100 paid issuance failures, or 100 waits over a minute. Confidence is a qualitative label showing how complete the evidence is—not a probability.

## Scale and evaluation

Our [synthetic generator](generate.py) models 288 stations, 1,170 TVMs, and 1,130 AVMs. The main run has 1,000,000 attempts, 6,467,540 stage events, and 3,951 alerts across 36 sampled half-hour windows. See [CREDITS.md](CREDITS.md) for the historical figures and assumptions we used.

| Experiment | Adaptive investigation | Full sweep |
|---|---:|---:|
| Main run, verdict and cause categories matched | 36/36 | 36/36 |
| Logical evidence reads | 300 | 356 |
| Lighter run, 108,000 attempts | 34/36 | 34/36 |

The adaptive approach used **56 fewer logical reads (15.7%)**. One logical read can run several database queries. Total runtime was slightly longer locally because adaptive planning overhead costs more than a fast in-memory DuckDB scan; against real remote APIs or rate-limited observability stores, saving round-trips is what cuts latency and query cost. In the lighter run, two planned rush windows had no measured wait, so both methods called them healthy. Agreement counts cases expected to stay unresolved. All of these are simulator tests—real-world accuracy and engineer time saved still need field testing.

[Main results](outputs/comparison.csv) · [Lighter run](outputs/lighter.csv) · [Usage and limitations](USAGE.md)

## Level 1 submission guide

| Item | Where to find it |
|---|---|
| Source and setup | [agent.py](agent.py), [start.py](start.py), [test.py](test.py), and the steps below |
| Design and data | [Four-page design](Design.pdf) and [data dictionary](SCHEMA.md) |
| Reports and decision traces | [All 36 reports](guide/reviews.md) link to observations, alternatives, timestamps, tool calls, and pending engineer decisions. Level 1 stops before remediation. |
| Usage and authorship | [USAGE.md](USAGE.md) and [CREDITS.md](CREDITS.md) (team, AI assistance, sources, and licences) |

## Run it yourself

### 1. View it offline right away
Download and extract the repo, then open **KioskGuard.html** in any modern browser. It replays all 36 saved investigations without needing a server. Try **Case 15** first (check *Possible causes* and *Evidence*), then compare **Case 2** (a surge with healthy software). *Download report* saves a local copy.

### 2. Run the actual agent locally
From the extracted repo root, with [uv](https://docs.astral.sh/uv/) installed:

```sh
uv run start.py
```

This starts the local desk at `http://127.0.0.1:8765/` and opens your browser. The first run installs DuckDB and builds the database from seed if compressed blocks aren't present—give it a few minutes and 2 GB of free disk space. The UI shows saved reports until you click **Investigate**; wait for *"Fresh local run"*. Press Ctrl+C to stop. No API key or account is needed.

Want a fast single-window test without building the full dataset?

```sh
uv run --with-requirements requirements.txt agent.py 15 --db inputs/example.duckdb
```

Without `uv`, create a Python 3.12 virtual environment, install `requirements.txt` with `pip`, and run `python start.py`. We tested on Linux with CPython 3.12 and DuckDB 1.4.4. Mac and Windows weren't independently tested.

### 3. Cases worth poking at
- **KG-015** · 653 paid attempts without QR issuance. Sender and receiver versions disagree; E6 holds the rejected records. Try *Hide audit records* and re-run—it should turn unresolved.
- **KG-002** · 1,039 waits over a minute. Check arrivals and stages before blaming a machine.
- **KG-004** · Two different failures happening at the same time in different zones.
- **KG-023** · Alert with no matching service failure.
- **KG-025 and KG-035** · Unknown failure mechanism. **KG-034** · Incomplete evidence.
- **KG-001** · Issuer access denied. A timeout or denial does not prove money was debited.

### 4. CLI and tests
After starting the desk once or running `uv run start.py --restore`:

```sh
uv run --with-requirements requirements.txt agent.py 15
uv run --with-requirements requirements.txt agent.py 15 --omit audit
uv run --with-requirements requirements.txt test.py
uv run --with-requirements requirements.txt generate.py --out alternate --seed 5729 --attempts 108000
uv run --with-requirements requirements.txt agent.py 4 --db alternate/evidence/network.duckdb
uv run --with-requirements requirements.txt batch.py alternate new_results
```

The last line scores the alternate run against its separate answer key. New seeds change window order. To reproduce our main benchmark, run `generate.py --out reproduction` and then `batch.py reproduction scores`. `build.py` rebuilds static review assets and compressed blocks from `data/evidence/network.duckdb` and `outputs/*.json`—run it in a disposable copy. Never pass evaluation labels to the investigator; batch scoring stays completely separate from diagnosis.

### Optional hosted planner
If you're authorized to call an external API, set `OPENAI_API_KEY` privately in your environment and pass `--hosted` to `agent.py`. This can cost money—never commit keys to GitHub. It only sends local hypothesis names, statuses, tool schemas, and utility scores, and falls back to local planning if the key is missing, the call fails, or the suggestion isn't allowed. We only tested this mode with mocks and missing-key fallback; all published results come from local symbolic search.

### What's in this repo
- `agent.py`, `planner.py`, and `start.py` are the investigator, optional planner, and local desk. `desk.html` is the template. The browser never decides a root cause.
- `inputs/example.duckdb` is a complete Day 15 evidence slice, and `inputs/signals.csv` holds the starting signals. See [SCHEMA.md](SCHEMA.md) for the full input/output layout. Only trusted synthetic databases matching this schema are supported.
- `outputs/01.json` through `36.json` store diagnoses, observations, source references, tool calls, timelines, hypothesis updates, and usage. `KioskGuard.html` shows the same data for humans. `outputs/comparison.csv` is evaluator-only and never read by `agent.py`.
- [Design.pdf](Design.pdf) covers architecture, extension, safeguards, and limits. [USAGE.md](USAGE.md) separates model usage from development help.

### Known limits
The 36 cases are sampled half-hour windows, not a full continuous month. The engine groups alerts inside the selected window and reads all stage events in that span; snapshots can be newer than the first alert. Tests cover three synthetic journeys and nine cause families—new data sources need normalization first. Unknown or conflicting evidence is escalated to an engineer, who stays responsible for every action. We don't claim automatic remediation, live operator data, calibrated passenger counts, or proven real-world savings.
