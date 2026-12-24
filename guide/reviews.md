# Engineer review queue

[Return to the investigation guide](../README.md)

Open any case to inspect the report. The review section contains the human handoff. Each E number points to a retrieved record within that case. The report includes tool usage and observed evidence. The Level 1 handoff records a pending decision and applies no changes. Remediation approval packages belong to Level 2.

| Case | Finding | Priority | Confidence | Impact or observation |
|---|---|---|---|---|
| [KG-001](../outputs/01.json) | Access at issuer [E4, E5, E6, E7, E8] | High | High | 313 payments with an unknown outcome |
| [KG-002](../outputs/02.json) | Demand pressure [E1–E4] | High | Moderate | Long waits coincided with a surge in arrivals |
| [KG-003](../outputs/03.json) | Application at ack [E4, E5, E6, E7, E8, E9] | High | Moderate | 484 card updates without confirmation |
| [KG-004](../outputs/04.json) | Schema at qr_reader [E4, E5, E6, E7, E8, E9]  /  Resource pressure at interface [E4, E10, E11, E12, E13] | High | Moderate | 841 confirmed payments without a QR ticket |
| [KG-005](../outputs/05.json) | Data quality at qr_reader [E4, E5, E6, E7, E8] | High | High | 794 confirmed payments without a QR ticket |
| [KG-006](../outputs/06.json) | API quota at issuer [E4, E5, E6, E7, E8, E9] | High | High | 384 payments with an unknown outcome |
| [KG-007](../outputs/07.json) | Application at ack [E4, E5, E6, E7, E8, E9] | High | Moderate | 543 card updates without confirmation |
| [KG-008](../outputs/08.json) | Transformation at qr_reader [E4, E5, E6, E7, E8] | High | High | 911 confirmed payments without a QR ticket |
| [KG-009](../outputs/09.json) | Access at issuer [E4, E5, E6, E7, E8] | High | High | 261 payments with an unknown outcome |
| [KG-010](../outputs/10.json) | Application at ack [E4, E5, E6, E7, E8, E9] | High | Moderate | 439 card updates without confirmation |
| [KG-011](../outputs/11.json) | Transformation at qr_reader [E4, E5, E6, E7, E8] | High | High | 872 confirmed payments without a QR ticket |
| [KG-012](../outputs/12.json) | Cloud availability at issuer [E4, E5, E6, E7, E8] | High | Moderate | 348 payments with an unknown outcome |
| [KG-013](../outputs/13.json) | Transformation at qr_reader [E4, E5, E6, E7, E8] | High | High | 751 confirmed payments without a QR ticket |
| [KG-014](../outputs/14.json) | Access at issuer [E4, E5, E6, E7, E8] | High | High | 274 payments with an unknown outcome |
| [KG-015](../outputs/15.json) | Schema at qr_reader [E4, E5, E6, E7, E8, E9] | High | High | 653 confirmed payments without a QR ticket |
| [KG-016](../outputs/16.json) | Cloud availability at issuer [E4, E5, E6, E7, E8] | High | Moderate | 270 payments with an unknown outcome |
| [KG-017](../outputs/17.json) | Data quality at qr_reader [E4, E5, E6, E7, E8] | High | High | 767 confirmed payments without a QR ticket |
| [KG-018](../outputs/18.json) | Data quality at qr_reader [E4, E5, E6, E7, E8] | High | High | 784 confirmed payments without a QR ticket |
| [KG-019](../outputs/19.json) | Cloud availability at issuer [E4, E5, E6, E7, E8] | High | Moderate | 217 payments with an unknown outcome |
| [KG-020](../outputs/20.json) | Resource pressure at interface [E4, E5, E6, E7, E8] | High | Moderate | 343 attempts had errors or delays |
| [KG-021](../outputs/21.json) | Pipeline at ack [E4, E5, E6, E7, E8, E9] | High | High | 403 card updates without confirmation |
| [KG-022](../outputs/22.json) | Resource pressure at interface [E4, E5, E6, E7, E8] | High | Moderate | 213 attempts had errors or delays |
| [KG-023](../outputs/23.json) | False alarm [E1–E4] | None | High | The alert has no matching service failure |
| [KG-024](../outputs/24.json) | Resource pressure at interface [E4, E5, E6, E7, E8] | High | Moderate | 259 attempts had errors or delays |
| [KG-025](../outputs/25.json) | Unresolved at qr_reader [E4, E5, E6, E7, E8, E9, E10] | High | Low | 692 confirmed payments without a QR ticket |
| [KG-026](../outputs/26.json) | False alarm [E1–E4] | None | High | The alert has no matching service failure |
| [KG-027](../outputs/27.json) | Schema at qr_reader [E4, E5, E6, E7, E8, E9] | High | High | 788 confirmed payments without a QR ticket |
| [KG-028](../outputs/28.json) | API quota at issuer [E4, E5, E6, E7, E8, E9] | High | High | 234 payments with an unknown outcome |
| [KG-029](../outputs/29.json) | Schema at qr_reader [E4, E5, E6, E7, E8, E9]  /  Resource pressure at interface [E4, E10, E11, E12, E13] | High | Moderate | 955 confirmed payments without a QR ticket |
| [KG-030](../outputs/30.json) | API quota at issuer [E4, E5, E6, E7, E8, E9] | High | High | 303 payments with an unknown outcome |
| [KG-031](../outputs/31.json) | Schema at qr_reader [E4, E5, E6, E7, E8, E9] | High | High | 843 confirmed payments without a QR ticket |
| [KG-032](../outputs/32.json) | Pipeline at ack [E4, E5, E6, E7, E8, E9] | High | High | 504 card updates without confirmation |
| [KG-033](../outputs/33.json) | Pipeline at ack [E4, E5, E6, E7, E8, E9] | High | High | 350 card updates without confirmation |
| [KG-034](../outputs/34.json) | Unresolved at qr_reader [E4, E5, E6, E7, E8, E9, E10] | High | Low | 927 confirmed payments without a QR ticket · 1 waits longer than a minute |
| [KG-035](../outputs/35.json) | Unresolved at qr_reader [E4, E5, E6, E7, E8, E9, E10] | High | Low | 849 confirmed payments without a QR ticket |
| [KG-036](../outputs/36.json) | Demand pressure [E1–E4] | High | Moderate | Long waits coincided with a surge in arrivals |
