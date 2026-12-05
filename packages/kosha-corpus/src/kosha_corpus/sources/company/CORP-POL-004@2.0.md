---
doc_code: CORP-POL-004
version: "2.0"
review_due: 2027-09-01
regulatory_refs:
  - "Reserve Bank of India (Commercial Banks – Cybersecurity, Technology: Risk, Resilience and Assurance Framework) Directions, 2026 (31 July 2026, updated 1 October 2026), paras 7, 19(7), 22(2), 163-174, 182, 189, 195"
  - "CERT-In Directions under section 70B(6) of the Information Technology Act, 2000, No. 20(3)/2022-CERT-In (28 April 2022)"
  - "ISO 22301 (business continuity management), the best-practice standard the RBI Directions give as an example"
tags: [bcp, disaster-recovery, rto, rpo, dr-drill, crisis-management, single-region, vendor-continuity]
revision_history:
  - { version: "2.0", date: 2026-09-01, summary: "Re-cited to the 2026 Cybersecurity, Technology: Risk, Resilience and Assurance Framework Directions; drills for critical systems at least half-yearly and run for a full working day on the DR site; RTO and RPO table reissued; single-Region mitigation section added." }
  - { version: "1.0", date: 2024-03-18, summary: "First issue under the 2023 Master Direction on IT Governance, Risk, Controls and Assurance Practices." }
---

## 1 Purpose

This policy makes sure that Kosha Financial Services Private Limited ("Kosha") can keep its critical services running, or restore them quickly and safely, when a disaster, a cyber-attack, a vendor failure or the loss of a building interrupts normal operation. It takes ISO 22301 as its reference practice and is approved by the Board of Directors.

## 2 Scope

It covers every system that carries Customer money or Customer data on behalf of Nilgiri Bank Limited ("the Partner Bank"), the two operations centres (Bengaluru and Pune), the vendors those systems depend on, and the people who run them.

## 3 Governance

| Body | Duty | Cadence |
|---|---|---|
| Board of Directors | Approves this policy (RBI para 7) | Annual review |
| IT Strategy Committee (ITSC) | Reviews BCP and DR adequacy; approves the RTO of each critical system (paras 19(7), 171) | At least annually; drill results quarterly |
| IT Steering Committee | Oversees BCP and DR processes (para 22(2)) | At least quarterly |
| Crisis Management Team (CMT) | Takes command in a disaster | Convened on declaration |
| Chief Technology Officer | Owns this policy and the recovery of technology | Continuous |

The CMT is chaired by the Chief Executive Officer. Its members are the Chief Technology Officer, Chief Risk Officer, Chief Information Security Officer, Chief Compliance Officer, General Counsel, Chief People Officer, Head of Customer Experience and Head of Marketing (communications lead). The Company Secretary keeps the decision log.

## 4 Critical services, RTO and RPO

RBI requires a defined RTO and RPO for every critical system, a minimal RTO approved by the ITSC and a near-zero RPO (paras 170-172, 195). RBI sets no single number; the figures below are Kosha's own.

| Tier | Service | RTO | RPO |
|---|---|---|---|
| 1 (critical) | Core ledger and account posting | 2 hours | 0 minutes (synchronous replica) |
| 1 | Payments: UPI, IMPS, NEFT initiation and status | 2 hours | 5 minutes |
| 1 | Authentication and API gateway | 2 hours | 0 minutes |
| 1 | Card controls, block and unblock | 2 hours | 5 minutes |
| 1 | Real-time sanctions and transaction screening | 2 hours | 5 minutes |
| 2 (important) | Customer support tooling and LedgerLens | 4 hours | 15 minutes |
| 2 | Digital onboarding and V-CIP | 8 hours | 15 minutes |
| 3 (supporting) | Analytics, reporting, CRM | 48 hours | 24 hours |

The RTO clock starts when the outage is detected, not when someone decides to invoke DR. Any non-zero RPO for a Tier 1 system is paired with a documented reconciliation method (para 172): for payments, reconciliation against the rail settlement files and the Partner Bank's ledger, completed before the next settlement cycle closes.

## 5 Resilience design and the single-Region constraint

### 5.1 The constraint

Kosha's cloud estate runs in one cloud Region in India. Payment data must stay in India (CMP-POL-008), and Kosha's cloud set-up does not provide cross-Region replication or multi-Region encryption keys. The Region as a whole is therefore a single point of failure that Kosha mitigates but does not remove.

### 5.2 Mitigations

1. Tier 1 systems run across at least 3 availability zones; the ledger database has a synchronous standby in a second zone.
2. A DR environment sits in a separate cloud account in different zones of the same Region. Its configuration and security patch level are identical to production (RBI para 173); the drill checks this.
3. Backups are encrypted, immutable and held in a separate account; they are restored at least every quarter to prove they can be used (para 169).
4. For loss of the whole Region, an encrypted daily copy of the ledger and configuration is exported to storage at the Partner Bank's own disaster recovery site in India, and the platform can be rebuilt from code. The accepted recovery objectives for this scenario are RTO 24 hours and RPO 24 hours. The Board records this as a residual risk in RSK-POL-008.
5. In a Region-wide outage the Partner Bank's own channels continue to serve Customers for what they can, as set out in the outsourcing agreement.

