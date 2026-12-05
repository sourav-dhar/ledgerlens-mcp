# Transaction Monitoring and Alert Handling SOP

| Document control | |
|---|---|
| Document code | CMP-SOP-002 |
| Version | 2.2 |
| Status | Effective |
| Effective date | 2026-03-02 |
| Review due | 2027-03-02 |
| Department | Compliance |
| Document type | SOP |
| Owner | Head of Financial Crime Operations |
| Approver | Principal Officer |
| Classification | Confidential |
| Regulatory references | Reserve Bank of India (Commercial Banks – Know Your Customer) Directions, 2025, paras 39, 40, 41, 54, 55; Prevention of Money-laundering (Maintenance of Records) Rules, 2005, rr.3, 8, 9(12); Prevention of Money-laundering Act, 2002, s.12 |
| Tags | transaction-monitoring, alerts, typologies, structuring, mule-account, dormant-reactivation, escalation |

## Revision history

| Version | Date | Summary |
|---|---|---|
| 2.2 | 2026-03-02 | Added the dormant_reactivation rule for standing instructions and the case-merge rule for alerts on several typologies; tightened critical-alert times. |
| 2.1 | 2025-12-15 | Re-cited to the Commercial Banks – KYC Directions, 2025. |
| 2.0 | 2025-02-10 | Typology thresholds moved into a single table; severities renamed low, medium, high, critical. |

> Kosha Financial and Nilgiri Bank are fictional. The regulations cited are real; nothing here is legal or compliance advice.

## 1 Purpose

This SOP tells Financial Crime Operations how a transaction-monitoring alert is reviewed, investigated, escalated and closed, and when it becomes a Suspicious Transaction Report ("STR"). It implements the monitoring element of CMP-POL-001.

## 2 Scope and roles

It covers every AML alert generated on Accounts of the Partner Bank that Kosha operates, across all Rails.

