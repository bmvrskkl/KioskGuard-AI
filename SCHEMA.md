# Evidence table guide
All IDs, channels and event streams are simulated. Times with _s suffix are seconds. Durations ending _ms are milliseconds. Keys are synthetic integers except channel, component and scope names.

|Table|Key or grain|Interpretation|
|---|---|---|
|stations|station|Deployment zone, relative traffic weight, demand profile|
|devices|device|Origin station, machine kind, zero-based position|
|calendar|day|One-based day, window start, weekday (Monday 0), traffic regime|
|sessions|tx|One attempted operation, target kiosk, fare or recharge amount, arrival, service start and end, wait, depth and outcome|
|events|tx + seq|Ordered trace, component, timestamp, result, processing latency|
|gateway|tx|Request time, simulated issuer or NA0, HTTP status and elapsed time|
|payments|tx|Payment reference, amount, confirmation time where available, confirmed or unknown|
|fulfilments|tx|One receipt observation for a confirmed payment. No record for uncertain payment. Receipt reference is a correlation key, not proof of issuance|
|observations|device + component + minute|Active-minute requests, errors, mean and maximum latency. Inactive minutes omitted|
|queues|station + kind + minute|Arrivals, mean and max waiting seconds, peak number queued at arrival|
|changes|scope + component + applied_s|Version history per network or zone. Latest applicable update, including rollback, determines the current version|
|probes|source, metric, component, zone, sample_s|Numeric snapshots from audit, config, runtime, execution and deployment. Disabled or unavailable sources are omitted.|
|notes|record_s|Untrusted operator text, suppressed before rendering.|
|alerts|station + component + detected_s|Five-minute signal counts plus a test alert. Always verify against raw evidence|
|impact (optional view)|day + product|Attempt counts, uncertainty, time and amount requiring review|

## Input contract
Demand and incident scenarios are independent of real operators. See generate.py SCHEMA for exact column names and ordering. This release expects integers for IDs, times, prices, status codes and measurement values, numeric means, and text for labels. Synthetic origin is 1 June 2026 at local midnight. A case number selects seconds [(day-1) × 86400, day × 86400). Alert sampling groups readings by station, component and 5-minute window. An absent alert allows a scheduled review. Snapshots represent pre-event configuration or aggregated counters near the affected interval. The evidence store is historical, not a live stream.
Windows use 30 minutes of arrivals starting at 08:00 or 18:00 on weekdays and noon on weekends. Busy event windows shift half of hub attempts into a three-minute burst. About 50% of attempts buy paper QR tickets, 30% top up CSC and 20% use NCMC. The simulator uses weighted station sampling, separate FIFO lines for ticket and recharge devices, and service time equal to 12–29 seconds of interaction plus rounded processing time. No operator calibration. One million attempts are a chosen benchmark size. It is not a monthly ridership estimate.

## Query examples
Open the example DuckDB file in a trusted read-only client. For day 15, inspect the product trace and compare the two sides of the contract.
```sql
SELECT seq, component, result, latency_ms FROM events WHERE tx=388904 ORDER BY seq;
SELECT source, metric, reading, sample_s FROM probes WHERE zone=0 AND component='qr_reader' ORDER BY sample_s;
```

## Report schema
Each output represents one window and can include multiple symptom groups. Fields include incident_id, day, first signal, verdict, priority and priority_rule, scope and estimates under impact, first_observed, summary, findings, missing, flags, trace, timeline, limitations, confidence and usage. In each finding, history lists every hypothesis state after each read. Follow refs to trace entries for source, purpose and numeric results. A group may contain multiple events per transaction. Impact deduplicates attempts. A reference such as E5 is unique only within that window. Amounts are INR. Review value includes failed QR issue and unverified card-update amounts with confirmed payment. No refund or lost revenue is inferred.

## Extension
Use the example or create a new DuckDB file with the same schema and a fresh day. Keep dates coherent across tables. Change numeric snapshots and event outcomes independently to test abstention. Copy evidence before injecting any failure. The investigator only receives a read-only handle. The external scorer reads oracle labels for grading. Do not place labels in the database. For other schemas build an adapter, then define additional source fields, validation, tests and predicates in agent.py.


## Engineer review
The top-level review object carries headline, observations, evidence references, per-group descriptions and suggested manual checks, any deliberately withheld source, decision status and applied=false. It is produced by review.py from the investigator's results. Findings and history in the main report retain the technical detail. In the events evidence result, top_stations ranks up to five stations by distinct attempts with an error or a step taking more than two seconds. This is a window-wide view. Per-stage peer rates use only attempts reaching that step.

## Service continuity
The queues trace (E3) includes continuity.pools for station and device type. TVM sells tickets. AVM covers both types of card recharge. Exceptions count incomplete or uncertain attempts. Devices with a completion measure evidence of past success only. The queue replay in capacity.py starts empty, orders arrivals by second and transaction ID, and assigns each to the earliest free device. It keeps every measured occupancy time fixed. Peak queue counts waiting attempts excluding those already in service. Time totals include the entire wait of arrivals in the sample.

If the full machine replay matches the measured total wait and count of waits over one minute, the report includes one and two fewer machine scenarios where possible. With no machines available all arrivals are unserved and wait duration is unknown. These estimates describe the same demand over a 30-minute window. They do not infer outages, future demand, retries, ticket revenue lost or movement across stations.
