# KioskGuard AI

**Passenger-Impact-Aware Autonomous Incident Investigation for Distributed Self-Service Ticketing Systems**

*Keeping people moving, even when technology fails.*

Sowndhariya & Harshad · IIT Madras Shaastra 2027 – FedEx Self-Healing Platform Hackathon · Level 1

[Watch our demo](Demo.mp4) · [Subtitles](guide/Demo.srt) · [All 36 case reports](guide/reviews.md) · [Technical design (4 pages)](Design.pdf) · [Usage and efficiency declaration](USAGE.md) · [Credits and disclosures](CREDITS.md)

## 1. Ground Motivation & Real-World Observations

KioskGuard AI grew out of personal field observations in two contrasting metro environments—**La Défense (France)** and **Mumbai Metro Blue Line (India)**.

At **La Défense**, even though a large share of regular commuters carried prepaid travel passes, heavy queues still formed around the kiosks. Those same machines served both single-journey ticket buyers and commuters recharging or renewing prepaid passes. Elderly passengers and visitors unfamiliar with digital interfaces often preferred staffed counters. Even busy hubs with roughly 10 kiosks—and smaller stations with 2 to 3 kiosks—left little spare margin during peak hours. Whenever a machine stalled or slowed down, or when a valid pass failed to read properly and commuters had to ask staff to let them through, delays rippled quickly into missed trains, late arrivals for work or meetings, and avoidable stress.

