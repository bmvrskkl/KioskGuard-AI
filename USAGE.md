# Usage declaration
KioskGuard symbolic search v2.0 • Python 3.12 • DuckDB 1.4.4 • generator seed 20261224

## Reported offline experiment
One benchmark run in a Linux cloud workspace, alternating policy order per day and sharing one read-only connection. Clock measured inside investigate, excluding setup, server, simulator, rendering, scoring and export. Maximum two DuckDB threads. 512 MB database memory setting. Highest sampled process peak RSS was 338,060 KiB for the shared run. Per-window results in outputs/comparison.csv.

|Policy|Windows|Exact verdict and sorted domain matches|Tool reads|Total investigation time|Median|
|---|---:|---:|---:|---:|---:|
|Adaptive|36|36|300|15,475.12 ms|404.565 ms|
|Fixed full sweep|36|36|356|14,282.44 ms|380.420 ms|

Each trace ID represents one logical evidence tool, potentially backed by multiple SQL queries. Both policies use the same predicates, statistical estimates and stopping criteria for unsupported claims. The fixed policy opens all five snapshot sources per group. The 56-read reduction is 15.7% of the fixed total. Timing is illustrative. No human comparison or independent field accuracy was measured. Exact agreement includes expected abstention, not 36 independently proven causes. Comparing seeded simulator outcomes to the rules is a regression check and may overestimate generalisation.

- 72 invocations of the local investigator across the two policies, 36 per policy. Zero generative model calls, tokens or remote inference services in the benchmark. Each replay adds local work. Usage per report records tool count, planner steps and wall time. Rerun totals depend on reviewer behavior.
- Optional hosted tool selector: OpenAI gpt-4.1-mini-2025-04-14 via Chat Completions. Temperature 0, max 90 completion tokens each, no parallel calls, up to 4 attempts per window. Full prompt, schemas, tool restrictions and request assembly in planner.py. Only tool names may return. No prompt is used in offline mode. Live API not verified. Mock and fallback tests use zero external calls. A failed request may have unknown token usage.
- Setup may contact the Python package index for DuckDB. Development assistance involved ChatGPT / Codex and web research. The exact development deployment version, total development tokens and development tool-call totals are not available. Runtime zeros apply only to the measured experiment. See CREDITS.md.


## Additional evaluation
An independent rerun of the same simulator at lighter volume (seed 5729, 108,000 attempts, 36 windows) matched 34 of 36 for each policy. Both mismatches were simulated rush periods with zero measured wait. The evaluator labels the planned surge while the agent requires an observed wait over 60 seconds and a burst in arrivals. Those two windows were marked healthy. This is a limitation of comparing planned load with measured disruption. The two policies together made 656 logical reads, with zero model calls and tokens. This is separate from the main experiment. See outputs/lighter.csv. The adaptive policy used fewer logical reads but took longer in this run. No speed advantage is claimed.

Queue evidence includes two additional local queries per investigation for machine inventory and arrival records. The timing includes the replay calculations. There are no additional external calls.