| Role | Duty |
|---|---|
| L1 analyst, Financial Crime Operations | Acknowledges and triages the alert; closes it or escalates |
| L2 investigator, Financial Crime Operations | Investigates, recommends STR or closure |
| Head of Financial Crime Operations | Owns the rules, thresholds and queues; approves rule changes |
| Principal Officer (the Partner Bank's officer on record with FIU-IND) | Decides whether an STR is filed and files it (CMP-SOP-003) |

## 3 Monitoring principles

Transactions are monitored for consistency with what Kosha knows of the Customer, the Customer's business and risk profile and the source of funds (KYC Directions 2025 para 39; PML Rules r.9(12)). Monitoring covers at least large or complex transactions including RTGS, unusual patterns with no economic rationale, transactions above thresholds set for particular Account categories, high turnover inconsistent with the balance, and third-party cheques or drafts deposited and followed by large cash withdrawals (para 40). Artificial intelligence and machine-learning scoring may supplement rules (para 40).

Intensity follows the Customer's `risk_category`: `high` Customers are monitored more intensively, and the category is reviewed at least every six months (para 41). Software must raise alerts when activity is inconsistent with the Customer's risk category and updated profile (para 55). Where a company's account shows many cheque books, multiple small cash deposits across the country, or many cheques of similar amounts and dates, the Directions require immediate reporting to RBI and FIU-IND (para 41); the Principal Officer makes that report.

## 4 Typology scenarios and alert handling

### 4.1 Typology thresholds

Thresholds are Kosha's calibrated parameters, owned by the Head of Financial Crime Operations. The rule detects the typology; the alert is the signal an analyst works.

| Typology | Rule fires when | Default severity |
|---|---|---|
| `structuring` | 3 or more cash deposits of ₹9,00,000 to ₹10,00,000 (inclusive) in a rolling 30 days, or cash deposits that each stay below ₹10,00,000 but whose monthly total for one Customer (all Accounts) is more than ₹10,00,000 | `medium` |
| `rapid_movement` | Credits of ₹2,00,000 or more, with 90% or more sent out within 24 hours, on 3 or more days in 14 days | `medium` (`high` if the Account is under 90 days old) |
| `mule_account` | Account under 60 days old, 10 or more distinct payers, and 80% or more of credits sent out within 48 hours | `high` (`critical` with an NCRP or I4C reference) |
| `round_tripping` | Outflow of ₹5,00,000 or more followed within 10 days by 90% or more of it returning from the same counterparty or linked Accounts, twice in 90 days | `high` |
| `dormant_reactivation` | First Customer-initiated transaction after dormancy (12 months) with value of ₹1,00,000 or more, or ₹2,00,000 or more in 7 days; any activity on an inoperative Account (24 months) before re-KYC | `medium` |
| `high_risk_geo` | Any transaction whose counterparty is in a jurisdiction on the list RBI circulates after FATF statements | `high` |
| `velocity` | 30 or more transactions in one hour, or a daily count at least 3 times the 90-day maximum with value of ₹1,00,000 or more | `low` |

The deposit band of ₹9,00,000 to ₹10,00,000 is chosen to sit under the ₹10 lakh reporting line; a deposit of exactly ₹10,00,000 is not a cash transaction report item (CMP-SOP-003 §3) but still counts toward the `structuring` rule.

### 4.2 Severity and handling times

| Severity | L1 acknowledges | L1 triage complete | L2 investigation complete | Principal Officer told |
|---|---|---|---|---|
| `low` | 1 working day | 5 working days | 10 working days (if escalated) | monthly summary |
| `medium` | 1 working day | 3 working days | 7 working days | weekly summary |
| `high` | 4 hours | 1 working day | 3 working days | on L2 recommendation |
| `critical` | 1 hour | 4 hours | 1 working day | immediately, same day |

Hours run on the clock, 24 hours a day, for `high` and `critical`; days are working days (working day as defined in CORP-GDL-006: every day except Sundays, the second and fourth Saturdays, and public holidays on the Partner Bank's list). If one Account raises alerts on two typologies, they are merged into one case at the highest severity; the case clock starts at the first alert.

## 5 Procedure

### 5.1 L1 review

1. Acknowledge the alert in the queue within the time in §4.2.
2. Read the Customer's profile: `persona`, `risk_category`, KYC type, declared income and occupation, Account age and `status`.
3. Review the triggering transactions and the preceding 90 days.
4. Close with a closure reason (§5.4) if the pattern is explained by the profile and documents on file; otherwise escalate to L2 with a written reason.

### 5.2 L2 investigation

1. Widen the review to all Accounts under the CIF number, counterparties, devices and linked Customers.
2. Request an explanation or documents from the Customer only through Customer Service Operations, using wording that does not reveal the alert (tipping-off; see CMP-POL-001 §3.5).
3. Record findings, evidence and the recommendation: close, keep on enhanced monitoring, or recommend an STR.

### 5.3 Escalation to the Principal Officer

L2 escalates to the Principal Officer when it recommends an STR, when a `critical` alert is raised, or when a listed-person or `mule_account` indicator is present. The Principal Officer records a decision within 5 working days (working day as defined in CORP-GDL-006) of the recommendation arriving. This is an internal control; the statutory seven-working-day STR clock under CMP-SOP-003 §5 starts only when the Principal Officer is satisfied, and delaying that decision to gain time is itself a control failure.

### 5.4 Closure reasons

| Reason | Use when |
|---|---|
| `explained_by_profile` | The activity fits the documented profile and source of funds |
| `false_positive` | The rule fired on a data error or a coincidence with no risk signal |
| `insufficient_grounds` | Investigated; no reasonable ground for suspicion; reasoning recorded |
| `duplicate_alert` | Merged into an open case |
| `escalated_to_str` | The Principal Officer decided to file; link the STR reference |
| `customer_exited` | Relationship ended during the review; analysis still kept |

An STR on an Account does not itself restrict operation of the Account (KYC Directions 2025 para 54).

## 6 From alert to STR

An alert becomes an STR only when the Principal Officer is satisfied that the transaction, attempted or completed, gives reasonable ground to suspect proceeds of a scheduled offence, unusual or unjustified complexity, no economic rationale, or terror financing. Preparation and filing are in CMP-SOP-003. A cash-threshold report and an STR are independent: a deposit can be in both.

## 7 Edge cases and worked examples

1. **Connected cash deposits above ₹10 lakh in a month.** A Customer with `savings_regular` makes five cash deposits in March of ₹2,40,000 each, total ₹12,00,000. No single deposit nears ₹10 lakh and `structuring` does not fire on the first limb. The monthly aggregate is more than ₹10,00,000, so the second limb fires at the fifth deposit, at `medium`. Separately, the aggregate is a cash transaction report item due by 15 April (CMP-SOP-003 §4). If the same Customer deposited ₹10,00,000 exactly in total, no report is due and the second limb does not fire, because it needs more than ₹10,00,000.
2. **Dormant Account reactivated by a standing instruction.** An Account has had no Customer-initiated activity for 14 months and is `dormant`. A standing instruction for ₹1,50,000 executes on its due date. A standing instruction is not Customer-initiated activity, so it does not clear dormancy and the first limb of `dormant_reactivation` does not fire. The alert fires if the instruction was created or changed in the last 30 days, or if a credit of ₹1,50,000 or more arrives and leaves within 24 hours (then `rapid_movement` also fires; merge). L1 closes as `explained_by_profile` only if the mandate pre-dates the dormancy and the amount matches its history; otherwise escalate.
3. **Severity clock.** A `high` alert is raised on Monday 9 March 2026 at 08:40 IST. L1 must acknowledge by 12:40 IST, finish triage by Tuesday 10 March, and L2 must complete by Thursday 12 March.
4. **Inoperative Account.** An Account with no Customer-initiated activity for 26 months receives a ₹30,000 credit. Because activity on an inoperative Account before re-KYC fires `dormant_reactivation`, the alert is raised; the credit may be received but the Account is not operated until re-KYC under ONB-SOP-004.
5. **Alert on a Customer already under STR.** Two weeks after an STR the Customer's Account triggers `velocity`. Handle it as a new alert; do not suspend the Account solely because an STR exists, and do not hint at the STR to the Customer.

## 8 Records

Alert, investigation notes, evidence and the decision, including the analysis behind a decision not to file an STR, are kept as identification records for at least five years (CMP-POL-006).

## 9 Related documents

CMP-POL-001, CMP-SOP-003, CMP-SOP-004, CMP-SOP-005, CMP-POL-006, RSK-PBK-004, ONB-SOP-004.
