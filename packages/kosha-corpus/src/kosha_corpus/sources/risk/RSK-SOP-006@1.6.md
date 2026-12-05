---
doc_code: RSK-SOP-006
version: "1.6"
review_due: 2026-08-11
regulatory_refs:
  - "Basel Committee on Banking Supervision, Revisions to the Principles for the Sound Management of Operational Risk (March 2021)"
  - "Master Directions on Fraud Risk Management (RBI/DOS/2024-25/118, 15 July 2024), cl. 6.3.1 (FMR within 14 days) and cl. 9.1 (theft, burglary, dacoity, robbery)"
  - "CERT-In Directions under s.70B(6) of the Information Technology Act, 2000 (No. 20(3)/2022-CERT-In, 28 April 2022), direction (ii)"
tags: [operational-risk, loss-event, near-miss, root-cause, loss-data-register, incident-reporting]
revision_history:
  - { version: "1.6", date: 2025-08-11, summary: "Added near-miss reporting deadline and the net-of-recovery rule for the loss data register; severity thresholds restated in paise." }
  - { version: "1.5", date: 2024-08-12, summary: "Annual review; clarified single-entry rule for multi-category events." }
---

## 1 Purpose

This SOP tells every Kosha staff member how to report an operational risk event, so that the Operational Risk team can classify it, find its root cause, record it in the loss data register and tell the Chief Risk Officer in time. It is a procedure for reporting inside Kosha; reports to regulators follow the documents named in 5.7.

## 2 Scope

It covers events in Kosha's own processes, systems, people and vendors that cause, or could have caused, a financial loss, a customer harm, a regulatory breach or a disruption of a critical operation. Cyber incidents are reported externally under RSK-SOP-007 and frauds under RSK-POL-001, but each is also entered here so that the register is complete.

## 3 Definitions

| Term | Meaning |
|---|---|
| Operational risk event | A failure of internal processes, people, systems or vendors, or an external event, that causes or could have caused loss, harm or disruption |
| Loss event | An operational risk event with a measurable financial loss, recorded in paise |
| Near miss | An event caught before any loss occurred, or which produced no loss |
| Gross loss | Loss before recoveries, including compensation paid to Customers |
| Net loss | Gross loss less recoveries (insurance, vendor credits, funds recovered) |
| Loss data register | The register of every event, owned by the Head of Operational Risk |

## 4 Roles and responsibilities

| Role | Responsibility |
|---|---|
| Any staff member | Report an event, or a near miss, within the deadline in 5.3 |
| Line manager | Confirm the facts and the preliminary amount |
| Head of Operational Risk | Classify, set severity, own the register and root-cause reviews |
| Chief Risk Officer | Receives Level 1 events within 4 hours and a quarterly report of Levels 1 and 2 |
| Risk Management Committee | Receives the quarterly report and trends |

## 5 Procedure

### 5.1 What to report

1. Report any failure that caused a loss, any compensation paid for a missed TAT (RSK-SOP-003), any manual correction of a ledger entry, any repeated vendor outage, any control that did not work, and any near miss.
2. When unsure, report. A report that turns out to be no event is closed as `no_event` and is not held against the reporter.

### 5.2 Event categories

Kosha classifies each event by the **primary cause** under one of these internal categories. The Operational Risk team maps them to the Basel committee's event types for supervisory returns; staff do not need the mapping.

| Category | Examples |
|---|---|
| Payment processing failure | Duplicate payout, wrong beneficiary, missed settlement cut-off |
| System or vendor outage | Core banking, UPI switch or cloud downtime beyond tolerance |
| Fraud, internal or external | Staff misuse, social engineering, account takeover |
| People and process error | Wrong limit set, missed checklist, mis-keyed rate |
| Customer conduct and product | Mis-selling complaint pattern, wrong charges levied |
| Data and privacy | Wrong recipient of a statement, access misuse |
| Physical and security | Loss of a device, premises incident |

### 5.3 Severity and reporting deadlines

| Level | Test | Report to Operational Risk | Report to Chief Risk Officer | Root-cause review due |
|---|---|---|---|---|
| 1 | Gross or estimated loss of **₹10,00,000 or more**, or a critical operation down beyond its tolerance | Within 2 hours | Within 4 hours | 5 working days |
| 2 | Gross loss from ₹1,00,000 to ₹9,99,999 | By end of the next working day | Monthly summary | 10 working days |
| 3 | Gross loss below ₹1,00,000 | Within 3 working days | Quarterly summary | 20 working days |
| Near miss | No loss | Within 5 working days | Quarterly summary | 20 working days |