## 6 DR drills

1. Drills for critical systems are held at least half-yearly. Kosha holds them in March and September, so that the gap never exceeds 6 months and no switchover drill falls in the festive freeze (1 October to 15 November).
2. A DR drill switches operations to the DR site and runs from it for a full working day, from the beginning-of-day (BOD) run, which starts at 00:30 IST, to completion of the end-of-day (EOD) run (RBI para 167). A drill that returns to production earlier does not count.
3. Findings are fixed and re-tested before the next cycle (para 166); Kosha's own deadline for a Tier 1 re-test is 60 days.
4. Each drill report goes to the ITSC. A drill that misses an RTO is a finding of high severity.
5. Interconnected vendors and partners join a joint resilience test at least once a year, showing that they can meet Kosha's RTO (paras 174, 189).

## 7 Declaration, communication and recovery

| Step | Time from detection | Owner |
|---|---|---|
| Incident commander assesses | 15 minutes | Head of Site Reliability Engineering |
| Decide to invoke DR if primary cannot be restored within 45 minutes | 45 minutes | Chief Technology Officer |
| Partner Bank informed | 60 minutes | Chief Executive Officer |
| Customer notice (in-app banner, status page) | 60 minutes | Head of Marketing |
| RBI and CERT-In report, if a cyber incident | 6 hours | Chief Information Security Officer |

Only the CEO speaks to the media. All staff use the in-app Help section wording approved by the communications lead. Incident severity follows ENG-RBK-008 and cyber reporting follows RSK-SOP-007.

## 8 Vendor continuity

Every Tier 1 vendor must hold a tested BCP and DR plan and meet Kosha's RTO, shown through joint testing. A vendor without a DR plan is not exempt: Kosha must still demonstrate readiness, for example by an alternate vendor. Clauses are in LGL-GDL-007; security expectations are in CORP-POL-003.

## 9 Worked examples and edge cases

### 9.1 A disaster in the festive peak

At 19:40 IST on Friday 6 November 2026, in the Diwali shopping week, the primary ledger database becomes unavailable while payment volume is about 2.5 times a normal day. The festive freeze means no planned changes, but the CMT may authorise emergency changes. The incident commander cannot restore the primary within 45 minutes, so the Chief Technology Officer declares DR at 20:25. Payments serve from DR at 21:25. The RTO deadline was 21:40 (2 hours after detection), so it is met. The DR environment is sized for 100% of the festive-peak load, not for an average day, so no campaign has to be paused for capacity; cashback campaigns under MKT-PBK-004 are paused only if reconciliation is delayed.

### 9.2 A DR drill that fails its RTO

In the drill of Tuesday 9 March 2027 the payments service takes 2 hours 45 minutes to serve from DR, 45 minutes over the 2-hour RTO, because the replica lagged. The drill is a high-severity finding. The fix must be re-tested by 8 May 2027 (60 days) and in any case before the September drill. The ITSC receives the report at its next quarterly meeting.

### 9.3 A drill that is too short

A team switches to DR at 10:00 and returns to production at 13:00 on a drill day. Three hours is not a full working day from BOD to EOD, so the drill does not satisfy the half-yearly requirement and is repeated.

### 9.4 Patch parity

The DR environment runs an operating-system image one security patch behind production. This breaches the parity rule. The patch is applied within 7 days and the check is repeated before the drill.

### 9.5 Backups that were never restored

Backups of the ledger exist but nothing has been restored for 14 months. The restore test required every quarter is overdue; it is scheduled immediately and reported to the ITSC.

### 9.6 Non-zero RPO

The payments service has an RPO of 5 minutes, not zero. Policy requires the documented reconciliation method in section 4. A disaster at 14:00 that recovers data to 13:56 leaves 4 minutes of transactions to reconcile against rail files.

## 10 Review

The Board reviews this policy at least annually; the ITSC reviews BCP and DR adequacy at least annually. Major developments, a failed drill or a material vendor change trigger an earlier review.

## 11 Related documents

CORP-POL-003 (information security), CORP-POL-007 (policy register), ENG-RBK-008 (incident runbook), RSK-SOP-007 (cyber incident reporting), RSK-POL-008 (risk appetite), LGL-GDL-007 (vendor contracts), CMP-POL-008 (data localisation), MKT-PBK-004 (festive campaigns).

## 12 Regulatory references

RBI Cybersecurity, Technology: Risk, Resilience and Assurance Framework Directions, 2026, section on business continuity and disaster recovery, paras 163-174; CERT-In Directions of 28 April 2022.