On the **Mumbai Metro Blue Line**, the observed deployment was smaller—approximately 2 kiosks at observed stations—reflecting a newer rollout where many commuters still rely on or prefer staffed manual ticketing due to comfort, digital literacy, or caution around potential technical issues. *(Note: These are presented strictly as personal observations; any official policy rationale behind Mumbai Metro's kiosk allocation requires independent verification.)*

| Observation | La Défense, France | Mumbai Metro (Blue Line) |
| --- | --- | --- |
| Passenger demand | Extremely high | Varies significantly by station |
| Kiosk availability (observed) | ~10 at busy hubs; 2–3 at smaller stations | ~2 at observed stations |
| Travel passes | Widely adopted | Growing adoption |
| Single-journey tickets | Significant ongoing demand | Significant ongoing demand |
| Manual counters | Essential for elderly & unfamiliar users | Preferred by many commuters |
| Observed friction | Long queues, pass-reading failures, gate assistance requests | Slow interactions, payment anxiety, hesitation with digital kiosks |

Across both networks, the same fundamental gap emerged: **kiosk software failures cannot be evaluated in isolation from passenger demand, shared service capacity, and human mobility.** Even when every machine is healthy at baseline, a disruption during peak hours—or a silent backend failure that never lengthens a queue—can quickly cause missed connections, payment uncertainty, crowded concourses, overloaded manual counters, and commuter anxiety.

Our goal is to help engineers identify root causes faster, separate technical incidents from demand surges, and preserve staffed assistance for elderly passengers, tourists, and commuters who genuinely need human help.

## 2. The Overlooked Problem: Shared Service Capacity

Widespread prepaid pass adoption does not remove demand from self-service kiosks. In both environments, the same kiosk pool serves multiple passenger needs simultaneously:

* Single-journey ticket purchases
* Return ticket purchases
* Travel pass purchases and renewals
* Smart card and NCMC recharges
* Balance enquiries
* Payment and transaction retries after failed or slow attempts

When one machine slows down or a shared backend step rejects records, passengers do not wait politely in isolation—they pile into neighbouring queues, retry payments, or abandon automation for manual counters.

### Why a single failure hurts smaller stations more (Illustrative Calculation)

Consider an illustrative scenario where each kiosk serves **1 passenger per minute** (**60 passengers/hour**):

| Metric | Busy Station | Small Station |
| --- | --- | --- |
| Available kiosks (baseline) | 10 | 2 |
| Hourly capacity (baseline) | 600 | 120 |
| Hourly passenger demand | 570 | 110 |
| Capacity after 1 kiosk failure | 540 | 60 |
| Relative capacity reduction | **10%** | **50%** |
| Additional backlog per hour | **30 passengers** | **50 passengers** |

Although a busy station has five times as many machines, **a single failure at a smaller station cuts capacity in half and generates a larger hourly backlog**. Machine-count monitoring alone misses this operational reality.

### How failures propagate to passenger disruption

1. **Performance deteriorates** or a shared backend service begins rejecting requests.
2. **Transaction completion time rises** (or payments complete without issuing tickets or confirmations).
3. **Effective service capacity falls** across the affected station group.
4. **Passengers redistribute** to neighbouring kiosks or retry failed payments.
5. **Queues and retries grow**, increasing uncertainty over whether money was deducted.
6. **Manual counters absorb spillover**, crowding out elderly passengers, tourists, and users who depend on staffed support.
7. **Journeys are disrupted**—missed trains, late arrivals to work or meetings, elevated stress, and reduced trust in self-service systems.

## 3. Our Solution: How KioskGuard AI Solves This

**KioskGuard AI** is a strictly read-only, evidence-grounded incident investigation agent built to sit beside distributed self-service ticketing and recharge networks. Instead of waiting for an engineer to dig manually through alerts, logs, configs, and version histories—or letting a noisy alert pull attention away from a commuter bottleneck—the agent handles the full **Observe → Detect → Investigate → Diagnose** loop automatically.

![Metro ticketing and recharge architecture](guide/network.png)

### What the solution actually does end to end

1. **Decoupled signal intake:** Receives an abnormal alert from a 30-minute operational window without ever seeing the injected fault label or expected root cause.
2. **Rush vs. fault triage:** Immediately separates pure crowd surges (`Demand pressure`) and uncorroborated alerts (`False alarm`) from genuine technical failures so engineering time is spent where software is actually broken.
3. **Blast-radius & journey tracing:** Maps the problem across three passenger journeys—TVM QR tickets, AVM metro smart card recharges, and AVM NCMC recharges—identifying the exact failing step, affected station group (*zone*), device count, and payment amount under review.
4. **Evidence-backed root cause analysis:** Starts from **9 candidate failure classes** and uses adaptive, cost-aware symbolic search (`agent.py`, `planner.py`, `review.py`) to inspect only the needed read-only sources (audit records, software activity, service settings, and change history). It verifies that configuration or version changes occurred *before* the first recorded failure and reports concurrent faults separately.
5. **Capacity & passenger-impact replay:** Uses `capacity.py` to replay the same arrival window with fewer active machines, showing how much peak queues and waiting times grow—helping operations teams see the real human impact of losing even one kiosk.
6. **Honest uncertainty & safe handoff:** When required evidence is missing or withheld, the agent lowers confidence and marks the root cause *unresolved* rather than guessing. Every investigation ends in a plain-language dashboard view and a downloadable machine-readable JSON report (`outputs/*.json`) with cited `E`-numbered evidence references, leaving all final decisions strictly with the human engineer.

*Why this matters:* Engineers get a verified, explainable diagnosis in milliseconds with **zero external API calls, zero LLM token cost, and zero write permissions**—protecting both passenger mobility and production safety.

## 4. Our Core Innovation: Passenger-Impact-Aware Prioritisation

Conventional alerting ranks incidents by raw machine or error count. Consider two simultaneous incidents:

* **Station A:** 10 kiosks total, 2 faulty, low off-peak demand.
* **Station B:** 3 kiosks total, 1 faulty, morning office rush.

A machine-count rule favours Station A (2 faulty vs. 1). **KioskGuard AI** argues for prioritising Station B when its estimated service shortage, queue growth, and passenger impact are higher—while still pairing that urgency ranking with traceable technical evidence and an explicit root-cause diagnosis.

To honour the Level 1 competition boundary (**Observe → Detect → Investigate → Diagnose**), KioskGuard AI remains **strictly read-only**. It does not execute fixes, issue refunds, alter card balances, or take kiosks offline. Every operational decision stays with a human engineer.

### Capabilities: Implemented in Level 1 vs. Planned Roadmap

| Capability | Purpose | Status |
| --- | --- | --- |
| Demand-aware diagnosis | Distinguish genuine technical failures from pure passenger surges | **Implemented** (e.g., Case 2 vs. Case 15) |
| Service capacity replay | Estimate remaining capacity & queue growth when fewer machines are available | **Implemented** (`capacity.py`, Station 17) |
| Transaction-type & step tracing | Identify whether QR tickets, smart cards, or NCMC recharges are affected and at which step | **Implemented** (3 passenger journeys) |
| Evidence-grounded RCA | Correlate logs, audits, settings, and change history across 9 failure classes | **Implemented** (adaptive symbolic search) |
| Uncertainty & missing-evidence handling | Lower confidence and leave cause unresolved when key records are absent | **Implemented** (Case 15 hidden-audit test) |
| False-alarm filtering | Separate alerts with no matching disruption from real incidents | **Implemented** (Case 23) |
| Dynamic severity & priority ranking | Rank cases by urgency, waits, and errors for engineer triage | **Implemented** (*All cases* view) |
| Pass validation investigation | Diagnose valid passes being incorrectly rejected at readers/gates | **Planned** (future extension) |
| Passenger redistribution modelling | Quantify spillover pressure on neighbouring kiosks | **Planned** (future extension) |
| Accessibility-aware counter impact | Model spillover onto staffed counters serving elderly/unfamiliar users | **Planned** (future extension) |
| Predictive degradation detection | Detect gradual software slowdown before full breakdown | **Planned** (future extension) |
| Remediation & human approval packages | Proposed patches, risk analysis, validation, and rollback plans | **Planned** (Level 2 scope) |

## 5. Two Machine Types, Three Passenger Journeys

We used [historical Delhi Metro equipment figures and public card guidance](CREDITS.md) solely to anchor the scale of our synthetic simulation: **288 stations, 1,170 ticket vending machines (TVMs), and 1,130 add value machines (AVMs)**. Stations, traffic patterns, software failures, and operational logs are generated independently of the investigation agent.

| Passenger journey | Steps monitored | Representative case |
| --- | --- | --- |
| Buy a QR ticket at a TVM | Screen → Fare → Payment → Code created → Code check → Print → Sync | [Case 15](outputs/15.json) · 653 payments succeeded, but the ticket reader rejected the records. |
| Recharge a metro smart card at an AVM | Screen → Card read → Payment → Updating a card → Confirming a card update → Sync | [Case 21](outputs/21.json) · 403 updates lacked confirmation; work piled up with no software workers assigned. |
| Recharge an NCMC card at an AVM | Screen → Reading a travel card → Card provider → Updating a card → Confirming a card update → Sync | [Case 1](outputs/01.json) · Access credentials expired and requests were denied; 313 payment outcomes cannot be confirmed from these records. |

<details>
<summary>See the two recharge investigations on the dashboard</summary>

![Case 21 — Smart card recharge investigation](guide/smart-card.png)

![Case 1 — NCMC card provider investigation](guide/ncmc.png)

</details>

**Scope boundary:** KioskGuard AI compares kiosks through shared backend records; kiosks do not control one another. Mobile ticket sales, fare gates, staffed counters, physical repairs, and train operations are outside simulation scope.

## 6. Demonstrated Scenarios

### Scenario A: Demand surge without technical failure ([Case 2](outputs/02.json))

Across the 30-minute window, **1,039 attempts** waited longer than one minute (longest wait: **135 seconds**). Arrivals spiked roughly **5.4×** above normal (**3,410 peak arrivals/min** vs. **635.5 typical arrivals/min**), while **0 stations recorded technical failures**.

At **Station 17**, all five recharge machines completed transactions (`734` attempts, `46` waits over a minute). Replaying the same arrivals and service times with fewer machines in [`capacity.py`](capacity.py):

| Available recharge machines | Peak queue waiting | Extra waits > 1 min | Extra wait time (all attempts) |
| --- | --- | --- | --- |
| 5 (baseline) | 27 | — | — |
| 4 (one fewer) | 35 | +8 | +51.6 min |
| 3 (two fewer) | 43 | — | — |

The replay holds demand fixed; it does not predict passengers switching queues or abandoning the station. No machine is taken offline.

![Case 2 — Passenger impact and queue replay](guide/queue.png)

### Scenario B: Silent payment outage with zero long queues ([Case 15](outputs/15.json))

Nobody waited longer than one minute in **Case 15**, yet **653 confirmed payments produced no ticket**. Checking completed transactions alongside wait times caught a failure queue alerts alone would miss.

| Diagnostic question | Verified finding |
| --- | --- |
| Where did it start? | Station 8 raised an alert at **08:10:00**. KioskGuard AI inspected **27,778 attempts** in the same 30-minute window. |
| Blast radius | **168 devices across 42 stations** reported errors. At *Reading a ticket code*, **653 of 2,043 attempts failed in Station group 0 (32.0%)**, vs. **0 of 11,782 (0.0%)** in all other groups. |
| Was the printer at fault? | No. In transaction `388904`, payment succeeded and the ticket code was created; the receiving service rejected the record *before* printing. |
| Hypothesis narrowing | **9** initial candidate causes → *Audit records* left **5** → *Software activity* left **1** → *Service settings* confirmed the mismatch. |
| Root cause | Sender wrote format **version 2** (`writer_version: 2`); receiver accepted **version 1** (`accepted_version: 1`), causing 653 rejections. |
| Timing & alert lag | Version changed at **08:05:31** → first recorded failure at **08:05:50** (**19 s later**) → first alert at **08:10:00** (**4 min 10 s after onset**). |

**₹22,460** is flagged for human reconciliation. Final financial loss and unique commuter count cannot be determined from these records alone.

![Case 15 — Silent payment outage](guide/payment.png)

![Case 15 — Incident timeline](guide/timing.png)

### Scenario C: Honest uncertainty under missing evidence

Select **Case 15 → Hide audit records → Investigate**. KioskGuard AI keeps priority **High** (653 paid tickets still missing), lowers diagnosis confidence to **Low**, and reports **Cause still unknown** rather than fabricating a root cause. Restore **All evidence** to re-run with complete records.

![Case 15 — Missing evidence and low confidence](guide/uncertain.png)

### Scenario D: False-alarm suppression ([Case 23](outputs/23.json))

An initial alert fired with **no matching service failure**, no waits over a minute (longest wait: **26 s**), and **0 stations with technical errors**. KioskGuard AI classifies it as **False alarm · No urgent action** with high confidence.

## 7. Architecture & Investigation Workflow

The failure-generation simulator is completely decoupled from the investigation engine. Selecting a case only selects which half-hour evidence bundle to read; it never supplies the answer or fault class.

1. **Observe.** Group alerts within the 30-minute window and compare arrivals and waits against payment, fulfilment, and step metrics.
2. **Locate.** Group affected attempts by pipeline step and station group (*zone*), trace a sample transaction end-to-end, and compare the same step elsewhere. Concurrent faults (e.g., [Case 4](outputs/04.json)) are reported independently.
3. **Investigate.** Begin with **9** candidate failure classes. Adaptively choose the next permitted read-only evidence source using open hypotheses and assigned read cost. Re-evaluate after each read, marking each hypothesis *open*, *contradicted*, or *supported*.
4. **Diagnose.** Require corroboration across independent sources and verify chronological order against change history. Leave the cause unresolved when evidence is missing or conflicting.
5. **Hand off.** Report priority, confidence, affected transactions, evidence references, and suggested human checks, with downloadable JSON output. Execute zero state changes.

### Reasoning method & computational efficiency

Our default path uses **deterministic symbolic reasoning** ([`agent.py`](agent.py), [`planner.py`](planner.py), [`review.py`](review.py)) requiring **zero LLM tokens, zero external API calls, and no API key**. Full runtime, tool-call, and optional planner details are recorded in [`USAGE.md`](USAGE.md).

| Metric | Default Symbolic Path |
| --- | --- |
| AI model / LLM invocations | 0 (no API key or external service required) |
| Token consumption | 0 tokens |
| Search strategy | Adaptive cost-aware symbolic search |
| Write / remediation calls | 0 (strictly read-only) |

### Nine failure classes & required corroborating evidence

| Failure class | Evidence required together | Example |
| --- | --- | --- |
| Incompatible formats (*Schema*) | Sender and receiver versions differ + rejected records | [Case 15](outputs/15.json) |
| Stalled processing (*Pipeline*) | Zero workers configured + queued work + idle consumers | [Case 21](outputs/21.json) |
| Wrong calculation (*Transformation*) | Scaling factors differ + invalid amounts recorded | [Case 8](outputs/08.json) |
| Cloud service unavailable | Elevated provider errors + upstream service-unavailable responses | [Case 12](outputs/12.json) |
| Access denied (*Auth & permissions*) | Expired credential + denied requests (values kept private) | [Case 1](outputs/01.json) |
| Request limit exceeded (*API quota*) | Traffic exceeds configured limit + throttling recorded | [Case 6](outputs/06.json) |
| Overloaded machine (*Resource pressure*) | Utilization ≥ 95% + scheduling stalls | [Case 20](outputs/20.json) |
| Duplicate records (*Data quality*) | Repeated identifiers + uniqueness checks disabled | [Case 5](outputs/05.json) |
| Software defect (*Application*) | Failing canary/trial checks + runtime exceptions | [Case 3](outputs/03.json) |

New failure classes register directly in the hypothesis/evidence rule table without incident-specific branching; see [Design.pdf](Design.pdf).

## 8. Generalisability & Extending Beyond Metro Kiosks

In line with the SHAASTRA 2027 FAQ (**Q25, Q29, Q72, Q75, and Q82**), KioskGuard AI separates its **generic investigation engine** from **metro-specific terminology and data**. The core loop—cost-aware source selection, multi-source corroboration, timeline verification, uncertainty reporting, and read-only handoff—does not hard-code incident IDs, error messages, or expected answers.

### Handling unseen incidents & adding new failure classes

* **Fallback for unseen failures (Q29):** If a signal does not cleanly match any of the 9 registered failure classes, the engine does not force a guess. It still reports the affected step, station group, blast radius, and priority, marks confidence **Low**, lists what evidence is missing, and leaves the root cause *unresolved* for human review.
* **Adding a new failure class (Q72):** Extending coverage requires registering one new hypothesis/evidence entry—defining (1) the failure class name, (2) required corroborating signals, (3) contradicting signals, and (4) plain-language engineer check guidance—without redesigning the core search loop or dashboard.

### Applying the same setup to other domains (Q82)

The same architecture applies to any distributed self-service or data-platform system where shared backend services drive user-facing queues, payments, or records. *(Note: These are architectural portability mappings only; Level 1 implements and demonstrates the simulated metro ticketing domain.)*

| Target domain | Equivalent journey steps | Shared-capacity & silent-failure parallel | What swaps in (adapter layer) |
| --- | --- | --- | --- |
| **Hospital check-in & OPD kiosks** | Register → token → pay → lab/clinic sync | Peak morning rush vs. silent billing-to-token drop; preserving desks for elderly patients | Check-in step names, HIS/billing audit feeds, OPD desk capacity config |
| **Airport self-check-in & bag drop** | Identify → bag tag → PNR sync → boarding pass | Wave surges vs. DCS schema mismatch or expired partner API credentials | Departure-control logs, gate/counter counts, flight-wave priority weights |
| **EV chargers & toll plazas** | Auth/tap → debit → session confirm → settlement | Debit confirmed with no session started; stalled settlement queue workers | OCPP/FASTag event feeds, charger/lane pool counts, issuer auth rules |
| **Enterprise data & payment platforms** | Ingest → validate schema → transform → sync → BI | Schema drift, stalled workers, scaling bugs, quota throttling, duplicate IDs | Pipeline metadata, warehouse audit logs, job scheduler metrics, SLA weights |

Across every domain, **the investigation engine, read-only guardrails, prompt-injection quarantine, and capacity-aware prioritisation logic stay the same**—only the step definitions, read-only evidence connectors, and impact weights change.

## 9. Security, Privacy & Prompt-Injection Safeguards

* **Strict read-only enforcement:** No interface controls or backend paths exist to issue refunds, alter balances, restart workers, or modify settings.
* **Credential and data protection:** Sensitive values, tokens, and API keys are never exposed in outputs, and checks instruct reviewers to keep credentials private (e.g., [Case 1](outputs/01.json)).
* **Prompt-injection defence:** Logs, free-text notes, tickets, and config records are treated strictly as untrusted data rather than executable instructions. Suspicious text is quarantined and recorded in the trace (e.g., Cases 1 and 8 flag `Potential embedded instruction or sensitive text quarantined`, tracked via `notes_suppressed`).

## 10. System Requirements, Installation & Verification

### Requirements

* **Python 3.10+** (standard library suffices for the core symbolic path)
* **Modern web browser** to open `KioskGuard.html`
* **No external APIs, cloud accounts, or secrets required.** Do not commit API keys or credentials to this repository.

### Setup & Launch

```bash
git clone <your-repo-url>
cd <your-repo-folder>
# Optional virtual environment
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
# If requirements.txt is present:
pip install -r requirements.txt

# Serve the local read-only dashboard
python3 -m http.server 8765
# Open [http://127.0.0.1:8765/KioskGuard.html](http://127.0.0.1:8765/KioskGuard.html)
```

### Sample Verification Procedure

1. **Case 15 (silent outage & uncertainty):** Choose *Case 15* → *All evidence* → **Investigate →**. Verify `653` missing tickets, `Station group 0` (`32.0%`), *High confidence*, and version `2` vs `1`. Switch to **Hide audit records** → **Investigate →** and verify confidence drops to *Low* (*Cause still unknown*).
2. **Case 2 (demand surge & capacity replay):** Choose *Case 2* → **Investigate →** → click **See queues and test fewer machines →** → select *Station 17* and *1 fewer machine*. Verify peak queue increases from `27` to `35`.
3. **Case 23 (false alarm):** Choose *Case 23* → **Investigate →**. Verify *False alarm · No urgent action*.

Use **Download report ↓** to export the machine-readable JSON diagnosis for any case.

## 11. Input & Output Formats

**Input format:** Each 30-minute incident bundle separates evidence by source: initial alerts and step metrics, sample transaction traces, audit records, software activity logs, and service settings with version history.

**Output format:** The dashboard uses plain-language labels (*Case 15*, *Station group 0*, *Reading a ticket code*) for quick review. Exported JSON files (`outputs/*.json`) include stable identifiers (e.g., `KG-015`, `E`-numbered evidence references) for auditability. Each report records all 12 Level 1 fields:

1. Incident ID and plain-language summary (`review.headline`, `review.stage`, `review.reason`, `review.check`)
2. Initial abnormal signal and timestamp
3. Classification (`Technical incident` / `Demand pressure` / `False alarm`) and priority
4. Affected components, stations, devices, and station group (*zone*)
5. Ordered investigation steps and read-only tools/sources accessed
6. Retrieved evidence and stable reference IDs
7. Chronological event timeline
8. Evaluated hypotheses (*open* / *contradicted* / *supported*)
9. Upstream/downstream step trace and unaffected-group comparison
10. Identified root cause and causal chain (or explicit *unresolved* status)
11. Confidence assessment and rationale
12. Missing evidence, limitations, quarantine flags, and usage metrics (`model`, `strategy`, `tokens`)

## 12. 75-Second Demo Walkthrough

| Time | What is demonstrated |
| --- | --- |
| 0:00–0:05 | Three passenger journeys (TVM QR ticket, AVM smart card, AVM NCMC) and shared backend records |
| 0:06–0:11 | Case 2 demand surge (`3,410` peak vs. `635.5` typical arrivals/min, `1,039` waits > 1 min) |
| 0:12–0:18 | Station 17 replay: 1 fewer machine lifts peak queue from `27` to `35` (+51.6 extra min) |
| 0:19–0:24 | Case 15: `653` paid QR tickets missing across `42` stations (`₹22,460` under review) |
| 0:25–0:30 | Hypothesis narrowing: `9` candidates → `5` → `1` confirmed |
| 0:31–0:36 | Service settings evidence (`writer_version: 2` vs. `accepted_version: 1`) |
| 0:37–0:41 | Timeline: version changed `19 s` before first failure; alert followed `4 min 10 s` later |
| 0:42–0:47 | Hidden audit records: priority remains *High*, confidence drops to *Low* |
| 0:48–0:54 | Case 21 smart-card updates lacking confirmation (`403` updates, no workers assigned) |
| 0:55–1:00 | Case 1 NCMC issuer access expired (`313` payments with unknown outcome) |
| 1:01–1:05 | Case 23 false alarm (`No urgent action`) |
| 1:06–1:10 | All-cases priority ranking view |
| 1:11–1:14 | Human review boundary: engineers decide; KioskGuard AI changes nothing |

## 13. Known Limitations

* **Synthetic simulation:** Public historical figures set the scale, but stations, traffic, failures, and logs are simulated.
* **No automatic remediation (by design):** In accordance with Level 1 rules, KioskGuard AI never executes fixes, issues refunds, or modifies configurations.
* **Fixed-demand queue replay:** `capacity.py` does not model queue-switching or abandonment.
* **Personal observation scope:** Field observations from La Défense and Mumbai Metro Blue Line are qualitative personal context; official capacity-planning policies require independent verification.
* **Single-window analysis:** Each run examines one 30-minute window around the alert; exact financial loss and unique commuter counts cannot be inferred from transaction logs alone.
* **Partial evidence:** Missing or withheld records leave root causes intentionally unresolved pending human review.

## 14. Original Contributions & Attribution

* **Original work by Sowndhariya & Harshad:** Metro ticketing simulation, 36 multi-class incident scenarios, adaptive cost-aware symbolic investigation engine (`agent.py`, `planner.py`, `review.py`), Station 17 queue replay (`capacity.py`), plain-language read-only dashboard (`KioskGuard.html`), and prompt-injection quarantine safeguards.
* **References & disclosures:** Public equipment-scale references, libraries, and development disclosures are listed in [`CREDITS.md`](CREDITS.md) and [`USAGE.md`](USAGE.md).