Deadlines run from the moment the reporter noticed the event, not from its cause. The test uses the best estimate at the time of reporting and is updated as the amount firms up; the level never goes down because an amount is later recovered.

### 5.4 How to report

1. Open an event in the operational risk form with: what happened, when it started, when noticed, systems and vendors involved, amount in paise, Customers affected, interim fix.
2. Do not wait for the amount, the cause or a manager's sign-off if the Level 1 test might be met.
3. The Head of Operational Risk acknowledges within one working day, sets the level and category and assigns an owner.

### 5.5 Root cause and corrective action

1. The owner finds the root cause with the "five whys" method, separating the trigger from the control failure.
2. Corrective actions have an owner and a date. An action not closed by its date goes to the Risk Management Committee.
3. A lesson that changes a procedure updates the document and its version.

### 5.6 The loss data register

Each event is one row: event ID, date of occurrence, date noticed, primary category, secondary categories, level, gross loss, recoveries, net loss, root cause, actions, and status. An event is **entered once**, whatever the number of categories it touches. Gross loss, recoveries and net loss are kept separately and in paise; recoveries received later are added to the same row.

### 5.7 External reporting clocks (not part of this SOP's deadlines)

| Event | Document | Clock |
|---|---|---|
| Cyber incident | RSK-SOP-007 | 6 hours from noticing, to CERT-In; RBI reporting as that SOP says |
| Fraud classified | RSK-POL-001 | Fraud Monitoring Return within 14 days of classification |
| Theft, burglary, dacoity, robbery | RSK-POL-001 | RBI immediately and not later than 7 days |
| Personal data event | LGL-POL-002 | As the Data Protection Officer decides under the Privacy Notice |

Entering an event in this register never delays or replaces an external report.

## 6 Exceptions and edge cases

1. **A near miss with no loss.** Record it in full with the amount that would have been lost, shown separately as potential exposure. Net loss is ₹0.
2. **One event touching several categories.** Enter once under the primary cause; list the others as secondary. Do not split the loss or count it twice.
3. **Recovery arrives in a later quarter.** Update the original row; do not create a new event.
4. **An event noticed by a vendor.** The reporting deadline runs from when Kosha is told, but the vendor's detection date is recorded.
5. **A loss estimate crosses a threshold later.** Raise the level and send the Level 1 report at once, counting the deadline from the moment the estimate crossed.

## 7 Worked examples

**7.1 Severity boundary.** A duplicate settlement file pays ₹10,00,000 twice. The loss is exactly ₹10,00,000, which meets "₹10,00,000 or more": Level 1. If the duplicate were ₹9,99,999 it would be Level 2.

**7.2 Reporting deadline.** On Thursday 4 September 2025 an analyst finds a Level 2 loss of ₹4,20,000. The report to Operational Risk is due by end of Friday 5 September 2025. Root-cause review is due within 10 working days: Wednesday 17 September 2025. The day of noticing is not counted; Saturday 6 September is a first Saturday and counts, Saturday 13 September is a second Saturday and does not (assuming no Partner Bank holiday).

**7.3 Near miss.** On Wednesday 3 September 2025 reconciliation stops a payout file carrying ₹12,00,000 of duplicate credits before posting. No money moves. It is a near miss: potential exposure ₹12,00,000, net loss ₹0. The report is due within 5 working days: Tuesday 9 September 2025 (Thursday 4, Friday 5, Saturday 6, Monday 8 and Tuesday 9 September; Saturday 6 is a first Saturday and counts).

**7.4 Several categories and a recovery.** A UPI switch outage on Tuesday 2 September 2025 caused debits without credit. Compensation paid under RSK-SOP-003 is 864 days of delay at ₹100 = ₹86,400, and the vendor later credits ₹50,000 under its service agreement. The event is entered once: primary category System or vendor outage, secondary Payment processing failure. Gross loss ₹86,400; recoveries ₹50,000; net loss ₹36,400. The level is set on the gross figure, so it stays Level 3.

## 8 Records

Keep the register, event forms and root-cause reviews for the period set in CMP-POL-006. The Chief Risk Officer receives a quarterly report.

## 9 Related documents

- RSK-SOP-003 Failed-Transaction TAT and Compensation SOP
- RSK-SOP-007 CERT-In and RBI Cyber Incident Reporting SOP
- RSK-POL-001 Fraud Risk Management Policy
- RSK-POL-008 Risk Appetite Statement
- CORP-POL-004 Business Continuity and Disaster Recovery Policy
- ENG-RBK-008 Incident Management Runbook and SEV Levels

## 10 Regulatory references

Basel Committee principles of March 2021; Master Directions on Fraud Risk Management, 15 July 2024; CERT-In Directions of 28 April 2022.
